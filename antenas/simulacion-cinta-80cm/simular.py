# RadioPases · Copyright (C) 2026 HJ8MEC (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de origen: ver NOTICE y LICENSE.
"""Repite todas las comprobaciones de la ficha y escribe barrido.csv, patrones.csv, la figura y el archivo NEC.
Uso: python simular.py   (unos minutos; necesita numpy, scipy y matplotlib)"""
import csv, json, sys, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from pathlib import Path
from solver import analizar, resolver, ganancia_db, roe
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "simulacion-bibanda"))
from momentos import Antena

D = json.load(open(AQUI / "diseno.json", encoding="utf-8"))
base = [(L, y) for _, L, y in D]
ie = next(i for i, t in enumerate(D) if t[0].startswith("Excitado"))
EL = [base[0], base[ie]] + [e for i, e in enumerate(base) if i not in (0, ie)]     # el excitado va en el indice 1
F = [145.8e6, 145.9e6, 146.0e6, 435.4e6, 436.8e6, 437.8e6]

def fila(texto, el=EL, **kw):
    kw.setdefault("seg", 0.028)
    a = [analizar(el, f, **kw) for f in F]
    print(f"{texto:24s}", " | ".join(f"{x['roe']:.2f}/{x['gr']:.1f}" for x in a), flush=True)

print("145.8 145.9 146.0 435.4 436.8 437.8 MHz   (ROE / ganancia realizada dBi)")
fila("diseno (cinta 25 mm)")
fila("malla fina 1,8 cm", seg=0.018)
for w in (0.016, 0.019):
    fila(f"cinta {w*1000:.0f} mm", ancho=w)
fila("sin perdidas", perdidas=False)
fila("acero muy perdidoso", mur=300, sigma=1.5e6)
for k, t in ((0.99, "elementos -1 %"), (1.01, "elementos +1 %")):
    fila(t, [(L * k, y) for L, y in EL])

rng = np.random.default_rng(1); ensayos = []
for _ in range(300):
    e2 = [(L + rng.uniform(-.005, .005), y + rng.uniform(-.005, .005)) for L, y in EL]
    a = [analizar(e2, f, seg=0.06) for f in (145.9e6, 436.8e6, 437.8e6)]
    ensayos.append([x["roe"] for x in a] + [a[1]["g"]])
p = np.percentile(ensayos, [50, 95], axis=0)
print("errores de +-5 mm, 300 ensayos: ROE mediana %.2f %.2f %.2f | 95 %% por debajo de %.2f %.2f %.2f | 70 cm: 95 %% con %.1f dBi o mas"
      % (*p[0][:3], *p[1][:3], np.percentile([q[3] for q in ensayos], 5)))

for f in (145.9e6, 436.8e6):                                   # segundo programa de momentos, sin perdidas
    A = Antena([[(-L/2, y, 0), (0, y, 0), (L/2, y, 0)] for L, y in EL], 0.025/4, seg=0.035)
    b = np.zeros(A.N, complex); n = A.nodo(1, 1); b[n] = 1
    z2 = 1 / np.linalg.solve(A.impedancias(f), b)[n]
    Z = resolver(EL, f, perdidas=False)[0]
    print(f"{f/1e6} MHz: solver.py Z={Z:.1f} ROE {roe(Z):.2f} | momentos.py Z={z2:.1f} ROE {roe(z2):.2f}")

BARRIDOS = ((np.linspace(144e6, 148e6, 81), (145.8, 146.0)), (np.linspace(430e6, 440e6, 101), (435, 438)))
fig = plt.figure(figsize=(12, 9)); th = np.linspace(-np.pi, np.pi, 721)
filas_pat = {}
for k, (f, t) in enumerate(((145.9e6, "145,9 MHz"), (436.8e6, "436,8 MHz"))):
    Z, I, m = resolver(EL, f)
    ax = fig.add_subplot(2, 2, k + 1, projection="polar")
    for nom, dirs in (("plano de los elementos", np.stack([np.sin(th), np.cos(th), 0*th], 1)),
                      ("plano perpendicular", np.stack([0*th, np.cos(th), np.sin(th)], 1))):
        G = ganancia_db(Z, I, m, dirs); filas_pat[(t, nom)] = G; ax.plot(th, np.maximum(G, -18), label=nom)
        ok = G >= G[360] - 3; i = j = 360
        while ok[i - 1]: i -= 1
        while ok[j + 1]: j += 1
        print(f"{t}, {nom}: ancho de haz {np.degrees(th[j]-th[i]):.0f} grados, maximo {G.max():.1f} dBi")
    ax.set_ylim(-18, 13); ax.set_theta_zero_location("N"); ax.set_title(t + " (dBi; frente arriba)")
    if k == 0: ax.legend(loc="lower left", bbox_to_anchor=(-0.2, -0.15), fontsize=8)
with open(AQUI / "patrones.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(["angulo_grados"] + [f"{t} {n} (dBi)" for t, n in filas_pat])
    for i in range(0, 721, 10):
        w.writerow([round(float(np.degrees(th[i])))] + [f"{filas_pat[c][i]:.1f}" for c in filas_pat])
with open(AQUI / "barrido.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(["MHz", "R_ohm", "X_ohm", "ROE", "ganancia_dBi", "ganancia_realizada_dBi", "frente_atras_dB"])
    for k, (fs, banda) in enumerate(BARRIDOS):
        a = [analizar(EL, f) for f in fs]
        for f, x in zip(fs, a):
            w.writerow([f"{f/1e6:.2f}", f"{x['Z'].real:.1f}", f"{x['Z'].imag:.1f}", f"{x['roe']:.2f}", f"{x['g']:.2f}", f"{x['gr']:.2f}", f"{x['fb']:.1f}"])
        ax = fig.add_subplot(2, 2, k + 3)
        ax.plot(fs/1e6, [x["roe"] for x in a]); ax.set_ylim(1, 3); ax.set_ylabel("ROE"); ax.set_xlabel("MHz"); ax.axvspan(*banda, color="gold", alpha=.25); ax.grid()
        ax2 = ax.twinx(); ax2.plot(fs/1e6, [x["gr"] for x in a], "r--"); ax2.set_ylabel("ganancia realizada dBi (rojo)"); ax2.set_ylim(0, 13)
plt.tight_layout(); plt.savefig(AQUI.parent / "img" / "Bibanda-cinta-80cm_patrones_roe.png", dpi=110, metadata={"Software": None})

nec = ["CM Bibanda 2 m / 70 cm de cinta metrica (25 mm, radio equiv. 6.25 mm). Elementos en X, boom en +Y (haz). Metros.",
       "CM Espacio libre, sin perdidas ni madera. No se ha ejecutado en NEC por el autor.", "CE"]
for tag, (L, y) in enumerate(EL, 1):
    n = 21 if L > 0.6 else 9
    nec.append(f"GW {tag} {n} {-L/2:.5f} {y:.5f} 0 {L/2:.5f} {y:.5f} 0 0.00625")
nec += ["GE 0", "GN -1", "EK", "EX 0 2 11 0 1 0", "FR 0 5 0 0 145.8 0.05", "XQ", "FR 0 7 0 0 435 0.5", "XQ", "EN"]
(AQUI.parent / "datos" / "Bibanda-cinta-80cm.nec").write_text("\n".join(nec) + "\n", encoding="ascii")
