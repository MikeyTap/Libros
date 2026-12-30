# RadioPases · Copyright (C) 2026 HJ8MEC (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de origen: ver NOTICE y LICENSE.
"""Cálculo de las tres antenas bibanda. Uso: python simular.py resultados.json"""
import sys, json, numpy as np
import pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import momentos as M
C = M.C
def rho(Z): return abs((Z - 50) / (Z + 50))
def roe(Z): r = min(rho(Z), .999); return (1 + r) / (1 - r)

def patron(A, I, f, P):
    """G delante (+y), frente/atrás y anchos de haz (plano de los elementos = el que corresponda a su polarización)."""
    def g(az, el):
        d = np.array([M.direccion(a, e) for a, e in zip(az, el)]); return M.ganancia(A.campo(I, f, d), P)
    Gf = g([0], [0])[0]
    az = np.arange(150, 211, 5.0); el = np.arange(-30, 31, 5.0); AZ, EL = np.meshgrid(az, el)
    atras = g(AZ.ravel(), EL.ravel()).max()
    a = np.arange(0, 181, 2.0)
    def ancho(v):
        k = 0
        while k < len(v) - 1 and v[k + 1] >= v[0] / 2: k += 1
        return 2 * a[k]
    hor, ver = g(a, 0 * a), g(0 * a[:46], a[:46])
    return dict(G=10 * np.log10(Gf), FB=10 * np.log10(Gf / atras), wH=ancho(hor), wV=ancho(ver))

def dip(y, L, eje="x"):
    return [(-L/2, y, 0), (0, y, 0), (L/2, y, 0)] if eje == "x" else [(0, y, -L/2), (0, y, 0), (0, y, L/2)]

def barre(nombre, hilos, radio, alim, bandas, seg):
    A = M.Antena(hilos, radio, seg)
    res = {}
    for b, (f0, fs, idx) in bandas.items():
        p = A.nodo(*alim[idx])
        def uno(f):
            Y, I = A.resolver(f, [p]); Z = 1 / Y[0, 0]; return Z, I[:, 0], .5 * np.real(Y[0, 0])
        Z, I, P = uno(f0)
        res[b] = dict(f=f0 / 1e6, Z=[round(Z.real, 1), round(Z.imag, 1)], roe=round(roe(Z), 2),
                      barrido=[[f / 1e6, round(roe(uno(f)[0]), 2)] for f in fs], **{k: round(float(v), 1) for k, v in patron(A, I, f0, P).items()})
        print(nombre, b, {k: v for k, v in res[b].items() if k != "barrido"}, "| ROE:", [r[1] for r in res[b]["barrido"]], flush=True)
    return res

V = np.arange(144e6, 148.1e6, 1e6); U = np.arange(430e6, 440.1e6, 2e6)
out = {}
# ---- 1 · Moxon-Yagi bibanda (diseño CE4IEY), alambre de 5 mm
def moxon(seg):
    w = .73
    refl = [(-w/2, .142, 0), (-w/2, 0, 0), (0, 0, 0), (w/2, 0, 0), (w/2, .142, 0)]
    exc = [(-w/2, .170, 0), (-w/2, .273, 0), (0, .273, 0), (w/2, .273, 0), (w/2, .170, 0)]
    h = [refl, exc, dip(.158, .326), dip(.293, .325), dip(.402, .299), dip(.563, .297), dip(.754, .285)]
    return barre(f"moxon seg{seg*1000:.0f}", h, .0025, [(1, 2)], {"VHF": (146e6, V, 0), "UHF": (436e6, U, 0)}, seg)
moxon(.022); out["moxon"] = moxon(.015)
# ---- 3 · dos yagis cruzadas en un boom (Norman Radio Workshop), varilla de 5 mm
def cruzada(seg, d1v, d3u, ru, pru, nom):
    h = [dip(0, 1.043), dip(.250, 1.026), dip(d1v, .964), dip(.755, .899),
         dip(pru, ru, "z"), dip(.435, .324, "z"), dip(.518, .301, "z"), dip(.700, .299, "z"), dip(d3u, .289, "z")]
    A = barre(f"cruzada {nom} VHF seg{seg*1000:.0f}", h, .0025, [(1, 1)], {"VHF": (145.9e6, V, 0)}, seg)
    # la UHF está polarizada en vertical: se gira todo 90° para medir sus anchos en los mismos planos
    g = [[(z, y, x) for x, y, z in w] for w in h]
    B = barre(f"cruzada {nom} UHF seg{seg*1000:.0f}", g, .0025, [(5, 1)], {"UHF": (436e6, U, 0)}, seg)
    return {**A, **B}
# director 1 VHF a 34,5 cm y director 3 UHF a 87 cm: las medidas elegidas
out["cruzada"] = cruzada(.017, .345, .870, .333, .280, "elegida")
cruzada(.017, .545, .670, .333, .280, "alternativas-de-la-ficha")
cruzada(.017, .345, .870, .299, .250, "reflector-UHF-del-dibujo")

# ---- 2 · log periódica tipo Elk (medidas de PS8BR / PT2VM): elementos + línea de dos tubos cruzada
brazos = [.4127, .4191, .4445, .4572, .4763]; sep = [.1397, .1397, .1556, .1667]
ys = -np.concatenate([[0], np.cumsum(sep)])          # el 1 (corto) delante, en y = 0; el haz sale hacia +y
def lpda(z0, seg, f, patr=False):
    A = lpda.cache.get(seg)
    if A is None: A = lpda.cache[seg] = M.Antena([dip(y, 2 * L + .018) for y, L in zip(ys, brazos)], .003175, seg)
    puertos = [A.nodo(i, 1) for i in range(5)]
    Y, I = A.resolver(f, puertos); Y = Y.copy(); k = 2 * np.pi * f / C
    for i, d in enumerate(sep):
        a, b = -1j / (z0 * np.tan(k * d)), 1j / (z0 * np.sin(k * d))
        Y[i, i] += a; Y[i+1, i+1] += a; Y[i, i+1] -= b; Y[i+1, i] -= b          # menos: la línea va cruzada
    Vp = np.linalg.solve(Y, np.eye(5)[:, 0]); Z = Vp[0]
    if not patr: return Z
    return Z, patron(A, I @ Vp, f, .5 * np.real(Vp[0]))
lpda.cache = {}
for z0 in (40, 55, 75):
    res = {}
    for b, f0, fs in (("VHF", 146e6, V), ("UHF", 436e6, U)):
        Z, p = lpda(z0, .017, f0, True)
        res[b] = dict(f=f0/1e6, Z=[round(float(Z.real), 1), round(float(Z.imag), 1)], roe=round(float(roe(Z)), 2), barrido=[[f/1e6, round(float(roe(lpda(z0, .017, f))), 2)] for f in fs], **{k: round(float(v), 1) for k, v in p.items()})
        print("lpda z0", z0, b, {k: v for k, v in res[b].items() if k != "barrido"}, "| ROE:", [r[1] for r in res[b]["barrido"]], flush=True)
    if z0 == 55: out["elk"] = res
json.dump(out, open(sys.argv[1], "w"), indent=1, default=float)
