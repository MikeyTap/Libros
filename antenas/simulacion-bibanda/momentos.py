# RadioPases · Copyright (C) 2026 HJ8MEC (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de origen: ver NOTICE y LICENSE.
"""Solver de momentos para hilos delgados de forma libre (polilíneas), Galerkin, base triangular, núcleo reducido.
Sirve para yagis, Moxon (puntas dobladas) y dipolos en V. No es NEC-2. Unidades SI."""
import numpy as np

C = 299792458.0
MU = 4e-7 * np.pi
EPS = 8.8541878128e-12
ETA = 376.730313668
_g, _w = np.polynomial.legendre.leggauss(4)


class Antena:
    def __init__(self, hilos, radio, seg=0.05):
        """hilos: lista de polilíneas [(x,y,z), ...]. Los hilos alimentados llevan su punto de alimentación
        como vértice intermedio (ver 'alim'). seg: largo máximo de segmento (m)."""
        self.a = radio
        ini, fin, bases, self.nodos_hilo, self.vert = [], [], [], [], []
        for h in hilos:
            pts = [np.array(h[0], float)]
            vert = [0]
            for p, q in zip(h[:-1], h[1:]):
                p, q = np.array(p, float), np.array(q, float)
                n = max(1, int(np.ceil(np.linalg.norm(q - p) / seg)))
                for i in range(1, n + 1):
                    pts.append(p + (q - p) * i / n)
                vert.append(len(pts) - 1)
            s0 = len(ini)
            ini += pts[:-1]
            fin += pts[1:]
            mapa = {}
            for i in range(1, len(pts) - 1):
                mapa[i] = len(bases)
                bases.append((s0 + i - 1, s0 + i))
            self.nodos_hilo.append(mapa)
            self.vert.append(vert)
        self.p0, self.p1 = np.array(ini), np.array(fin)
        self.L = np.linalg.norm(self.p1 - self.p0, axis=1)
        self.u = (self.p1 - self.p0) / self.L[:, None]
        S, N = len(self.L), len(bases)
        self.N = N
        # A[t, m]: la base m sube (0 -> 1) o baja (1 -> 0) en el segmento t
        self.Aa = np.zeros((S, N))     # coeficiente de (1 - t/L)
        self.Ab = np.zeros((S, N))     # coeficiente de t/L
        self.D = np.zeros((S, N))      # derivada
        for m, (s1, s2) in enumerate(bases):
            self.Ab[s1, m] = 1
            self.Aa[s2, m] = 1
            self.D[s1, m] = 1 / self.L[s1]
            self.D[s2, m] = -1 / self.L[s2]
        # puntos de cuadratura (exterior 4; interior subdividido según el radio)
        t = (_g + 1) / 2
        self.xo = (self.p0[:, None, :] + (self.p1 - self.p0)[:, None, :] * t[None, :, None]).reshape(-1, 3)
        self.wo = (self.L[:, None] * _w[None, :] / 2).ravel()
        self.to = np.tile(t, S)
        nsub = int(min(12, max(2, np.ceil(seg / (2 * radio)))))
        ti = ((np.arange(nsub)[:, None] + (_g[None, :] + 1) / 2) / nsub).ravel()
        wi = np.tile(_w / 2 / nsub, nsub)
        self.ni = len(ti)
        self.ti = np.tile(ti, S)
        self.xi = (self.p0[:, None, :] + (self.p1 - self.p0)[:, None, :] * ti[None, :, None]).reshape(-1, 3)
        self.wi = (self.L[:, None] * wi[None, :]).ravel()
        self.S = S
        d2 = ((self.xo[:, None, :] - self.xi[None, :, :]) ** 2).sum(2) + radio ** 2
        self.R = np.sqrt(d2)

    def impedancias(self, f):
        k, w, S = 2 * np.pi * f / C, 2 * np.pi * f, self.S
        G = np.exp(-1j * k * self.R) / (4 * np.pi * self.R) * self.wo[:, None] * self.wi[None, :]
        G = G.reshape(S, 4, S, self.ni)
        to, ti = self.to.reshape(S, 4), self.ti.reshape(S, self.ni)
        fo = np.stack([1 - to, to])      # [2, S, 4]
        fi = np.stack([1 - ti, ti])      # [2, S, ni]
        M = np.einsum('asp,spqr,bqr->abpq'.replace('abpq', 'absq'), fo, G, fi, optimize=True)
        P = G.sum(axis=(1, 3))
        dot = self.u @ self.u.T
        lados = [self.Aa, self.Ab]
        Z = np.zeros((self.N, self.N), complex)
        for a in range(2):
            for b in range(2):
                Z += 1j * w * MU * (lados[a].T @ (M[a, b] * dot) @ lados[b])
        Z += (self.D.T @ P @ self.D) / (1j * w * EPS)
        return Z

    def nodo(self, hilo, vertice):
        """índice de la base en el vértice dado del hilo (alimentación)."""
        return self.nodos_hilo[hilo][self.vert[hilo][vertice]]

    def resolver(self, f, puertos):
        """puertos: lista de bases. Devuelve (Y de puertos, corrientes para 1 V en cada puerto)."""
        Z = self.impedancias(f)
        V = np.zeros((self.N, len(puertos)), complex)
        for j, m in enumerate(puertos):
            V[m, j] = 1
        I = np.linalg.solve(Z, V)
        return I[puertos, :], I

    def campo(self, I, f, dirs):
        """I: corrientes de base (N,). dirs: (n,3) unitarios. Devuelve E*r (n,3) complejo (sin fase común)."""
        k, w = 2 * np.pi * f / C, 2 * np.pi * f
        ia = self.Aa @ I
        ib = self.Ab @ I
        Iq = (ia[:, None] * (1 - self.ti.reshape(self.S, -1)) + ib[:, None] * self.ti.reshape(self.S, -1)).ravel()
        J = (Iq * self.wi)[:, None] * np.repeat(self.u, self.ni, axis=0)
        N = np.exp(1j * k * (dirs @ self.xi.T)) @ J
        N -= (N * dirs).sum(1)[:, None] * dirs
        return -1j * w * MU / (4 * np.pi) * N


def direccion(az_desde_frente, el):
    """el frente es +y, derecha +x, arriba +z (grados)."""
    a, e = np.radians(az_desde_frente), np.radians(el)
    return np.array([np.cos(e) * np.sin(a), np.cos(e) * np.cos(a), np.sin(e)])


def base_pol(d):
    """vectores horizontal (derecha visto desde atrás de la antena) y vertical perpendiculares a d."""
    h = np.cross(d, [0, 0, 1.0])
    if np.linalg.norm(h) < 1e-9:
        h = np.array([1.0, 0, 0])
    h /= np.linalg.norm(h)
    return h, np.cross(h, d)


def ganancia(E, P):
    """ganancia lineal (sobre isótropa) de un campo E*r con potencia de entrada P."""
    return (np.abs(E) ** 2).sum(-1) / (2 * ETA) * 4 * np.pi / P


def esfera(nth=37, nph=72):
    th = np.linspace(0, np.pi, nth)
    ph = np.linspace(0, 2 * np.pi, nph, endpoint=False)
    TH, PH = np.meshgrid(th, ph, indexing='ij')
    d = np.stack([np.sin(TH) * np.cos(PH), np.sin(TH) * np.sin(PH), np.cos(TH)], -1).reshape(-1, 3)
    w = (np.sin(TH) * (th[1] - th[0]) * (ph[1] - ph[0])).ravel()
    return d, w


def roe(Z, z0=50.0):
    m = abs((Z - z0) / (Z + z0))
    return (1 + m) / (1 - m)
