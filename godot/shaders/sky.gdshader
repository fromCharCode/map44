shader_type sky;
render_mode use_half_res_pass;

// Physikalischer Tageszeit-Himmel: Einfachstreuung (Rayleigh, Mie, Ozon) mit genähertem Mehrfachstreu-Anteil,
// Sonne, Mond, Sterne. Die Wolken kommen fertig aus einer Karte (shaders/cloud_map.glsl).
// Einheiten: km. Die Strahldichten passen zur Sonne in env_manager.gd (SUN_E0): Himmel und Sonnenlicht stehen damit
// im echten Verhältnis zueinander, Umgebungslicht braucht keinen Zusatzfaktor.
// Die Atmosphäre rechnet im Halbauflösungs-Durchgang (weich), Wolken, Sonnenscheibe und Sterne in voller Auflösung.

global uniform vec4 cloud_state;        // Ebene alt, Ebene neu, Überblendung, bereit (scripts/cloud_map.gd)
global uniform vec4 cloud_drift;        // Windversatz beider Ebenen in km; bewusst kein TIME: sonst würde der Himmel jedes Bild neu gefiltert

uniform vec3 sun_dir = vec3(0.0, 1.0, 0.0);
uniform vec3 moon_dir = vec3(0.0, -1.0, 0.0);
uniform float sun_e0 = 17.5;            // Bestrahlungsstärke oberhalb der Atmosphäre (π · light_energy)
uniform float turbidity : hint_range(0.5, 12.0) = 2.6;
uniform float cloud_cover = 0.42;       // nur zum Ablesen (water.gd), die Wolken selbst rechnet cloud_map.glsl
uniform float cloud_dark = 0.0;
uniform float night_glow = 1.0;         // Lichtglocke der Stadt
uniform sampler2D cloud_noise : filter_linear_mipmap, repeat_enable;
uniform sampler2DArray cloud_map : filter_linear, repeat_disable;

const float RG = 6371.0;
const float RT = 6451.0;
const vec3 BETA_R = vec3(5.802e-3, 13.558e-3, 33.1e-3);
const float BETA_M = 3.996e-3;
const vec3 BETA_O = vec3(0.650e-3, 1.881e-3, 0.085e-3);

float hash13(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.zyx + 31.32);
	return fract((p.x + p.y) * p.z);
}

float sphere_exit(float r, float mu, float R) {
	return -r * mu + sqrt(max(r * r * (mu * mu - 1.0) + R * R, 0.0));
}

// Teilchendichten: x Rayleigh, y Mie, z Ozon
vec3 dens(float h) {
	return vec3(exp(-h / 8.0), exp(-h / 1.2), max(0.0, 1.0 - abs(h - 25.0) / 15.0));
}

vec3 extinct(vec3 d) {
	return BETA_R * d.x + vec3(BETA_M * 1.11 * turbidity) * d.y + BETA_O * d.z;
}

// Durchlässigkeit von der Höhe h (km) in Richtung mu bis zum Rand der Atmosphäre
vec3 transmit(float h, float mu) {
	float r = RG + h;
	// unter dem Horizont: weicher Übergang in den Erdschatten
	float mh = -sqrt(max(1.0 - (RG * RG) / (r * r), 0.0));
	float shadow = smoothstep(mh - 0.02, mh + 0.012, mu);
	float L = sphere_exit(r, max(mu, mh), RT);
	vec3 od = vec3(0.0);
	float t0 = 0.0;
	for (int i = 0; i < 6; i++) {
		float t1 = L * pow(float(i + 1) / 6.0, 2.2);
		float tm = 0.5 * (t0 + t1);
		float hh = sqrt(r * r + tm * tm + 2.0 * r * tm * max(mu, mh)) - RG;
		od += dens(max(hh, 0.0)) * (t1 - t0);
		t0 = t1;
	}
	return exp(-extinct(od)) * shadow;
}

float hg(float c, float g) {
	float g2 = g * g;
	return (1.0 - g2) / (12.5664 * pow(max(1.0 + g2 - 2.0 * g * c, 0.0), 1.5));
}

vec3 atmosphere(vec3 dir, vec3 ldir, float e0, int steps, out vec3 trans) {
	float h0 = 0.12;
	float r = RG + h0;
	float mu = max(dir.y, 0.0015);
	float L = sphere_exit(r, mu, RT);
	float c = dot(dir, ldir);
	float pr = 0.0596831 * (1.0 + c * c);
	float pm = mix(hg(c, 0.76), hg(c, 0.35), 0.25);
	vec3 od = vec3(0.0);
	vec3 sum = vec3(0.0);
	float t0 = 0.0;
	for (int i = 0; i < steps; i++) {
		float t1 = L * pow(max(float(i + 1) / float(steps), 0.0), 2.6);
		float dt = t1 - t0;
		float tm = 0.5 * (t0 + t1);
		float rr = sqrt(r * r + tm * tm + 2.0 * r * tm * mu);
		float h = max(rr - RG, 0.0);
		float mus = (r * ldir.y + tm * dot(dir, ldir)) / rr;
		vec3 d = dens(h);
		vec3 ext = extinct(d);
		vec3 tv = exp(-extinct(od) - ext * dt * 0.5);
		od += d * dt;
		vec3 ts = transmit(h, mus);
		vec3 sr = BETA_R * d.x;
		vec3 sm = vec3(BETA_M * turbidity * d.y);
		// Mehrfachstreuung: ungerichteter Anteil, reicht auch in den Erdschatten hinein (Dämmerung)
		vec3 ms = (sr + sm) * 0.0796 * (0.34 * ts + vec3(0.016, 0.022, 0.034) * smoothstep(-0.24, 0.10, mus));
		sum += tv * (ts * (sr * pr + sm * pm) + ms) * dt;
		t0 = t1;
	}
	trans = exp(-extinct(od));
	return sum * e0;
}

// ---- Wolken: fertige Karte (shaders/cloud_map.glsl), zwei Stände weich überblendet und mit dem Wind mitgeführt -------
vec4 cloud_at(vec3 dir, vec2 drift, float layer) {
	float d = sphere_exit(RG + 0.12, dir.y, RG + 1.65);
	vec3 p = vec3(dir.x * d + drift.x, dir.y * d, dir.z * d + drift.y);
	p.xz /= abs(p.x) + abs(p.y) + abs(p.z);
	return textureLod(cloud_map, vec3(vec2(p.x + p.z, p.x - p.z) * 0.5 + 0.5, layer), 0.0);
}

void sky() {
	vec3 dir = normalize(EYEDIR);
	float sh = sun_dir.y;
	float day = smoothstep(-0.14, 0.08, sh);

	if (AT_HALF_RES_PASS) {
		vec3 vdir = normalize(vec3(dir.x, max(dir.y, 0.0), dir.z));
		vec3 trans;
		int st = AT_CUBEMAP_PASS ? 10 : 16;
		vec3 col = atmosphere(vdir, sun_dir, sun_e0, st, trans);
		// Nachthimmel: schwaches Eigenlicht, Mondschein, warme Lichtglocke über der Stadt
		float nt = 1.0 - day;
		if (nt > 0.001) {
			vec3 tm;
			float mk = smoothstep(-0.05, 0.12, moon_dir.y);
			if (mk > 0.0) {
				col += atmosphere(vdir, moon_dir, 0.012, 8, tm) * vec3(0.8, 0.9, 1.0) * mk * nt;
			}
			col += nt * vec3(0.0030, 0.0033, 0.0046) * (0.6 + 0.4 * vdir.y);
			col += nt * night_glow * vec3(0.0180, 0.0125, 0.0082) * exp(-vdir.y * 4.0);
		}
		if (dir.y < 0.0) {
			// Unter dem Horizont: Dunst, nach unten in das Bodenlicht der Stadt übergehend (Spiegelungen, GI)
			vec3 ground = (transmit(0.1, sun_dir.y) * sun_e0 * 0.3183 * max(sh, 0.0) + col * 0.8) * vec3(0.055, 0.053, 0.050);      // dunkel gehalten: GI-Sonden unter dem Gelände sehen sonst hellen „Boden“ und lassen Wandfüße leuchten
			col = mix(col, ground, smoothstep(0.0, -0.22, dir.y));
		}
		COLOR = max(col, vec3(0.0));
	} else {
		vec3 col = HALF_RES_COLOR.rgb;
		float T = smoothstep(-0.004, 0.0, dir.y);
		// Eine Regendecke reicht bis zum Horizont hinab; ohne das bliebe darunter ein Streifen klarer, greller Himmel
		float lid = smoothstep(0.30, 0.80, cloud_dark);
		if ((dir.y > 0.012 || (lid > 0.0 && dir.y > -0.04)) && cloud_state.w > 0.5) {
			vec3 cd = normalize(vec3(dir.x, max(dir.y, mix(0.012, 0.022, lid)), dir.z));
			vec4 cl = mix(cloud_at(cd, cloud_drift.xy, cloud_state.x), cloud_at(cd, cloud_drift.zw, cloud_state.y), cloud_state.z);
			float k = dir.y > 0.012 ? 1.0 : smoothstep(0.0, 0.3, lid) * smoothstep(-0.04, 0.0, dir.y);
			col = mix(col, col * cl.a + cl.rgb, k);
			T *= mix(1.0, cl.a, k);
		}
		float sd = dot(dir, sun_dir);
		if (!AT_CUBEMAP_PASS && dir.y > -0.01) {
			// Sonnenscheibe (0,53°) mit Randverdunkelung; im Reflexions-Würfel weggelassen (Glanz kommt vom Licht)
			float ang = acos(clamp(sd, -1.0, 1.0));
			float disk = 1.0 - smoothstep(0.0044, 0.0052, ang);
			if (disk > 0.0) {
				col += transmit(0.12, sun_dir.y) * vec3(1.0, 0.96, 0.9) * disk * 900.0 * T;
			}
			float md = acos(clamp(dot(dir, moon_dir), -1.0, 1.0));
			float mdisk = 1.0 - smoothstep(0.0050, 0.0056, md);
			if (mdisk > 0.0 && moon_dir.y > -0.02) {
				float mare = texture(cloud_noise, dir.xz * 31.0 + dir.y * 17.0).r;
				col += vec3(0.92, 0.94, 1.0) * mdisk * mix(0.22, 0.42, mare) * mix(1.0, 0.25, day) * T;
			}
			if (day < 0.98 && dir.y > 0.0) {
				vec3 sp = floor(dir * 300.0);
				float hs = hash13(sp);
				vec3 sf = fract(dir * 300.0) - 0.5;
				float mag = pow(hash13(sp + 7.0), 5.0);
				float star = step(0.9962, hs) * (0.05 + 0.95 * mag) * smoothstep(0.26, 0.05, length(sf));
				vec3 tint = mix(vec3(1.0, 0.86, 0.72), vec3(0.78, 0.88, 1.0), hash13(sp + 3.0));
				col += tint * star * (1.0 - day) * smoothstep(0.02, 0.35, dir.y) * 0.10 * T;
			}
		}
		COLOR = col;
	}
}
