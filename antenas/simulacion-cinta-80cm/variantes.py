# RadioPases · Copyright (C) 2026 HJ8MEC (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de origen: ver NOTICE y LICENSE.
import sys, time, json, numpy as np
from multiprocessing import Pool
from scipy.optimize import least_squares
from solver import analizar
from optimizar import FV, FU

def armar(p, cfg):
    nd, dir2, nr = cfg
    L_r2,L_e,p_e,L_s,g_s = p[:5]; i=5
    el=[(L_r2,0.0),(L_e,p_e),(L_s,p_e+g_s)]
    if dir2: el.append((p[i],p[i+1])); i+=2
    for _ in range(nr): el.append((p[i],p_e-p[i+1])); i+=2
    for _ in range(nd): el.append((p[i],p[i+1])); i+=2
    return el

def limites(cfg):
    nd,dir2,nr=cfg
    lo=[0.98,0.89,0.06,0.28,0.010]; hi=[1.08,1.02,0.40,0.345,0.06]
    if dir2: lo+=[0.80,0.50]; hi+=[0.97,0.785]
    for _ in range(nr): lo+=[0.31,0.06]; hi+=[0.37,0.26]
    for _ in range(nd): lo+=[0.24,0.10]; hi+=[0.33,0.785]
    return np.array(lo),np.array(hi)

def residuos(p,cfg):
    el=armar(p,cfg); r=[]
    for f in FV:
        a=analizar(el,f,seg=0.06)
        r+=[max(0,a["roe"]-1.4)*3,(7.5-a["gr"])*0.5,max(0,10-a["fb"])*0.05]
    for f in FU:
        a=analizar(el,f,seg=0.06)
        r+=[max(0,a["roe"]-1.4)*3,(13.5-a["gr"])*0.8,max(0,12-a["fb"])*0.08]
    pos=[(y,L) for L,y in el]; ys=np.sort([y for y,_ in pos])
    d=np.diff(ys); r+=list(np.maximum(0,0.012-np.pad(d,(0,14-len(d)),constant_values=1))*300)
    r+=[max(0,-ys[0])*100, max(0,ys[-1]-ys[0]-0.785)*100]
    return np.array(r)

def correr(args):
    cfg,s=args; rng=np.random.default_rng(s); lo,hi=limites(cfg); nd,dir2,nr=cfg
    p=[1.03,0.945,rng.uniform(.14,.32),0.316,0.022]
    if dir2: p+=[0.90,rng.uniform(.55,.77)]
    for i in range(nr): p+=[0.34,[0.14,0.09][i]]
    y0=p[2]+0.07
    ys=np.linspace(y0,0.775,nd+1)[:-1] if nd>1 else [y0]
    ys=ys+(0.775-ys[-1])
    ys=np.linspace(y0,0.775,nd)
    for y in ys: p+=[0.29,y+rng.normal(0,.025)]
    p=np.clip(np.array(p)+rng.normal(0,1,len(p))*(hi-lo)*0.08,lo+1e-4,hi-1e-4)
    sol=least_squares(residuos,p,bounds=(lo,hi),args=(cfg,),max_nfev=70,x_scale=(hi-lo)*0.1,diff_step=1e-4)
    return float(sol.cost),cfg,s,sol.x.tolist()

def informe(el, seg=0.035):
    out=[]
    for f in (145.8e6,145.9e6,146.0e6,435.4e6,436.8e6,437.8e6):
        a=analizar(el,f,seg=seg); out.append(f"{a['roe']:.2f}/{a['gr']:.1f}/{a['fb']:.0f}")
    return " | ".join(out)

if __name__=="__main__":
    cfgs=[(4,1,1),(5,1,1),(6,1,1),(4,0,1),(5,0,1),(6,0,1),(4,1,2),(5,1,2),(5,0,2)]
    tareas=[(c,s) for c in cfgs for s in range(16)]
    t=time.time(); res=[]
    with Pool(11) as pool:
        for r in pool.imap_unordered(correr,tareas):
            res.append(r); json.dump(sorted(res),open("variantes.json","w"))
    print("tiempo",time.time()-t)
    for c in cfgs:
        best=min(r for r in res if tuple(r[1])==c)
        el=armar(best[3],c)
        print(f"nd={c[0]} dir2m={c[1]} refl70={c[2]} costo={best[0]:.2f} largo={max(y for _,y in el):.3f} :: {informe(el)}")
