# RadioPases · Copyright (C) 2026 HJ8MEC (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de origen: ver NOTICE y LICENSE.
import sys, time, numpy as np, json
from multiprocessing import Pool
from scipy.optimize import least_squares
from solver import analizar

FV = [145.80e6, 145.92e6, 146.00e6]          # subidas FM (2 m)
FU = [435.40e6, 436.80e6, 437.80e6]          # bajadas FM (70 cm)
LMAX = 0.785

def armar(p, nd):
    """p -> lista (largo, posicion): reflector2m, excitado, director2m, acoplado70, reflector70, directores70[nd]"""
    L_r2,L_e,p_e,L_d2,p_d2,L_s,g_s,L_r7,g_r7 = p[:9]
    el = [(L_r2,0.0),(L_e,p_e),(L_d2,p_d2),(L_s,p_e+g_s),(L_r7,p_e-g_r7)]
    for i in range(nd):
        el.append((p[9+2*i], p[10+2*i]))
    return el

def limites(nd):
    lo=[0.98,0.90,0.12,0.84,0.52,0.28,0.012,0.31,0.08]; hi=[1.07,1.01,0.40,0.96,0.78,0.34,0.05,0.35,0.19]
    for i in range(nd): lo+=[0.26,0.20]; hi+=[0.32,0.785]
    return np.array(lo), np.array(hi)

def residuos(p, nd):
    el = armar(p, nd); r=[]
    ys = np.sort([y for _,y in el]); 
    for f in FV:
        a = analizar(el,f,seg=0.06)
        r += [max(0,a["roe"]-1.3)*3, (8.5-a["gr"])*0.6, max(0,10-a["fb"])*0.05]
    for f in FU:
        a = analizar(el,f,seg=0.06)
        r += [max(0,a["roe"]-1.35)*3, (13.0-a["gr"])*0.6, max(0,12-a["fb"])*0.05]
    sep = np.diff(ys)
    r += list(np.maximum(0, 0.012-np.pad(sep,(0,12-len(sep)),constant_values=1))*300)
    return np.array(r)

def semilla(nd, rng):
    base=[1.025,0.945,0.24,0.90,0.70,0.316,0.022,0.33,0.14]
    ys = {3:[0.34,0.50,0.75],4:[0.31,0.42,0.58,0.76],5:[0.30,0.38,0.50,0.64,0.77]}[nd]
    for y in ys: base+=[0.295,y]
    lo,hi=limites(nd)
    return np.clip(np.array(base)+rng.normal(0,1,len(base))*(hi-lo)*0.12, lo+1e-4, hi-1e-4)

def correr(args):
    nd, s = args
    rng=np.random.default_rng(s); lo,hi=limites(nd)
    sol=least_squares(residuos, semilla(nd,rng), bounds=(lo,hi), args=(nd,), max_nfev=45, x_scale=(hi-lo)*0.1, diff_step=1e-4)
    return float(sol.cost), nd, s, sol.x.tolist()

if __name__=="__main__":
    t=time.time()
    tareas=[(nd,s) for nd in (3,4,5) for s in range(20)]
    with Pool(10) as pool:
        res=[]
        for r in pool.imap_unordered(correr,tareas):
            res.append(r); json.dump(sorted(res),open("candidatos.json","w"))
            print(f"{len(res)}/60 nd={r[1]} s={r[2]} costo={r[0]:.2f}  ({time.time()-t:.0f}s)",flush=True)
