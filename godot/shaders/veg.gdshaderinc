// Gemeinsames für Nahbäume, Fernbäume, Sträucher und Gras: Wind, Überblendmuster, Streufarben, Blattlicht.

global uniform float wetness;

// Kamera des Spiels (setzt TreeLOD je Bild). In der Schattenstufe steht CAMERA_POSITION_WORLD beim Licht, die
// Detailstufe muss dort aber dieselbe sein wie im Bild.
uniform vec3 cam_pos = vec3(0.0);
uniform float wind_amp = 1.0;
// 1 = Punktmuster wechselt je Bild (TAA/FSR mitteln es), 0 = steht still (ohne zeitliche Glättung würde es flimmern)
uniform float jitter = 1.0;

float veg_hash(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

// Weiches Rauschen von 0 bis 1, ein Feld je Einheit
float veg_rauschen(vec2 p) {
	vec2 i = floor(p);
	vec2 f = p - i;
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(veg_hash(i), veg_hash(i + vec2(1.0, 0.0)), f.x), mix(veg_hash(i + vec2(0.0, 1.0)), veg_hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

// Interleaved Gradient Noise, je Bild verschoben: TAA mittelt das Punktmuster zu einer weichen Überblendung
float veg_dither(vec2 frag, float t) {
	float n = fract(52.9829189 * fract(dot(frag, vec2(0.06711056, 0.00583715))));
	return fract(n + t);
}

// Windversatz in Weltkoordinaten. h = Höhe über Grund, flex = 0 (Stamm) bis 1 (Zweigspitze), phase je Karte
vec3 veg_wind(vec3 root, vec3 wp, float h, float flex, float phase, float t) {
	float g = 0.55 + 0.30 * sin(dot(root.xz, vec2(0.021, 0.034)) + t * 0.55) + 0.25 * sin(dot(root.xz, vec2(-0.047, 0.028)) + t * 0.93);
	g *= wind_amp;
	float own = veg_hash(floor(root.xz * 4.0)) * 6.28;
	float lean = h * h * 0.00045 * g;
	vec3 o = vec3(lean * (0.7 + 0.5 * sin(t * 0.9 + own)), 0.0, lean * 0.6 * sin(t * 0.7 + own * 1.7));
	// Äste schwingen langsam, Blattkarten zittern schneller und kleiner
	float a = t * 1.7 + dot(wp, vec3(0.35, 0.22, 0.31)) + own;
	o += vec3(sin(a), 0.6 * sin(a * 1.27 + 1.0), cos(a * 0.83)) * flex * 0.045 * g;
	float b = t * (5.0 + 3.0 * phase) + phase * 40.0;
	o += vec3(sin(b), 0.7 * cos(b * 1.13), sin(b * 0.87 + 2.0)) * flex * flex * 0.018 * g;
	return o;
}

// Laub im Freien gegen das Einzelblatt im Scan: heller, weniger grün, mit mehr Rot und deutlich mehr Blau. Gemessen an elf Dresdner
// Fotos: Besonnte Kronen haben dort 0,31 bis 0,46 so viel Blau wie Grün, ihre dunklen Stellen noch 0,23 bis 0,41, und das besonnte Laub
// ist halb so hell wie eine helle Hauswand bis gleich hell
const vec3 LAUBFARBE = vec3(1.72, 1.36, 2.10);
// Helligkeit je Laubschicht (Reihenfolge LEAF in veg_trees.py). Die Scans sind verschieden hell belichtet, danach wäre der Ahorn
// heller als die Linde. In der Stadt ist es umgekehrt: Linde hell, Ahorn dazwischen, Kastanie und Eiche dunkel. Kiefer und
// Fichte haben im Scan schon genug Blau
const vec3 LAUBART[12] = { vec3(1.0), vec3(0.77), vec3(0.74), vec3(0.83), vec3(0.80), vec3(0.80), vec3(0.82), vec3(0.67, 0.80, 0.55),
	vec3(0.67, 0.80, 0.55), vec3(0.88), vec3(1.0), vec3(0.85) };

// Kräuter und Bodenpflanzen: Ihre Aufnahmen sind weniger grün als die der Bäume
const vec3 KRAUTFARBE = vec3(1.04, 0.94, 1.32);

// Farbe je Baum: Helligkeit und Farbton streuen um 5 bis 10 %, einzelne Bäume sind etwas gelblicher (Trockenheit, Sorte)
vec3 veg_baumton(vec2 root) {
	float a = veg_hash(floor(root * 8.0));
	float b = veg_hash(floor(root * 8.0) + 17.0);
	vec3 t = mix(vec3(0.93, 0.99, 1.05), vec3(1.07, 1.01, 0.95), a);
	t = mix(t, vec3(1.17, 1.05, 0.88), smoothstep(0.90, 1.0, b) * 0.7);
	return t * mix(0.91, 1.09, fract(a * 7.13 + b));
}

vec3 veg_tree_tint(vec2 root) {
	return veg_baumton(root) * LAUBFARBE;
}

// Rinde je Schicht (Reihenfolge BARK in veg_trees.py): Die Aufnahmen sind auf 0,08 bis 0,12 abgeglichen, trockene Rinde
// wirft aber 15 bis 25 % des Lichts zurück. Platane und Birke stimmen. Die Fernbilder enthalten die Rinde ohne diesen
// Faktor (veg_impostor.gd), deshalb gilt er nah und fern
const float RINDE[7] = {1.85, 1.60, 1.0, 1.95, 1.0, 1.85, 1.80};

// Spiegelung des Himmels im trockenen Laub. Die Normale fürs Himmelslicht zeigt nach oben, waagerecht gesehen streift der
// Blick sie also. Dort spiegelte ein Blatt 5 % des Himmels, seine eigene Farbe hat im Blau nur 2 %: Es wurde weißgrün.
// Wirkliche Blätter stehen kreuz und quer und verdecken einander, der streifende Glanz einer glatten Fläche fehlt
float veg_glanz(vec3 amb, vec3 v) {
	return 0.20 * smoothstep(0.0, 0.5, dot(amb, v));
}

// Himmelslicht in der Krone: Laub ist hell und durchscheinend, Mehrfachstreuung hellt das Innere auf. In den Fotos sind die dunklen
// Stellen einer besonnten Krone aber nur 0,02 bis 0,07 so hell wie die hellen, deshalb bleibt innen wenig
float veg_ao(float sky) {
	return mix(0.25, 1.0, sky);
}

// Umgebungslicht eines Blatts: Normale für die Abfrage und Anteil, der ankommt. Zeigt das Blatt nach unten, sähe es nur den
// dunklen Boden. Tatsächlich leuchtet es vom Himmel über ihm, der hindurchscheint: Dafür wird die Normale nach oben
// gespiegelt. Außen am Kronenrand liegt ein Blatt darüber, innen sind es viele (sky), Nadeln lassen wenig durch (thin).
// Das Licht kommt aus der Himmelsabfrage selbst, es folgt also Wetter und Tageszeit und glimmt nachts nicht
uniform float durchlicht = 1.0;

void veg_sky(vec3 n, vec3 up, float sky, float thin, out vec3 amb, out float ao) {
	float unten = clamp(-dot(n, up), 0.0, 1.0);
	amb = normalize(n + up * (0.55 + 2.0 * unten));
	ao = veg_ao(sky) * mix(1.0, durchlicht * mix(0.55, 1.0, sky) * mix(0.5, 1.0, thin), unten);
}

// Lücken in der Krone. Die Schattenkarte macht das Innere geschlossen dunkel, in Wirklichkeit trifft die Sonne durch Lücken
// einzelne Blätter und die leuchten von hinten. In Flecken von etwa 30 cm fragt das Laub den Schatten deshalb nicht am
// eigenen Ort ab, sondern dort, wo der Weg zur Sonne die eigene Krone verlässt. Weiter darf der Punkt nicht rücken: Er läge
// sonst hinter der Traufe eines nahen Hauses und dessen Schatten ginge verloren. Gilt nur gegen das Licht gesehen, die
// besonnte Seite behält ihre Tiefe.
// sonne = Richtung zur Sonne in Weltkoordinaten (TreeLOD), bei Dämmerung kürzer, nachts und bei Sträuchern null
uniform vec3 sonne = vec3(0.0);
uniform float luecke = 1.0;           // 0 = ohne Lücken

// Weg bis zum Rand der Krone als Ellipsoid. q und s in Halbachsen, q von der Mitte aus. Dazu 0,8 m, damit auch die äußersten
// Karten nicht mehr davor liegen
float veg_ausgang(vec3 q, vec3 s) {
	float a = max(dot(s, s), 1e-8);
	float b = dot(q, s);
	return max((sqrt(max(b * b - a * (dot(q, q) - 1.0), 0.0)) - b) / a, 0.0) + 0.8;
}

// Lage eines Punkts quer zur Sonne in Metern. p ab Stammfuß, s = sonne, hoch = Weltachse nach oben, alle im selben Raum.
// Leicht schräg entlang des Lichts, sonst lägen die Flecken aller Blattlagen gegen die Sonne gesehen übereinander
vec2 veg_quer(vec3 p, vec3 s, vec3 hoch, float baum) {
	vec3 l = s / max(length(s), 0.001);
	vec3 a = normalize(cross(l, hoch) + vec3(1e-4, 0.0, 0.0));
	return vec2(dot(p, a), dot(p, cross(a, l))) + vec2(0.45, 0.30) * dot(p, l) + baum * 40.0;
}

// Wie weit ein Punkt in einem Sonnenfleck liegt, 0 bis 1, mit weichem Rand von 10 bis 20 cm. quer = veg_quer, r = Zufall je
// Karte, v = Richtung zum Auge, s = sonne (beide in Sichtkoordinaten), fern = 1: Flecken kleiner als ein Bildpunkt, nur ihr Mittel
float veg_luecke(vec2 quer, float r, float sky, vec3 s, vec3 v, float fern) {
	float anteil = luecke * mix(0.16, 0.36, sky) * smoothstep(-0.6, 0.4, -dot(v, s)) * min(dot(s, s), 1.0);
	if (anteil < 0.005) {
		return 0.0;
	}
	// Zwei Lagen: runde Flecken, vom kleineren Rauschen ausgefranst. Die Schwelle trifft den Flächenanteil auf 1 % genau
	float n = veg_rauschen(quer / 0.34) * 0.7 + veg_rauschen(quer / 0.148 + 7.7) * 0.3 + (r - 0.5) * 0.08;
	float grenze = 0.235 * smoothstep(0.0, 0.08, anteil) + 0.55 * anteil;
	return mix(1.0 - smoothstep(grenze - 0.06, grenze + 0.06, n), anteil, fern);
}

// Licht durch ein einzelnes Blatt am Kronenrand, als Faktor auf die Blattfarbe: gelblicher als die Aufsicht, aber nicht grüner
const vec3 DURCH_RAND = vec3(1.02, 1.05, 0.72);

// Helligkeit von Blatt zu Blatt, Mittel 1. Ab etwa 8 m mitteln die Mip-Stufen die Blätter einer Karte zu einer glatten Fläche. Im Foto
// schwankt die Helligkeit dort weiter um rund 60 %, weil jedes Blatt anders zur Sonne steht und seinen Nachbarn beschattet.
// zelle = Lage auf der Karte in Blättern, punkt = Blätter je Bildpunkt. Erst einzelne Blätter, weiter weg Büschel aus zwei bis drei,
// was kleiner als ein Bildpunkt wird, geht in den Mittelwert über und flimmert nicht. Ein Zufallswert je Blatt, versetzt wie Ziegel:
// Weiches Rauschen braucht vier davon je Stufe und kostete in einer Allee 0,3 ms mehr
float veg_korn(vec2 zelle, float punkt) {
	bool grob = punkt > 0.65;
	float stark = grob ? 0.6 * (1.0 - smoothstep(0.8, 2.1, punkt)) : 1.3 * smoothstep(0.02, 0.10, punkt) * (1.0 - 0.7 * smoothstep(0.35, 0.65, punkt));
	zelle *= grob ? 0.4 : 1.0;
	zelle.x += 0.5 * mod(floor(zelle.y), 2.0);
	vec2 blatt = floor(zelle);
	vec2 rand = zelle - blatt;
	rand *= 1.0 - rand;
	return max(1.0 + (veg_hash(blatt) - 0.5) * 4.0 * min(rand.x, rand.y) * stark, 0.5);
}

// Farbe des Lichts, das durch ein Blatt kommt. fleck = veg_luecke: Das Licht in den Flecken ist schon durch andere Blätter
// gegangen, es ist schwächer und grüner als am freien Kronenrand. blatt = Grün der Blattzeichnung (linear): Adern und
// überlappende Blätter lassen weniger durch, ohne das wäre ein Fleck eine einfarbige Fläche
vec3 veg_durch(float fleck, float blatt) {
	return mix(DURCH_RAND, vec3(0.70, 0.80, 0.54), fleck) * mix(0.74, 1.69, smoothstep(0.045, 0.115, blatt));
}

// Blattlicht: weicher Übergang zur Schattenseite, Durchlicht gelbgrün und stark gegen die Sonne, matter Glanz
// sky = Himmelssicht: ein kleiner Teil des Sonnenlichts streut durch die Krone und erreicht auch beschattete Blätter.
// streu = Anteil im Inneren und außen
uniform vec2 streu = vec2(0.012, 0.05);

void veg_scatter(vec3 lc, float sky, float thin, inout vec3 dif) {
	dif += lc * 0.31831 * vec3(0.94, 1.0, 0.84) * thin * mix(streu.x, streu.y, sky);
}

// Anteil des Durchlichts je Lichtart: Laternen und Strahler leuchten eine Krone von unten an, das Durchlicht ginge dort
// durch viele Blattlagen statt durch eine. Mit dem vollen Wert der Sonne glimmen Kronen nachts gelbgrün.
float veg_trans(bool sun) {
	return sun ? 1.0 : 0.3;
}

// durch = Farbe und Stärke des Durchlichts
void veg_leaf_light_farbe(vec3 n, vec3 l, vec3 v, vec3 lc, float att, float gloss, vec3 durch, inout vec3 dif, inout vec3 spc) {
	float ndl = dot(n, l);
	float d = clamp((ndl + 0.18) / 1.39, 0.0, 1.0);
	float glow = clamp(-dot(v, l), 0.0, 1.0);
	float through = clamp(0.35 - ndl * 0.55, 0.0, 1.0) * 0.42 + glow * glow * glow * glow * 0.75;
	dif += lc * att * 0.31831 * (vec3(d) + durch * through);
	vec3 h = normalize(l + v);
	float s = pow(max(clamp(dot(n, h), 0.0, 1.0), 0.0), mix(14.0, 60.0, gloss)) * mix(0.35, 1.3, gloss);
	spc += lc * att * 0.31831 * s * 0.045 * clamp(ndl * 3.0 + 0.3, 0.0, 1.0);
}

void veg_leaf_light(vec3 n, vec3 l, vec3 v, vec3 lc, float att, float gloss, float thin, inout vec3 dif, inout vec3 spc) {
	veg_leaf_light_farbe(n, l, v, lc, att, gloss, DURCH_RAND * thin, dif, spc);
}
