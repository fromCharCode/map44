// Verdeckung und Anstrahlung je Punkt für den Bau ohne Blender (backofen.py). Einfädig, übersetzt sich beim ersten Aufruf selbst.
// Regeln wie beim Backen mit Cycles: Verdeckung nach dem Kosinus gewichtet mit fester Reichweite, Leuchten als kleine Kugeln,
// dazu Licht, das andere Flächen zurückwerfen.
#include <math.h>
#include <stdint.h>
#include <stdlib.h>

typedef struct { float lo[3], hi[3]; int32_t l, n; } Knoten;       // n > 0: Blatt mit n Dreiecken ab l, sonst Kinder l und l + 1
typedef struct { float a[3], u[3], v[3], hell; } Dreieck;          // hell: Anteil des Lichts, den die Fläche zurückwirft
typedef struct { Knoten *k; Dreieck *d; int nk; } Baum;

static const float *P_;
static float *M_;

static void huelle(const int32_t *I, int a, int b, float *lo, float *hi) {
	for (int q = 0; q < 3; q++) { lo[q] = 1e30f; hi[q] = -1e30f; }
	for (int i = a; i < b; i++)
		for (int v = 0; v < 9; v++) {
			float x = P_[(size_t)I[i] * 9 + v];
			if (x < lo[v % 3]) lo[v % 3] = x;
			if (x > hi[v % 3]) hi[v % 3] = x;
		}
}

static float mass(const float *lo, const float *hi) {
	float x = hi[0] - lo[0], y = hi[1] - lo[1], z = hi[2] - lo[2];
	return x < 0 ? 0 : x * y + y * z + z * x;
}

// Teilt dort, wo Oberfläche mal Zahl der Dreiecke am kleinsten wird (zwölf Fächer je Achse)
static void teile(Baum *B, int32_t *I, int kn, int a, int b, int tief) {
	Knoten *K = &B->k[kn];
	huelle(I, a, b, K->lo, K->hi);
	K->l = a; K->n = b - a;
	if (b - a <= 4 || tief > 56) return;
	float best = 1e30f, wo = 0;
	int ax = -1;
	enum { F = 12 };
	for (int q = 0; q < 3; q++) {
		float cl = 1e30f, ch = -1e30f;
		for (int i = a; i < b; i++) { float c = M_[(size_t)I[i] * 3 + q]; if (c < cl) cl = c; if (c > ch) ch = c; }
		if (ch - cl < 1e-6f) continue;
		int z[F] = {0};
		float lo[F][3], hi[F][3], R[F] = {0}, l[3], h[3];
		for (int f = 0; f < F; f++) for (int r = 0; r < 3; r++) { lo[f][r] = 1e30f; hi[f][r] = -1e30f; }
		for (int i = a; i < b; i++) {
			int f = (int)((M_[(size_t)I[i] * 3 + q] - cl) / (ch - cl) * F);
			f = f < 0 ? 0 : (f >= F ? F - 1 : f);
			z[f]++;
			for (int v = 0; v < 9; v++) { float x = P_[(size_t)I[i] * 9 + v]; if (x < lo[f][v % 3]) lo[f][v % 3] = x; if (x > hi[f][v % 3]) hi[f][v % 3] = x; }
		}
		int m = 0;
		for (int r = 0; r < 3; r++) { l[r] = 1e30f; h[r] = -1e30f; }
		for (int f = F - 1; f > 0; f--) {
			for (int r = 0; r < 3; r++) { if (lo[f][r] < l[r]) l[r] = lo[f][r]; if (hi[f][r] > h[r]) h[r] = hi[f][r]; }
			m += z[f]; R[f] = m * mass(l, h);
		}
		m = 0;
		for (int r = 0; r < 3; r++) { l[r] = 1e30f; h[r] = -1e30f; }
		for (int f = 0; f < F - 1; f++) {
			for (int r = 0; r < 3; r++) { if (lo[f][r] < l[r]) l[r] = lo[f][r]; if (hi[f][r] > h[r]) h[r] = hi[f][r]; }
			m += z[f];
			float k = m * mass(l, h) + R[f + 1];
			if (m && m < b - a && k < best) { best = k; ax = q; wo = cl + (ch - cl) * (f + 1) / F; }
		}
	}
	if (ax < 0) return;
	int i = a, j = b - 1;
	while (i <= j) {
		if (M_[(size_t)I[i] * 3 + ax] < wo) i++;
		else { int32_t t = I[i]; I[i] = I[j]; I[j] = t; j--; }
	}
	if (i == a || i == b) i = (a + b) / 2;
	int l = B->nk;
	B->nk += 2;
	K->l = l; K->n = 0;
	teile(B, I, l, a, i, tief + 1);
	teile(B, I, l + 1, i, b, tief + 1);
}

Baum *baue(const float *P, const float *hell, int n) {
	Baum *B = calloc(1, sizeof(Baum));
	int32_t *I = malloc(sizeof(int32_t) * (n + 1));
	P_ = P;
	M_ = malloc(sizeof(float) * 3 * (size_t)(n + 1));
	for (int i = 0; i < n; i++) { I[i] = i; for (int q = 0; q < 3; q++) M_[(size_t)i * 3 + q] = (P[(size_t)i * 9 + q] + P[(size_t)i * 9 + 3 + q] + P[(size_t)i * 9 + 6 + q]) / 3; }
	B->k = malloc(sizeof(Knoten) * (2 * (size_t)n + 4));
	B->nk = 1;
	teile(B, I, 0, 0, n, 0);
	B->d = malloc(sizeof(Dreieck) * (size_t)(n + 1));
	for (int i = 0; i < n; i++) {
		const float *p = P + (size_t)I[i] * 9;
		B->d[i].hell = hell[I[i]];
		for (int q = 0; q < 3; q++) { B->d[i].a[q] = p[q]; B->d[i].u[q] = p[3 + q] - p[q]; B->d[i].v[q] = p[6 + q] - p[q]; }
	}
	free(I); free(M_);
	return B;
}

void frei(Baum *B) { free(B->k); free(B->d); free(B); }

static inline int kasten(const Knoten *k, const float *o, const float *iv, float tm, float *tn) {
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

// Platz des getroffenen Dreiecks oder -1; irgend: der erste Treffer genügt
static int schuss(const Baum *B, const float *o, const float *d, float *t, int irgend) {
	float iv[3], tn;
	for (int q = 0; q < 3; q++) iv[q] = 1.0f / (fabsf(d[q]) < 1e-9f ? 1e-9f : d[q]);
	int st[128], sp = 0, hit = -1;
	st[sp++] = 0;
	while (sp) {
		const Knoten *k = &B->k[st[--sp]];
		if (!kasten(k, o, iv, *t, &tn)) continue;
		if (k->n) {
			for (int i = k->l; i < k->l + k->n; i++) {
				const Dreieck *D = &B->d[i];
				float px = d[1] * D->v[2] - d[2] * D->v[1], py = d[2] * D->v[0] - d[0] * D->v[2], pz = d[0] * D->v[1] - d[1] * D->v[0];
				float det = D->u[0] * px + D->u[1] * py + D->u[2] * pz;
				if (fabsf(det) < 1e-14f) continue;
				float f = 1 / det, sx = o[0] - D->a[0], sy = o[1] - D->a[1], sz = o[2] - D->a[2];
				float a = f * (sx * px + sy * py + sz * pz);
				if (a < 0 || a > 1) continue;
				float qx = sy * D->u[2] - sz * D->u[1], qy = sz * D->u[0] - sx * D->u[2], qz = sx * D->u[1] - sy * D->u[0];
				float b = f * (d[0] * qx + d[1] * qy + d[2] * qz);
				if (b < 0 || a + b > 1) continue;
				float w = f * (D->v[0] * qx + D->v[1] * qy + D->v[2] * qz);
				if (w > 1e-4f && w < *t) { *t = w; hit = i; if (irgend) return hit; }
			}
		} else if (sp < 124) {
			float ta, tb;
			int a = kasten(&B->k[k->l], o, iv, *t, &ta), b = kasten(&B->k[k->l + 1], o, iv, *t, &tb);
			if (a && b) { int z = ta < tb; st[sp++] = k->l + z; st[sp++] = k->l + 1 - z; }
			else if (a) st[sp++] = k->l;
			else if (b) st[sp++] = k->l + 1;
		}
	}
	return hit;
}

static float dot(const float *a, const float *b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
static void norm(float *v) { float l = sqrtf(dot(v, v)); if (l > 1e-12f) for (int q = 0; q < 3; q++) v[q] /= l; }
static uint32_t saat = 2463534242u;
static float zuf(void) { saat ^= saat << 13; saat ^= saat >> 17; saat ^= saat << 5; return (saat >> 8) / 16777216.0f; }

// i-te von n Richtungen im Halbraum um N, dicht nach dem Kosinus, je Punkt um w gedreht
static void richtung(const float *N, int i, int n, float w, float *d) {
	float h[3] = {0, 0, 0}, t[3], q[3];
	h[fabsf(N[1]) < .8f ? 1 : 0] = 1;
	t[0] = h[1] * N[2] - h[2] * N[1]; t[1] = h[2] * N[0] - h[0] * N[2]; t[2] = h[0] * N[1] - h[1] * N[0];
	norm(t);
	q[0] = N[1] * t[2] - N[2] * t[1]; q[1] = N[2] * t[0] - N[0] * t[2]; q[2] = N[0] * t[1] - N[1] * t[0];
	float r2 = (i + .5f) / n, r = sqrtf(r2), f = 2.39996323f * i + w, z = sqrtf(1 - r2);
	for (int k = 0; k < 3; k++) d[k] = t[k] * r * cosf(f) + q[k] * r * sinf(f) + N[k] * z;
}

static const float VOR = .003f;                                    // Abstand der Strahlen von der eigenen Fläche

void verdeckung(const Baum *B, const float *P, const float *N, int n, int strahlen, float weit, float *aus) {
	for (int e = 0; e < n; e++) {
		const float *p = P + (size_t)e * 3, *nn = N + (size_t)e * 3;
		float o[3], w = 6.2831853f * zuf();
		int offen = 0;
		for (int k = 0; k < 3; k++) o[k] = p[k] + nn[k] * VOR;
		for (int i = 0; i < strahlen; i++) {
			float d[3], t = weit;
			richtung(nn, i, strahlen, w, d);
			offen += schuss(B, o, d, &t, 1) < 0;
		}
		aus[e] = (float)offen / strahlen;
	}
}

// Beleuchtung eines Punktes durch alle Leuchten L = (x, y, z, Watt); proben je Leuchte. Bei proben = 0 wird eine Leuchte nach ihrem Anteil ausgelost.
// Gemessen wird bis zu Punkten in der Kugel: Eine Leuchte, die halb unter einer Platte steckt, erhellt sie trotzdem
static float direkt(const Baum *B, const float *p, const float *n, const float *L, int nl, float r, int proben) {
	float g[256], s = 0, o[3];
	if (nl > 256) nl = 256;
	for (int l = 0; l < nl; l++) {
		float d[3];
		for (int k = 0; k < 3; k++) d[k] = L[l * 4 + k] - p[k];
		float q = dot(d, d) + 1e-6f, c = (dot(d, n) + r) / sqrtf(q);
		g[l] = c > 0 ? L[l * 4 + 3] * (c < 1 ? c : 1) / q : 0;
		s += g[l];
	}
	if (s <= 0) return 0;
	for (int k = 0; k < 3; k++) o[k] = p[k] + n[k] * VOR;
	float e = 0;
	int a = 0, b = nl, m = proben;
	if (!proben) { float x = zuf() * s; while (a < nl - 1 && x > g[a]) x -= g[a++]; b = a + 1; m = 1; }
	for (int l = a; l < b; l++) {
		if (g[l] < s * .002f) continue;
		float hell = 0;
		for (int i = 0; i < m; i++) {
			float z[3], d[3], t = 1;
			do for (int k = 0; k < 3; k++) z[k] = 2 * zuf() - 1; while (dot(z, z) > 1);
			for (int k = 0; k < 3; k++) d[k] = L[l * 4 + k] + r * z[k] - o[k];
			float c = dot(d, n), q = dot(d, d) + .01f;
			if (c > 0 && schuss(B, o, d, &t, 1) < 0) hell += L[l * 4 + 3] * c / (q * sqrtf(q));
		}
		e += (proben ? 1 : s / g[l]) * hell / m;
	}
	return e;
}

void anstrahlung(const Baum *B, const float *P, const float *N, int n, const float *L, int nl, float r, int proben, int runden, float *aus) {
	for (int e = 0; e < n; e++) {
		const float *p = P + (size_t)e * 3, *nn = N + (size_t)e * 3;
		float s = direkt(B, p, nn, L, nl, r, proben), w = 6.2831853f * zuf(), z = 0;
		for (int i = 0; i < runden; i++) {
			float o[3], q[3], m[3], d[3], stark = 1;
			for (int k = 0; k < 3; k++) { o[k] = p[k] + nn[k] * VOR; m[k] = nn[k]; }
			for (int sprung = 0; sprung < 4; sprung++) {
				float t = 150;
				if (sprung) richtung(m, (int)(zuf() * 64), 64, 6.2831853f * zuf(), d);
				else richtung(nn, i, runden, w, d);
				int h = schuss(B, o, d, &t, 0);
				if (h < 0) break;
				const Dreieck *D = &B->d[h];
				m[0] = D->u[1] * D->v[2] - D->u[2] * D->v[1]; m[1] = D->u[2] * D->v[0] - D->u[0] * D->v[2]; m[2] = D->u[0] * D->v[1] - D->u[1] * D->v[0];
				norm(m);
				if (dot(m, d) > 0) for (int k = 0; k < 3; k++) m[k] = -m[k];
				for (int k = 0; k < 3; k++) q[k] = o[k] + d[k] * t;
				stark *= D->hell;
				z += stark * direkt(B, q, m, L, nl, r, 0);
				for (int k = 0; k < 3; k++) o[k] = q[k] + m[k] * VOR;
			}
		}
		aus[e] = s + (runden ? z / runden : 0);
	}
}

// Licht ferner Leuchten aus nr Richtungen (Einheitsvektor zur Leuchte, Stärke): für die Figuren
void sonnen(const Baum *B, const float *P, const float *N, int n, const float *R, int nr, float *aus) {
	for (int e = 0; e < n; e++) {
		const float *p = P + (size_t)e * 3, *nn = N + (size_t)e * 3;
		float o[3], s = 0;
		for (int k = 0; k < 3; k++) o[k] = p[k] + nn[k] * VOR;
		for (int i = 0; i < nr; i++) {
			float c = dot(nn, R + i * 4), t = 60;
			if (c > 0 && schuss(B, o, R + i * 4, &t, 1) < 0) s += c * R[i * 4 + 3];
		}
		aus[e] = s;
	}
}
