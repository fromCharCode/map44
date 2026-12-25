/* Rechenkern für den Modellbau ohne Blender (ohne_blender.py): Dreiecksbaum mit Strahlverfolgung für Verdeckung und Anstrahlung,
   dazu das Verringern von Netzen durch Zusammenziehen der Kanten mit dem kleinsten Fehler. Einfädig, nur C99. */
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

typedef struct { float lo[3]; int32_t a; float hi[3]; int32_t n; } Knoten;     /* n > 0: Blatt ab a; sonst Kinder a und a + 1 */
typedef struct { float v[3], e1[3], e2[3]; int32_t nr; } Drei;
typedef struct { Knoten *k; Drei *d; int32_t nk, nd; float *farbe; } Baum;

static void grenze(const float *P, const int32_t *F, const int32_t *I, int a, int b, float *lo, float *hi) {
    for (int c = 0; c < 3; c++) { lo[c] = 1e30f; hi[c] = -1e30f; }
    for (int i = a; i < b; i++) for (int e = 0; e < 3; e++) for (int c = 0; c < 3; c++) {
        float x = P[3 * F[3 * I[i] + e] + c];
        if (x < lo[c]) lo[c] = x;
        if (x > hi[c]) hi[c] = x;
    }
}

static float flaeche(const float *lo, const float *hi) {
    float a = hi[0] - lo[0], b = hi[1] - lo[1], c = hi[2] - lo[2];
    return a < 0 ? 0 : a * b + b * c + c * a;
}

#define FACH 14
Baum *baum_neu(const float *P, const int32_t *F, const float *farbe, int nf) {
    Baum *B = calloc(1, sizeof(Baum));
    int32_t *I = malloc(sizeof(int32_t) * (nf + 1));
    float *M = malloc(sizeof(float) * 3 * (nf + 1));
    for (int i = 0; i < nf; i++) {
        I[i] = i;
        for (int c = 0; c < 3; c++) M[3 * i + c] = (P[3 * F[3 * i] + c] + P[3 * F[3 * i + 1] + c] + P[3 * F[3 * i + 2] + c]) / 3;
    }
    B->k = malloc(sizeof(Knoten) * (2 * nf + 2));
    B->nk = 1; B->nd = nf;
    int stapel[256][3], s = 0;
    stapel[s][0] = 0; stapel[s][1] = 0; stapel[s++][2] = nf;
    while (s) {
        s--;
        int k = stapel[s][0], a = stapel[s][1], b = stapel[s][2];
        Knoten *K = &B->k[k];
        grenze(P, F, I, a, b, K->lo, K->hi);
        K->a = a; K->n = b - a;
        if (b - a <= 4 || s > 250) continue;
        float lo[3] = {1e30f, 1e30f, 1e30f}, hi[3] = {-1e30f, -1e30f, -1e30f};
        for (int i = a; i < b; i++) for (int c = 0; c < 3; c++) {
            float x = M[3 * I[i] + c];
            if (x < lo[c]) lo[c] = x;
            if (x > hi[c]) hi[c] = x;
        }
        float best = 1e30f; int ba = -1, bf = 0;
        for (int c = 0; c < 3; c++) {
            float w = hi[c] - lo[c];
            if (w < 1e-6f) continue;
            float fl[FACH][3], fh[FACH][3]; int z[FACH] = {0};
            for (int f = 0; f < FACH; f++) for (int q = 0; q < 3; q++) { fl[f][q] = 1e30f; fh[f][q] = -1e30f; }
            for (int i = a; i < b; i++) {
                int f = (int)((M[3 * I[i] + c] - lo[c]) / w * FACH);
                if (f >= FACH) f = FACH - 1;
                z[f]++;
                for (int e = 0; e < 3; e++) for (int q = 0; q < 3; q++) {
                    float x = P[3 * F[3 * I[i] + e] + q];
                    if (x < fl[f][q]) fl[f][q] = x;
                    if (x > fh[f][q]) fh[f][q] = x;
                }
            }
            float ra[FACH]; int rz[FACH];
            float ql[3] = {1e30f, 1e30f, 1e30f}, qh[3] = {-1e30f, -1e30f, -1e30f}; int m = 0;
            for (int f = FACH - 1; f > 0; f--) {
                for (int q = 0; q < 3; q++) { if (fl[f][q] < ql[q]) ql[q] = fl[f][q]; if (fh[f][q] > qh[q]) qh[q] = fh[f][q]; }
                m += z[f]; ra[f] = flaeche(ql, qh); rz[f] = m;
            }
            for (int q = 0; q < 3; q++) { ql[q] = 1e30f; qh[q] = -1e30f; }
            m = 0;
            for (int f = 0; f < FACH - 1; f++) {
                for (int q = 0; q < 3; q++) { if (fl[f][q] < ql[q]) ql[q] = fl[f][q]; if (fh[f][q] > qh[q]) qh[q] = fh[f][q]; }
                m += z[f];
                if (!m || !rz[f + 1]) continue;
                float ko = flaeche(ql, qh) * m + ra[f + 1] * rz[f + 1];
                if (ko < best) { best = ko; ba = c; bf = f; }
            }
        }
        if (ba < 0) continue;
        if (b - a <= 12 && best >= flaeche(K->lo, K->hi) * (b - a)) continue;
        float w = hi[ba] - lo[ba];
        int l = a, r = b - 1;
        while (l <= r) {
            int f = (int)((M[3 * I[l] + ba] - lo[ba]) / w * FACH);
            if (f >= FACH) f = FACH - 1;
            if (f <= bf) l++; else { int32_t t = I[l]; I[l] = I[r]; I[r--] = t; }
        }
        if (l == a || l == b) continue;
        int kl = B->nk; B->nk += 2;
        K->a = kl; K->n = 0;
        stapel[s][0] = kl; stapel[s][1] = a; stapel[s++][2] = l;
        stapel[s][0] = kl + 1; stapel[s][1] = l; stapel[s++][2] = b;
    }
    B->d = malloc(sizeof(Drei) * (nf + 1));
    B->farbe = malloc(sizeof(float) * (nf + 1));
    for (int i = 0; i < nf; i++) {
        const int32_t *f = F + 3 * I[i];
        for (int c = 0; c < 3; c++) {
            B->d[i].v[c] = P[3 * f[0] + c];
            B->d[i].e1[c] = P[3 * f[1] + c] - P[3 * f[0] + c];
            B->d[i].e2[c] = P[3 * f[2] + c] - P[3 * f[0] + c];
        }
        B->d[i].nr = I[i];
        B->farbe[i] = farbe[I[i]];
    }
    free(I); free(M);
    return B;
}

void baum_weg(Baum *B) { free(B->k); free(B->d); free(B->farbe); free(B); }

/* nächster Treffer (erster = 0) oder irgendeiner (erster = 1) bis *t; gibt die Stelle im Baum oder -1 */
static int strahl(const Baum *B, const float *o, const float *d, float *t, int erster) {
    float inv[3];
    for (int c = 0; c < 3; c++) inv[c] = 1.0f / (fabsf(d[c]) < 1e-9f ? (d[c] < 0 ? -1e-9f : 1e-9f) : d[c]);
    int st[96], s = 0, tr = -1;
    st[s++] = 0;
    while (s) {
        const Knoten *k = &B->k[st[--s]];
        float a = 0, b = *t;
        for (int c = 0; c < 3; c++) {
            float x = (k->lo[c] - o[c]) * inv[c], y = (k->hi[c] - o[c]) * inv[c];
            if (x > y) { float q = x; x = y; y = q; }
            if (x > a) a = x;
            if (y < b) b = y;
        }
        if (a > b * 1.00001f + 1e-6f) continue;
        if (!k->n) {
            const Knoten *l = &B->k[k->a];
            /* das nähere Kind zuletzt auf den Stapel */
            float x = 0, y = 0;
            for (int c = 0; c < 3; c++) { x += (l[0].lo[c] + l[0].hi[c]) * d[c]; y += (l[1].lo[c] + l[1].hi[c]) * d[c]; }
            if (s < 94) { if (x < y) { st[s++] = k->a + 1; st[s++] = k->a; } else { st[s++] = k->a; st[s++] = k->a + 1; } }
            continue;
        }
        for (int i = k->a; i < k->a + k->n; i++) {
            const Drei *q = &B->d[i];
            float p[3] = {d[1] * q->e2[2] - d[2] * q->e2[1], d[2] * q->e2[0] - d[0] * q->e2[2], d[0] * q->e2[1] - d[1] * q->e2[0]};
            float det = q->e1[0] * p[0] + q->e1[1] * p[1] + q->e1[2] * p[2];
            if (fabsf(det) < 1e-12f) continue;
            float iv = 1 / det, r[3] = {o[0] - q->v[0], o[1] - q->v[1], o[2] - q->v[2]};
            float u = (r[0] * p[0] + r[1] * p[1] + r[2] * p[2]) * iv;
            if (u < 0 || u > 1) continue;
            float w[3] = {r[1] * q->e1[2] - r[2] * q->e1[1], r[2] * q->e1[0] - r[0] * q->e1[2], r[0] * q->e1[1] - r[1] * q->e1[0]};
            float v = (d[0] * w[0] + d[1] * w[1] + d[2] * w[2]) * iv;
            if (v < 0 || u + v > 1) continue;
            float z = (q->e2[0] * w[0] + q->e2[1] * w[1] + q->e2[2] * w[2]) * iv;
            if (z > 1e-4f && z < *t) { *t = z; tr = i; if (erster) return i; }
        }
    }
    return tr;
}

static uint32_t wuerfeln(uint32_t *s) { uint32_t x = *s; x ^= x << 13; x ^= x >> 17; x ^= x << 5; return *s = x; }
static float zufall(uint32_t *s) { return (wuerfeln(s) >> 8) * (1.0f / 16777216.0f); }

/* Richtung über n, nach dem Kosinus verteilt */
static void halbkugel(const float *n, float a, float b, float *d) {
    float r = sqrtf(a), f = 6.2831853f * b, x = r * cosf(f), y = r * sinf(f), z = sqrtf(1 - a);
    float s = n[2] >= 0 ? 1.0f : -1.0f, k = -1 / (s + n[2]), m = n[0] * n[1] * k;
    float t[3] = {1 + s * n[0] * n[0] * k, s * m, -s * n[0]}, q[3] = {m, s + n[1] * n[1] * k, -n[1]};
    for (int c = 0; c < 3; c++) d[c] = x * t[c] + y * q[c] + z * n[c];
}

void verdeckung(const Baum *B, const float *P, const float *N, int n, int proben, float weite, float ab, float *aus) {
    for (int i = 0; i < n; i++) {
        uint32_t s = 2166136261u ^ ((uint32_t)i * 16777619u + 1);
        wuerfeln(&s); wuerfeln(&s);
        float x = zufall(&s), y = zufall(&s), o[3];
        for (int c = 0; c < 3; c++) o[c] = P[3 * i + c] + ab * N[3 * i + c];
        int frei = 0;
        for (int k = 0; k < proben; k++) {
            float a = (k + x) / proben, b = fmodf(y + k * .6180339887f, 1), d[3], t = weite;
            halbkugel(N + 3 * i, a, b, d);
            if (strahl(B, o, d, &t, 1) < 0) frei++;
        }
        aus[i] = (float)frei / proben;
    }
}

/* Bestrahlung einer Stelle durch Punktlichter L = (x, y, z, Stärke) mit Halbmesser r; nur = -1 alle, sonst eines nach Gewicht */
static float punktlichter(const Baum *B, const float *o, const float *n, const float *L, int nl, float r, int proben, uint32_t *s, int eines) {
    float g[64], sum = 0, e = 0;
    if (nl > 64) nl = 64;
    for (int j = 0; j < nl; j++) {
        float d[3], q = 0, c = 0;
        for (int k = 0; k < 3; k++) { d[k] = L[4 * j + k] - o[k]; q += d[k] * d[k]; c += d[k] * n[k]; }
        g[j] = c <= -r ? 0 : L[4 * j + 3] / (q + 1e-4f) * (c <= 0 ? .02f : c / sqrtf(q) + .02f);
        sum += g[j];
    }
    if (sum <= 0) return 0;
    for (int j = 0; j < nl; j++) {
        if (g[j] <= 0) continue;
        float w = 1; int m = proben;
        if (eines) {
            float z = zufall(s) * sum; j = -1;
            do { j++; z -= g[j]; } while (z > 0 && j < nl - 1);
            if (g[j] <= 0) return 0;
            w = sum / g[j]; m = 1;
        } else if (g[j] < .002f * sum) m = 1;
        float a = 0;
        for (int p = 0; p < m; p++) {
            float d[3], q = 0, c = 0, z = 1 - 2 * zufall(s), f = 6.2831853f * zufall(s), h = sqrtf(1 - z * z);
            float ku[3] = {h * cosf(f), h * sinf(f), z};
            for (int k = 0; k < 3; k++) { d[k] = L[4 * j + k] + r * ku[k] - o[k]; q += d[k] * d[k]; c += d[k] * n[k]; }
            if (c <= 0) continue;
            float t = .9999f;
            if (strahl(B, o, d, &t, 1) < 0) a += c / (q * sqrtf(q));
        }
        e += w * a / m * L[4 * j + 3];
        if (eines) break;
    }
    return e;
}

/* unmittelbares Licht und Rückstrahlung der beleuchteten Flächen (drei Stufen) */
void anstrahlung(const Baum *B, const float *P, const float *N, int n, const float *L, int nl, float r, int direkt, int streu, float ab, float *aus) {
    for (int i = 0; i < n; i++) {
        uint32_t s = 88172645u ^ ((uint32_t)i * 2654435761u + 7);
        wuerfeln(&s); wuerfeln(&s);
        float o[3], e = 0;
        for (int c = 0; c < 3; c++) o[c] = P[3 * i + c] + ab * N[3 * i + c];
        float x = zufall(&s), y = zufall(&s);
        for (int k = 0; k < streu; k++) {
            float q[3] = {o[0], o[1], o[2]}, d[3], m = 1;
            halbkugel(N + 3 * i, (k + x) / streu, fmodf(y + k * .6180339887f, 1), d);
            for (int st = 0; st < 3; st++) {
                float t = 200;
                int tr = strahl(B, q, d, &t, 0);
                if (tr < 0) break;
                const Drei *w = &B->d[tr];
                float g[3] = {w->e1[1] * w->e2[2] - w->e1[2] * w->e2[1], w->e1[2] * w->e2[0] - w->e1[0] * w->e2[2], w->e1[0] * w->e2[1] - w->e1[1] * w->e2[0]};
                float l = sqrtf(g[0] * g[0] + g[1] * g[1] + g[2] * g[2]), v = g[0] * d[0] + g[1] * d[1] + g[2] * d[2];
                l = (v > 0 ? -1 : 1) / (l + 1e-20f);
                for (int c = 0; c < 3; c++) { g[c] *= l; q[c] += d[c] * t + g[c] * .002f; }
                m *= B->farbe[tr];
                e += m * punktlichter(B, q, g, L, nl, r, 1, &s, 1) / streu;
                halbkugel(g, zufall(&s), zufall(&s), d);
            }
        }
        aus[i] = e + punktlichter(B, o, N + 3 * i, L, nl, r, direkt, &s, 0);
    }
}

/* paralleles Licht aus der Richtung D (zur Quelle), Hindernisse bis 'weite' */
void parallel(const Baum *B, const float *P, const float *N, int n, const float *D, float weite, float ab, float *aus) {
    for (int i = 0; i < n; i++) {
        float c = N[3 * i] * D[0] + N[3 * i + 1] * D[1] + N[3 * i + 2] * D[2], o[3], t = weite;
        aus[i] = 0;
        if (c <= 0) continue;
        for (int k = 0; k < 3; k++) o[k] = P[3 * i + k] + ab * N[3 * i + k];
        if (strahl(B, o, D, &t, 1) < 0) aus[i] = c;
    }
}

/* nächster Treffer je Strahl; Flächen mit eins[nr] = 1 sind von hinten unsichtbar. seite = 1 Vorderseite, -1 Rückseite, 0 nichts */
void treffer(const Baum *B, const float *O, const float *D, int n, const uint8_t *eins, float weite, float *t, int32_t *nr, int8_t *seite) {
    for (int i = 0; i < n; i++) {
        float o[3] = {O[3 * i], O[3 * i + 1], O[3 * i + 2]}, weg = 0;
        const float *d = D + 3 * i;
        nr[i] = -1; seite[i] = 0; t[i] = weite;
        for (int k = 0; k < 24; k++) {
            float z = weite - weg;
            int tr = strahl(B, o, d, &z, 0);
            if (tr < 0) break;
            const Drei *w = &B->d[tr];
            float v = (w->e1[1] * w->e2[2] - w->e1[2] * w->e2[1]) * d[0] + (w->e1[2] * w->e2[0] - w->e1[0] * w->e2[2]) * d[1] + (w->e1[0] * w->e2[1] - w->e1[1] * w->e2[0]) * d[2];
            if (v > 0 && eins[w->nr]) { for (int c = 0; c < 3; c++) o[c] += d[c] * (z + 2e-4f); weg += z + 2e-4f; continue; }
            nr[i] = w->nr; seite[i] = v > 0 ? -1 : 1; t[i] = weg + z;
            break;
        }
    }
}

/* ---------- Netz verringern: Kanten in der Reihenfolge ihres quadratischen Fehlers zusammenziehen (Garland und Heckbert) */
typedef struct { double a[10]; } Quad;
typedef struct { double f; int u, v, sta, stb; float p[3]; } Kante;

static double fehler(const Quad *q, const double *p) {
    const double *a = q->a; double x = p[0], y = p[1], z = p[2];
    return a[0] * x * x + 2 * a[1] * x * y + 2 * a[2] * x * z + 2 * a[3] * x + a[4] * y * y + 2 * a[5] * y * z + 2 * a[6] * y + a[7] * z * z + 2 * a[8] * z + a[9];
}

static void halde_rauf(Kante *H, int i) { while (i && H[(i - 1) / 2].f > H[i].f) { Kante t = H[i]; H[i] = H[(i - 1) / 2]; H[(i - 1) / 2] = t; i = (i - 1) / 2; } }
static void halde_runter(Kante *H, int n, int i) {
    for (;;) {
        int k = i, l = 2 * i + 1;
        if (l < n && H[l].f < H[k].f) k = l;
        if (l + 1 < n && H[l + 1].f < H[k].f) k = l + 1;
        if (k == i) return;
        Kante t = H[i]; H[i] = H[k]; H[k] = t; i = k;
    }
}

static void kante(const Quad *Q, const double *V, const int *stand, int u, int v, Kante *k) {
    Quad q; double p[3], best = 1e300, b[3] = {0};
    for (int i = 0; i < 10; i++) q.a[i] = Q[u].a[i] + Q[v].a[i];
    const double *a = q.a, *x = V + 3 * u, *y = V + 3 * v;
    double c0 = a[4] * a[7] - a[5] * a[5], c1 = a[2] * a[5] - a[1] * a[7], c2 = a[1] * a[5] - a[2] * a[4];
    double det = a[0] * c0 + a[1] * c1 + a[2] * c2, sp = a[0] + a[4] + a[7];
    double L = 0; for (int i = 0; i < 3; i++) L += (x[i] - y[i]) * (x[i] - y[i]);
    if (fabs(det) > 1e-6 * sp * sp * sp + 1e-300) {
        double c4 = a[0] * a[7] - a[2] * a[2], c5 = a[1] * a[2] - a[0] * a[5], c8 = a[0] * a[4] - a[1] * a[1];
        p[0] = -(c0 * a[3] + c1 * a[6] + c2 * a[8]) / det; p[1] = -(c1 * a[3] + c4 * a[6] + c5 * a[8]) / det; p[2] = -(c2 * a[3] + c5 * a[6] + c8 * a[8]) / det;
        double e = 0; for (int i = 0; i < 3; i++) { double m = p[i] - .5 * (x[i] + y[i]); e += m * m; }
        if (e < 4 * L) { best = fehler(&q, p); memcpy(b, p, sizeof b); }
    }
    if (best > 1e299) for (int j = 0; j < 3; j++) {
        for (int i = 0; i < 3; i++) p[i] = j == 0 ? x[i] : j == 1 ? y[i] : .5 * (x[i] + y[i]);
        double e = fehler(&q, p);
        if (e < best) { best = e; memcpy(b, p, sizeof b); }
    }
    k->f = (best < 0 ? 0 : best) + 1e-9 * L * sp;      /* bei gleichem Fehler zuerst die kurzen Kanten */
    k->u = u; k->v = v; k->sta = stand[u]; k->stb = stand[v];
    for (int i = 0; i < 3; i++) k->p[i] = (float)b[i];
}

/* verringert an Ort und Stelle; gibt die Zahl der Dreiecke zurück, *nv die der Punkte */
int verringern(float *P, int *nv, int32_t *F, int nf, int ziel) {
    int n = *nv, leb = nf;
    double *V = malloc(sizeof(double) * 3 * n);
    Quad *Q = calloc(n, sizeof(Quad));
    int *stand = calloc(n, sizeof(int)), *kopf = malloc(sizeof(int) * n), *naechst = malloc(sizeof(int) * 3 * nf);
    char *tot = calloc(nf, 1);
    for (int i = 0; i < 3 * n; i++) V[i] = P[i];
    for (int i = 0; i < n; i++) kopf[i] = -1;
    for (int f = 0; f < nf; f++) {
        double *a = V + 3 * F[3 * f], *b = V + 3 * F[3 * f + 1], *c = V + 3 * F[3 * f + 2], u[3], w[3], m[3];
        for (int i = 0; i < 3; i++) { u[i] = b[i] - a[i]; w[i] = c[i] - a[i]; }
        m[0] = u[1] * w[2] - u[2] * w[1]; m[1] = u[2] * w[0] - u[0] * w[2]; m[2] = u[0] * w[1] - u[1] * w[0];
        double l = sqrt(m[0] * m[0] + m[1] * m[1] + m[2] * m[2]) + 1e-30, g = l * .5;
        for (int i = 0; i < 3; i++) m[i] /= l;
        double d = -(m[0] * a[0] + m[1] * a[1] + m[2] * a[2]), z[10] = {m[0] * m[0], m[0] * m[1], m[0] * m[2], m[0] * d, m[1] * m[1], m[1] * m[2], m[1] * d, m[2] * m[2], m[2] * d, d * d};
        for (int e = 0; e < 3; e++) {
            int v = F[3 * f + e];
            for (int i = 0; i < 10; i++) Q[v].a[i] += g * z[i];
            naechst[3 * f + e] = kopf[v]; kopf[v] = 3 * f + e;
        }
    }
    int cap = 6 * nf + 64, nh = 0;
    Kante *H = malloc(sizeof(Kante) * cap);
    for (int f = 0; f < nf; f++) for (int e = 0; e < 3; e++) {
        int u = F[3 * f + e], v = F[3 * f + (e + 1) % 3];
        if (u < v) { kante(Q, V, stand, u, v, &H[nh]); halde_rauf(H, nh++); }
    }
    while (leb > ziel && nh) {
        Kante k = H[0];
        H[0] = H[--nh]; halde_runter(H, nh, 0);
        int u = k.u, v = k.v;
        if (stand[u] != k.sta || stand[v] != k.stb) continue;
        /* keine Fläche darf umklappen, und die Kante muss sich ohne Verkleben zusammenziehen lassen */
        int gut = 1, gem = 0;
        for (int r = 0; r < 2 && gut; r++) {
            int a = r ? v : u, b = r ? u : v;
            for (int h = kopf[a]; h >= 0 && gut; h = naechst[h]) {
                int f = h / 3, e = h % 3;
                if (tot[f]) continue;
                int x = F[3 * f + (e + 1) % 3], y = F[3 * f + (e + 2) % 3];
                if (x == b || y == b) { gem += !r; continue; }
                double *A = V + 3 * a, *X = V + 3 * x, *Y = V + 3 * y, m[3], o[3], q[3], s[3];
                for (int i = 0; i < 3; i++) { q[i] = X[i] - A[i]; s[i] = Y[i] - A[i]; }
                m[0] = q[1] * s[2] - q[2] * s[1]; m[1] = q[2] * s[0] - q[0] * s[2]; m[2] = q[0] * s[1] - q[1] * s[0];
                for (int i = 0; i < 3; i++) { q[i] = X[i] - k.p[i]; s[i] = Y[i] - k.p[i]; }
                o[0] = q[1] * s[2] - q[2] * s[1]; o[1] = q[2] * s[0] - q[0] * s[2]; o[2] = q[0] * s[1] - q[1] * s[0];
                double z = m[0] * o[0] + m[1] * o[1] + m[2] * o[2], lm = m[0] * m[0] + m[1] * m[1] + m[2] * m[2], lo = o[0] * o[0] + o[1] * o[1] + o[2] * o[2];
                if (z < .2 * sqrt(lm * lo)) gut = 0;
            }
        }
        if (!gut || !gem) continue;
        int ge = 0;
        for (int h = kopf[u]; h >= 0; h = naechst[h]) {
            if (tot[h / 3]) continue;
            for (int e = 1; e < 3; e++) {
                int x = F[3 * (h / 3) + (h % 3 + e) % 3], da = 0;
                if (x == v) continue;
                for (int g = kopf[v]; g >= 0 && !da; g = naechst[g]) if (!tot[g / 3]) for (int i = 0; i < 3; i++) da |= F[3 * (g / 3) + i] == x;
                ge += da;
            }
        }
        if (ge > 2 * gem) continue;                     /* jeder gemeinsame Nachbar wird zweimal gezählt */
        for (int i = 0; i < 3; i++) V[3 * u + i] = k.p[i];
        for (int i = 0; i < 10; i++) Q[u].a[i] += Q[v].a[i];
        stand[u]++; stand[v] = -1000000000;
        int letzt = -1;
        for (int h = kopf[v]; h >= 0; h = naechst[h]) {
            int f = h / 3;
            letzt = h;
            if (tot[f]) continue;
            if (F[3 * f] == u || F[3 * f + 1] == u || F[3 * f + 2] == u) { tot[f] = 1; leb--; continue; }
            F[h] = u;
        }
        if (letzt >= 0) { naechst[letzt] = kopf[u]; kopf[u] = kopf[v]; kopf[v] = -1; }
        /* tote Verweise auskämmen, neue Kanten eintragen */
        int *vor = &kopf[u];
        for (int h = kopf[u]; h >= 0; h = naechst[h]) { if (tot[h / 3]) *vor = naechst[h]; else vor = &naechst[h]; }
        for (int h = kopf[u]; h >= 0; h = naechst[h]) for (int e = 1; e < 3; e++) {
            int x = F[3 * (h / 3) + (h % 3 + e) % 3];
            if (e == 2 && 0) continue;
            if (nh + 1 >= cap) { cap *= 2; H = realloc(H, sizeof(Kante) * cap); }
            kante(Q, V, stand, u, x, &H[nh]); halde_rauf(H, nh++);
        }
    }
    int *neu = malloc(sizeof(int) * n), m = 0, z = 0;
    for (int i = 0; i < n; i++) neu[i] = -1;
    for (int f = 0; f < nf; f++) if (!tot[f]) {
        for (int e = 0; e < 3; e++) { int v = F[3 * f + e]; if (neu[v] < 0) neu[v] = m++; F[3 * z + e] = neu[v]; }
        z++;
    }
    float *O = malloc(sizeof(float) * 3 * (m + 1));
    for (int i = 0; i < n; i++) if (neu[i] >= 0) for (int c = 0; c < 3; c++) O[3 * neu[i] + c] = (float)V[3 * i + c];
    memcpy(P, O, sizeof(float) * 3 * m);
    *nv = m;
    free(V); free(Q); free(stand); free(kopf); free(naechst); free(tot); free(H); free(neu); free(O);
    return z;
}
