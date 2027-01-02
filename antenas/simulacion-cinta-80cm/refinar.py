# RadioPases · Copyright (C) 2026 HJ8MEC (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de origen: ver NOTICE y LICENSE.
"""Segunda ronda: parte de los mejores candidatos, los perturba y vuelve a optimizar (salto de cuenca)."""
import json, time, numpy as np
from multiprocessing import Pool
from scipy.optimize import least_squares
from variantes import armar, limites, residuos, informe

def correr(args):
    cfg,p0,s=args; rng=np.random.default_rng(1000+s); lo,hi=limites(cfg)
    p=np.clip(np.array(p0)+rng.normal(0,1,len(p0))*(hi-lo)*(0.03 if s%2 else 0.09),lo+1e-4,hi-1e-4)
    sol=least_squares(residuos,p,bounds=(lo,hi),args=(cfg,),max_nfev=60,x_scale=(hi-lo)*0.1,diff_step=1e-4)
    return float(sol.cost),cfg,s,sol.x.tolist()

if __name__=="__main__":
    base=json.load(open("variantes.json"))
    base=sorted(r for r in base if r[1][1]==1)          # con director de 2 m (mas ganancia en VHF)
    semillas=base[:11]
    res=[[c,tuple(cfg),-1,p] for c,cfg,_,p in semillas]
    t=time.time()
    with Pool(11) as pool:
        for ronda in range(6):
            mejores=sorted(res,key=lambda r:r[0])[:11]
            tareas=[(tuple(r[1]),r[3],ronda*11+i) for i,r in enumerate(mejores)]
            res+=pool.map(correr,tareas)
            b=min(res,key=lambda r:r[0]); json.dump(sorted(res,key=lambda r:r[0])[:30],open("refinado.json","w"))
            print(f"ronda {ronda} {time.time()-t:.0f}s costo {b[0]:.2f} {b[1]} :: {informe(armar(b[3],b[1]))}",flush=True)
