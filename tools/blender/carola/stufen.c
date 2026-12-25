// Netzverringerung durch Kantenzusammenzug mit quadratischem Fehlermaß (Garland und Heckbert 1997). Einfädig, von stufen.py aufgerufen.
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

typedef struct { double a[10]; } Qu;
typedef struct { double f; int32_t a, b, va, vb; } Ka;

static Ka *H; static int nh, ch;
static void rein(Ka k) {
	if (nh == ch) { ch = ch ? ch * 2 : 1024; H = realloc(H, sizeof(Ka) * ch); }
	int i = nh++;
	while (i && H[(i - 1) / 2].f > k.f) { H[i] = H[(i - 1) / 2]; i = (i - 1) / 2; }
	H[i] = k;
}
static Ka raus(void) {
	Ka r = H[0], k = H[--nh]; int i = 0;
	for (;;) { int j = 2 * i + 1; if (j >= nh) break; if (j + 1 < nh && H[j + 1].f < H[j].f) j++; if (H[j].f >= k.f) break; H[i] = H[j]; i = j; }
	if (nh) H[i] = k;
	return r;
}
static void ebene(Qu *q, const double *n, double d, double w) {
	double v[4] = {n[0], n[1], n[2], d}; int k = 0;
	for (int i = 0; i < 4; i++) for (int j = i; j < 4; j++) q->a[k++] += w * v[i] * v[j];
}
static double wert(const Qu *q, const Qu *r, const double *p) {
	double a[10]; for (int i = 0; i < 10; i++) a[i] = q->a[i] + r->a[i];
	double x = p[0], y = p[1], z = p[2];
	return a[0] * x * x + 2 * a[1] * x * y + 2 * a[2] * x * z + 2 * a[3] * x + a[4] * y * y + 2 * a[5] * y * z + 2 * a[6] * y + a[7] * z * z + 2 * a[8] * z + a[9];
}
static double *P; static int32_t *T; static uint8_t *weg; static Qu *Q; static int32_t **An; static int32_t *na, *ca, *Ve; static uint8_t *tot;

static void lege(int v, int t) { if (na[v] == ca[v]) { ca[v] = ca[v] ? ca[v] * 2 : 8; An[v] = realloc(An[v], sizeof(int32_t) * ca[v]); } An[v][na[v]++] = t; }
static double kosten(int a, int b, double *z) {
	double best = 1e300;
	for (int i = 0; i < 3; i++) {
		double p[3]; for (int k = 0; k < 3; k++) p[k] = i == 0 ? P[a * 3 + k] : (i == 1 ? P[b * 3 + k] : (P[a * 3 + k] + P[b * 3 + k]) / 2);
		double f = wert(&Q[a], &Q[b], p); if (f < best) { best = f; memcpy(z, p, sizeof(p)); }
	}
	double l = 0; for (int k = 0; k < 3; k++) { double d = P[a * 3 + k] - P[b * 3 + k]; l += d * d; }
	return best + 1e-9 * l;                                        // kurze Kanten zuerst, wenn der Fehler gleich ist
}
static int kippt(int v, int o, const double *z) {
	for (int i = 0; i < na[v]; i++) {
		int t = An[v][i]; if (weg[t]) continue;
		int32_t *d = T + t * 3; if (d[0] == o || d[1] == o || d[2] == o) continue;
		double q[3][3], r[3][3];
		for (int j = 0; j < 3; j++) for (int k = 0; k < 3; k++) { q[j][k] = P[d[j] * 3 + k]; r[j][k] = d[j] == v ? z[k] : q[j][k]; }
		double n[2][3];
		for (int s = 0; s < 2; s++) { double (*e)[3] = s ? r : q; double u[3], w[3]; for (int k = 0; k < 3; k++) { u[k] = e[1][k] - e[0][k]; w[k] = e[2][k] - e[0][k]; }
			n[s][0] = u[1] * w[2] - u[2] * w[1]; n[s][1] = u[2] * w[0] - u[0] * w[2]; n[s][2] = u[0] * w[1] - u[1] * w[0]; }
		double p = 0, a = 0, b = 0; for (int k = 0; k < 3; k++) { p += n[0][k] * n[1][k]; a += n[0][k] * n[0][k]; b += n[1][k] * n[1][k]; }
		if (b < 1e-22 || p < 0.15 * sqrt(a * b)) return 1;
	}
	return 0;
}

// p: nv * 3 Punkte, t: nt * 3 Ecken. fest: Punkte, die bleiben. Liefert die Zahl der Dreiecke, t und p werden überschrieben, neu[v]: wohin v wanderte
int verringere(double *p, int nv, int32_t *t, int nt, int ziel, double grenze, double rand, int32_t *neu) {
	P = p; T = t; weg = calloc(nt + 1, 1); Q = calloc(nv + 1, sizeof(Qu)); An = calloc(nv + 1, sizeof(void *)); na = calloc(nv + 1, 4); ca = calloc(nv + 1, 4); Ve = calloc(nv + 1, 4); tot = calloc(nv + 1, 1);
	H = 0; nh = ch = 0;
	for (int v = 0; v < nv; v++) neu[v] = v;
	for (int i = 0; i < nt; i++) for (int j = 0; j < 3; j++) lege(t[i * 3 + j], i);
	for (int i = 0; i < nt; i++) {
		int32_t *d = t + i * 3; double u[3], w[3], n[3];
		for (int k = 0; k < 3; k++) { u[k] = p[d[1] * 3 + k] - p[d[0] * 3 + k]; w[k] = p[d[2] * 3 + k] - p[d[0] * 3 + k]; }
		n[0] = u[1] * w[2] - u[2] * w[1]; n[1] = u[2] * w[0] - u[0] * w[2]; n[2] = u[0] * w[1] - u[1] * w[0];
		double l = sqrt(n[0] * n[0] + n[1] * n[1] + n[2] * n[2]); if (l < 1e-14) continue;
		for (int k = 0; k < 3; k++) n[k] /= l;
		double e = -(n[0] * p[d[0] * 3] + n[1] * p[d[0] * 3 + 1] + n[2] * p[d[0] * 3 + 2]);
		for (int j = 0; j < 3; j++) ebene(&Q[d[j]], n, e, l / 2);
		for (int j = 0; j < 3; j++) {                              // offene Kante: senkrechte Ebene hält den Rand
			int a = d[j], b = d[(j + 1) % 3], z = 0;
			for (int q = 0; q < na[a]; q++) { int32_t *f = t + An[a][q] * 3; if (f[0] == b || f[1] == b || f[2] == b) z++; }
			if (z != 1) continue;
			double c[3], m[3]; for (int k = 0; k < 3; k++) c[k] = p[b * 3 + k] - p[a * 3 + k];
			m[0] = c[1] * n[2] - c[2] * n[1]; m[1] = c[2] * n[0] - c[0] * n[2]; m[2] = c[0] * n[1] - c[1] * n[0];
			double q = sqrt(m[0] * m[0] + m[1] * m[1] + m[2] * m[2]); if (q < 1e-12) continue;
			for (int k = 0; k < 3; k++) m[k] /= q;
			double g = -(m[0] * p[a * 3] + m[1] * p[a * 3 + 1] + m[2] * p[a * 3 + 2]);
			ebene(&Q[a], m, g, rand * q * q); ebene(&Q[b], m, g, rand * q * q);
		}
	}
	for (int i = 0; i < nt; i++) for (int j = 0; j < 3; j++) { int a = t[i * 3 + j], b = t[i * 3 + (j + 1) % 3]; if (a < b || 1) { double z[3]; if (a != b) rein((Ka){kosten(a, b, z), a, b, 0, 0}); } }
	int n = nt;
	for (int i = 0; i < nt; i++) if (t[i * 3] == t[i * 3 + 1] || t[i * 3 + 1] == t[i * 3 + 2] || t[i * 3] == t[i * 3 + 2]) { weg[i] = 1; n--; }
	while (n > ziel && nh) {
		Ka k = raus(); int a = k.a, b = k.b;
		if (tot[a] || tot[b] || k.va != Ve[a] || k.vb != Ve[b]) continue;
		if (k.f > grenze) break;
		double z[3]; kosten(a, b, z);
		if (kippt(a, b, z) || kippt(b, a, z)) continue;
		memcpy(p + a * 3, z, sizeof(z)); tot[b] = 1; neu[b] = a; Ve[a]++;
		for (int i = 0; i < 10; i++) Q[a].a[i] += Q[b].a[i];
		for (int i = 0; i < na[b]; i++) {
			int f = An[b][i]; if (weg[f]) continue; int32_t *d = t + f * 3;
			for (int j = 0; j < 3; j++) if (d[j] == b) d[j] = a;
			if (d[0] == d[1] || d[1] == d[2] || d[0] == d[2]) { weg[f] = 1; n--; } else lege(a, f);
		}
		int m = 0; for (int i = 0; i < na[a]; i++) if (!weg[An[a][i]]) { int s = 0; for (int j = 0; j < m; j++) s |= An[a][j] == An[a][i]; if (!s) An[a][m++] = An[a][i]; } na[a] = m;
		for (int i = 0; i < m; i++) for (int j = 0; j < 3; j++) { int c = t[An[a][i] * 3 + j]; double y[3]; if (c != a) rein((Ka){kosten(a, c, y), a, c, Ve[a], Ve[c]}); }
	}
	int o = 0; for (int i = 0; i < nt; i++) if (!weg[i]) { memmove(t + o * 3, t + i * 3, 12); o++; }
	for (int v = 0; v < nv; v++) { int x = v; while (neu[x] != x) x = neu[x]; neu[v] = x; }
	for (int v = 0; v < nv; v++) free(An[v]);
	free(weg); free(Q); free(An); free(na); free(ca); free(Ve); free(tot); free(H);
	return o;
}
