// Strahlen gegen Dreiecksnetze: Verdeckung je Eckpunkt (wie Kit.bake_ao) und Vorschaubilder ohne Blender. Einfädig.
// Übersetzt strahl.py bei Bedarf selbst (cc -O3 -shared). Alle Punkte im Brückensystem (s, t, y).
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

typedef struct { float lo[3], hi[3]; int32_t l, n; } Kn;          // n > 0: Blatt mit n Dreiecken ab l, sonst Kinder l und l + 1
typedef struct { float a[3], e1[3], e2[3]; int32_t id; } Dr;
typedef struct { Kn *k; Dr *d; int nk, nd; } Baum;

static float *mitte_;
static int achse_;

static void huelle(const float *P, const int32_t *I, int a, int b, float *lo, float *hi) {
	for (int q = 0; q < 3; q++) { lo[q] = 1e30f; hi[q] = -1e30f; }
	for (int i = a; i < b; i++)
		for (int v = 0; v < 3; v++)
			for (int q = 0; q < 3; q++) {
				float x = P[I[i] * 9 + v * 3 + q];
				if (x < lo[q]) lo[q] = x;
				if (x > hi[q]) hi[q] = x;
			}
}

static float flaeche(const float *lo, const float *hi) {
	float x = hi[0] - lo[0], y = hi[1] - lo[1], z = hi[2] - lo[2];
	return x < 0 ? 0 : x * y + y * z + z * x;
}

static void teile(Baum *B, const float *P, int32_t *I, int kn, int a, int b, int tief) {
	Kn *K = &B->k[kn];
	huelle(P, I, a, b, K->lo, K->hi);
	int n = b - a;
	K->l = a; K->n = n;
	if (n <= 4 || tief > 60) return;
	float cl[3] = {1e30f, 1e30f, 1e30f}, ch[3] = {-1e30f, -1e30f, -1e30f};
	for (int i = a; i < b; i++) for (int q = 0; q < 3; q++) {
		float c = mitte_[I[i] * 3 + q];
		if (c < cl[q]) cl[q] = c;
		if (c > ch[q]) ch[q] = c;
	}
	float best = 1e30f, wo = 0; int ax = -1;
	enum { F = 16 };
	for (int q = 0; q < 3; q++) {
		float w = ch[q] - cl[q];
		if (w < 1e-6f) continue;
		int z[F] = {0}; float lo[F][3], hi[F][3];
		for (int f = 0; f < F; f++) for (int r = 0; r < 3; r++) { lo[f][r] = 1e30f; hi[f][r] = -1e30f; }
		for (int i = a; i < b; i++) {
			int f = (int)((mitte_[I[i] * 3 + q] - cl[q]) / w * F); if (f >= F) f = F - 1; if (f < 0) f = 0;
			z[f]++;
			for (int v = 0; v < 3; v++) for (int r = 0; r < 3; r++) {
				float x = P[I[i] * 9 + v * 3 + r];
				if (x < lo[f][r]) lo[f][r] = x;
				if (x > hi[f][r]) hi[f][r] = x;
			}
		}
		float R[F]; float l2[3] = {1e30f, 1e30f, 1e30f}, h2[3] = {-1e30f, -1e30f, -1e30f}; int m = 0;
		for (int f = F - 1; f > 0; f--) {
			for (int r = 0; r < 3; r++) { if (lo[f][r] < l2[r]) l2[r] = lo[f][r]; if (hi[f][r] > h2[r]) h2[r] = hi[f][r]; }
			m += z[f]; R[f] = m * flaeche(l2, h2);
		}
		for (int r = 0; r < 3; r++) { l2[r] = 1e30f; h2[r] = -1e30f; } m = 0;
		for (int f = 0; f < F - 1; f++) {
			for (int r = 0; r < 3; r++) { if (lo[f][r] < l2[r]) l2[r] = lo[f][r]; if (hi[f][r] > h2[r]) h2[r] = hi[f][r]; }
			m += z[f];
			float k = m * flaeche(l2, h2) + R[f + 1];
			if (m && m < n && k < best) { best = k; ax = q; wo = cl[q] + w * (f + 1) / F; }
		}
	}
	if (ax < 0 || (best > n * flaeche(K->lo, K->hi) && n <= 12)) return;
	int i = a, j = b - 1;
	while (i <= j) {
		if (mitte_[I[i] * 3 + ax] < wo) i++;
		else { int32_t t = I[i]; I[i] = I[j]; I[j] = t; j--; }
	}
	if (i == a || i == b) i = (a + b) / 2;
	int l = B->nk; B->nk += 2;
	K->l = l; K->n = 0;
	teile(B, P, I, l, a, i, tief + 1);
	teile(B, P, I, l + 1, i, b, tief + 1);
}

Baum *baue(const float *P, int n) {
	Baum *B = calloc(1, sizeof(Baum));
	int32_t *I = malloc(sizeof(int32_t) * (n + 1));
	mitte_ = malloc(sizeof(float) * 3 * (n + 1));
	for (int i = 0; i < n; i++) { I[i] = i; for (int q = 0; q < 3; q++) mitte_[i * 3 + q] = (P[i * 9 + q] + P[i * 9 + 3 + q] + P[i * 9 + 6 + q]) / 3; }
	B->k = malloc(sizeof(Kn) * (2 * n + 4)); B->nk = 1; B->nd = n;
	teile(B, P, I, 0, 0, n, 0);
	B->d = malloc(sizeof(Dr) * (n + 1));
	for (int i = 0; i < n; i++) {
		const float *p = P + I[i] * 9;
		for (int q = 0; q < 3; q++) { B->d[i].a[q] = p[q]; B->d[i].e1[q] = p[3 + q] - p[q]; B->d[i].e2[q] = p[6 + q] - p[q]; }
		B->d[i].id = I[i];
	}
	free(I); free(mitte_);
	return B;
}

void frei(Baum *B) { free(B->k); free(B->d); free(B); }

static inline int kasten(const Kn *k, const float *o, const float *iv, float tm, float *tn) {
	float a = 0, b = tm;
	for (int q = 0; q < 3; q++) {
		float x = (k->lo[q] - o[q]) * iv[q], y = (k->hi[q] - o[q]) * iv[q];
		float mi = x < y ? x : y, ma = x < y ? y : x;
		if (mi > a) a = mi;
		if (ma < b) b = ma;
	}
	*tn = a;
	return a <= b * 1.00001f;
}

// liefert die Nummer des Dreiecks oder -1; irgend: der erste Treffer genügt. aus: durchsichtige Stoffe je Dreieck (oder NULL)
static int schuss(const Baum *B, const float *o, const float *d, float tmax, int irgend, const uint8_t *aus, float *t, float *u, float *v) {
	float iv[3]; for (int q = 0; q < 3; q++) iv[q] = 1.0f / (fabsf(d[q]) < 1e-9f ? (d[q] < 0 ? -1e-9f : 1e-9f) : d[q]);
	int st[128], sp = 0, hit = -1; float tn;
	*t = tmax;
	if (!kasten(&B->k[0], o, iv, *t, &tn)) return -1;
	st[sp++] = 0;
	while (sp) {
		const Kn *k = &B->k[st[--sp]];
		if (!kasten(k, o, iv, *t, &tn)) continue;
		if (k->n) {
			for (int i = k->l; i < k->l + k->n; i++) {
				const Dr *D = &B->d[i];
				if (aus && aus[D->id]) continue;
				float px = d[1] * D->e2[2] - d[2] * D->e2[1], py = d[2] * D->e2[0] - d[0] * D->e2[2], pz = d[0] * D->e2[1] - d[1] * D->e2[0];
				float det = D->e1[0] * px + D->e1[1] * py + D->e1[2] * pz;
				if (fabsf(det) < 1e-14f) continue;
				float f = 1 / det, sx = o[0] - D->a[0], sy = o[1] - D->a[1], sz = o[2] - D->a[2];
				float uu = f * (sx * px + sy * py + sz * pz);
				if (uu < -1e-6f || uu > 1.000001f) continue;
				float qx = sy * D->e1[2] - sz * D->e1[1], qy = sz * D->e1[0] - sx * D->e1[2], qz = sx * D->e1[1] - sy * D->e1[0];
				float vv = f * (d[0] * qx + d[1] * qy + d[2] * qz);
				if (vv < -1e-6f || uu + vv > 1.000001f) continue;
				float tt = f * (D->e2[0] * qx + D->e2[1] * qy + D->e2[2] * qz);
				if (tt > 1e-5f && tt < *t) { *t = tt; *u = uu; *v = vv; hit = D->id; if (irgend) return hit; }
			}
		} else {
			float ta, tb;
			int a = kasten(&B->k[k->l], o, iv, *t, &ta), b = kasten(&B->k[k->l + 1], o, iv, *t, &tb);
			if (sp > 120) continue;
			if (a && b) { if (ta < tb) { st[sp++] = k->l + 1; st[sp++] = k->l; } else { st[sp++] = k->l; st[sp++] = k->l + 1; } }
			else if (a) st[sp++] = k->l;
			else if (b) st[sp++] = k->l + 1;
		}
	}
	return hit;
}

static void norm(float *v) { float l = sqrtf(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]); if (l > 1e-12f) { v[0] /= l; v[1] /= l; v[2] /= l; } }
static float dot(const float *a, const float *b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
static void basis(const float *n, float *t, float *q) {
	float h[3] = {0, 0, 1}; if (fabsf(n[2]) >= 0.9f) { h[0] = 1; h[2] = 0; }
	t[0] = n[1] * h[2] - n[2] * h[1]; t[1] = n[2] * h[0] - n[0] * h[2]; t[2] = n[0] * h[1] - n[1] * h[0]; norm(t);
	q[0] = n[1] * t[2] - n[2] * t[1]; q[1] = n[2] * t[0] - n[0] * t[2]; q[2] = n[0] * t[1] - n[1] * t[0];
}

// P, N, M: Punkt, Normale und Dreiecksmitte je Eckpunkt; FN: Außennormale je Dreieck des Baums. Regeln wie in Kit._ao
void verdeckung(const Baum *B, const float *FN, const float *P, const float *N, const float *M, int n, int strahlen, float weit, float *aus) {
	float *R = malloc(sizeof(float) * 3 * strahlen);
	for (int i = 0; i < strahlen; i++) {
		float z = sqrtf((i + 0.5f) / strahlen), r = sqrtf(1 - z * z), f = 2 * M_PI * i / 1.6180339887;
		R[i * 3] = r * cosf(f); R[i * 3 + 1] = r * sinf(f); R[i * 3 + 2] = z;
	}
	static const float stufen[5] = {0.15f, 0.3f, 0.5f, 0.7f, 0.9f};
	for (int e = 0; e < n; e++) {
		const float *p = P + e * 3, *nn = N + e * 3, *m = M + e * 3;
		float t[3], q[3]; basis(nn, t, q);
		float w[3] = {m[0] - p[0], m[1] - p[1], m[2] - p[2]}, l = sqrtf(dot(w, w)), f0 = 0.12f / (l > 1e-6f ? l : 1e-6f), best = 0;
		if (f0 > 0.3f) f0 = 0.3f;
		for (int g = -1; g < 5; g++) {
			float f = g < 0 ? f0 : stufen[g];
			if (f < f0) continue;
			float o[3]; for (int k = 0; k < 3; k++) o[k] = p[k] + w[k] * f + nn[k] * 0.015f;
			float s = 0; int hinten = 0;
			for (int i = 0; i < strahlen; i++) {
				float d[3], tt, u, v; for (int k = 0; k < 3; k++) d[k] = t[k] * R[i * 3] + q[k] * R[i * 3 + 1] + nn[k] * R[i * 3 + 2];
				int h = schuss(B, o, d, weit, 0, 0, &tt, &u, &v);
				s += h < 0 ? 1 : powf(tt / weit, 1.5f);
				if (h >= 0 && dot(FN + h * 3, d) > 0) hinten++;
			}
			if (hinten <= 0.3f * strahlen) { if (s / strahlen > best) best = s / strahlen; if (best > 0.08f) break; }
		}
		aus[e] = best;
	}
	free(R);
}

static uint32_t saat;
static float zuf(void) { saat ^= saat << 13; saat ^= saat >> 17; saat ^= saat << 5; return (saat >> 8) / 16777216.0f; }
static float ha(float a, float b) { float x = sinf(a * 127.1f + b * 311.7f) * 43758.5453f; return x - floorf(x); }
static float rausch(float x, float y) {
	float i = floorf(x), j = floorf(y), f = x - i, g = y - j; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g);
	return (ha(i, j) * (1 - f) + ha(i + 1, j) * f) * (1 - g) + (ha(i, j + 1) * (1 - f) + ha(i + 1, j + 1) * f) * g;
}
static float glatt(float a, float b, float x) { x = (x - a) / (b - a); x = x < 0 ? 0 : (x > 1 ? 1 : x); return x * x * (3 - 2 * x); }

typedef struct { float rgb[3], rau, metall, art, leucht, klar; } Stoff;   // art: 0 glatt, 1 Stein mit Fugen, 2 Wasser, 3 Boden

static void himmel(const float *d, float *c) {
	float h = d[2] < 0 ? 0 : d[2], f = powf(1 - h, 3);
	c[0] = 0.42f + 0.42f * f; c[1] = 0.56f + 0.32f * f; c[2] = 0.80f + 0.12f * f;
	if (d[2] < 0) { c[0] = 0.16f; c[1] = 0.15f; c[2] = 0.12f; }
}

// Farbe eines Treffers: Fugen wie in bridge_stone.gdshader (vereinfacht), Schichthöhe je Bauart aus H
static void stoff(const Stoff *m, const float *uv, const float *u2, const float *c, const float *H, float *a, float px) {
	for (int k = 0; k < 3; k++) a[k] = m->rgb[k];
	if (m->art == 1) {
		int kind = (int)(c[1] * 16 + 0.5f);
		float x = uv[0], y = uv[1], L = kind == 4 ? 1.35f : (kind == 1 ? 0.66f : (kind == 2 ? 0.95f : 1.12f)), h = kind == 4 || kind == 1 ? 1e9f : H[kind];
		float row = floorf(y / h), xs = x / L + ha(row, 3.7f) * 7, i = floorf(xs), e = (xs - i) * L, f = L - e;
		float em = e < f ? e : f; float r = y - row * h; if (h < 1e8f) { if (r < em) em = r; if (h - r < em) em = h - r; }
		float w = px > 0.009f ? px : 0.009f, fu = (1 - glatt(w * 0.5f, w * 1.5f, em)) * (0.009f / w);
		float ton = 0.86f + 0.28f * ha(i, row + kind * 17);
		float fl = 0.80f + 0.40f * (0.6f * rausch(x * 1.7f, y * 1.7f) + 0.4f * rausch(x * 6.1f, y * 6.1f));
		float ru = 0.62f + 0.38f * glatt(0.0f, 1.3f, u2[0] + 0.5f * rausch(x * 1.1f, 3));
		for (int k = 0; k < 3; k++) a[k] *= ton * fl * ru * (1 - 0.55f * fu);
	} else if (m->art == 3) {
		float f = 0.8f + 0.4f * rausch(uv[0] * 0.7f, uv[1] * 0.7f); for (int k = 0; k < 3; k++) a[k] *= f;
	}
}

// Nn, U1, U2, Co je Ecke (3 je Dreieck), Ma je Dreieck. kam: Ort, Blick, rechts, oben (12), f in Bildpunkten. aus: B * H * 3 linear
void bild(const Baum *B, const float *Nn, const float *U1, const float *U2, const float *Co, const int32_t *Ma, const Stoff *St, const uint8_t *klar,
	const float *kam, float f, int br, int ho, const float *sonne, float sonst, int proben, const float *H, float *aus) {
	saat = 2463534242u;
	int w = (int)ceilf(sqrtf(proben));
	for (int y = 0; y < ho; y++) for (int x = 0; x < br; x++) {
		float su[3] = {0, 0, 0};
		for (int s = 0; s < proben; s++) {
			float jx = ((s % w) + zuf()) / w, jy = ((s / w) + zuf()) * w / proben; if (jy > 1) jy -= 1;
			float a = (x + jx - br * 0.5f) / f, b = -(y + jy - ho * 0.5f) / f, d[3], o[3], g[3] = {1, 1, 1};
			for (int k = 0; k < 3; k++) { o[k] = kam[k]; d[k] = kam[3 + k] + kam[6 + k] * a + kam[9 + k] * b; } norm(d);
			for (int tiefe = 0; tiefe < 2; tiefe++) {
				float t, u, v; int h = schuss(B, o, d, 3000, 0, klar, &t, &u, &v);
				if (h < 0) { float c[3]; himmel(d, c); for (int k = 0; k < 3; k++) su[k] += g[k] * c[k] * sonst; break; }
				const float *n3 = Nn + h * 9, *c3 = Co + h * 12; float q = 1 - u - v, n[3], uv[2], u2[2], c[4], p[3], al[3];
				for (int k = 0; k < 3; k++) { n[k] = n3[k] * q + n3[3 + k] * u + n3[6 + k] * v; p[k] = o[k] + d[k] * t; }
				for (int k = 0; k < 2; k++) { uv[k] = U1[h * 6 + k] * q + U1[h * 6 + 2 + k] * u + U1[h * 6 + 4 + k] * v; u2[k] = U2[h * 6 + k] * q + U2[h * 6 + 2 + k] * u + U2[h * 6 + 4 + k] * v; }
				for (int k = 0; k < 4; k++) c[k] = c3[k] * q + c3[4 + k] * u + c3[8 + k] * v;
				norm(n); if (dot(n, d) > 0) for (int k = 0; k < 3; k++) n[k] = -n[k];
				const Stoff *m = St + Ma[h];
				if (m->art == 2 && tiefe == 0) {                     // Wasser: Spiegelung mit kleinen Wellen
					n[0] += (rausch(p[0] * 1.3f, p[1] * 2.1f) - 0.5f) * 0.10f; n[1] += (rausch(p[0] * 2.3f + 9, p[1] * 1.7f) - 0.5f) * 0.10f; norm(n);
					float dn = dot(d, n), fr = 0.04f + 0.96f * powf(1 + dn, 5); if (fr > 1) fr = 1;
					for (int k = 0; k < 3; k++) { su[k] += g[k] * (1 - fr) * m->rgb[k]; g[k] *= fr; d[k] -= 2 * dn * n[k]; o[k] = p[k] + n[k] * 0.02f; } norm(d);
					continue;
				}
				stoff(m, uv, u2, c, H, al, t / f);
				float o2[3]; for (int k = 0; k < 3; k++) o2[k] = p[k] + n[k] * 0.004f - d[k] * 0.001f;
				float nl = dot(n, sonne), li[3] = {0, 0, 0}, tt, uu, vv;
				if (nl > 0) {
					float so[3]; for (int k = 0; k < 3; k++) so[k] = sonne[k] + (zuf() - 0.5f) * 0.012f; norm(so);
					if (schuss(B, o2, so, 400, 1, klar, &tt, &uu, &vv) < 0) {
						float hv[3]; for (int k = 0; k < 3; k++) hv[k] = so[k] - d[k]; norm(hv);
						float r2 = m->rau * m->rau; r2 *= r2; float nh = dot(n, hv), dd = nh * nh * (r2 - 1) + 1, sp = r2 / (4 * dd * dd + 1e-6f);
						if (sp > 12) sp = 12;
						for (int k = 0; k < 3; k++) { float f0 = 0.04f * (1 - m->metall) + al[k] * m->metall; li[k] += nl * 2.9f * (k == 2 ? 0.86f : (k == 1 ? 0.95f : 1.0f)) * (al[k] * (1 - m->metall * 0.8f) + f0 * sp); }
					}
				}
				float r1 = zuf(), r2 = 6.2831853f * zuf(), rr = sqrtf(r1), tb[3], qb[3], e[3], hc[3]; basis(n, tb, qb);
				for (int k = 0; k < 3; k++) e[k] = tb[k] * rr * cosf(r2) + qb[k] * rr * sinf(r2) + n[k] * sqrtf(1 - r1);
				int h2 = schuss(B, o2, e, 60, 0, klar, &tt, &uu, &vv);
				if (h2 < 0) himmel(e, hc);
				else { const float *r = St[Ma[h2]].rgb; const float *fn = Nn + h2 * 9; float s2 = dot(fn, sonne); if (dot(fn, e) > 0) s2 = -s2; s2 = 0.16f + 0.5f * (s2 > 0 ? s2 : 0); for (int k = 0; k < 3; k++) hc[k] = r[k] * s2; if (St[Ma[h2]].art == 2) { hc[0] = 0.26f; hc[1] = 0.31f; hc[2] = 0.36f; } }
				for (int k = 0; k < 3; k++) su[k] += g[k] * (li[k] + al[k] * hc[k] * sonst + m->leucht * m->rgb[k]);
				break;
			}
		}
		for (int k = 0; k < 3; k++) aus[(y * br + x) * 3 + k] = su[k] / proben;
	}
}
