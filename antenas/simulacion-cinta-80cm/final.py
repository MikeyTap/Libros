# RadioPases · Copyright (C) 2026 HJ8MEC (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de origen: ver NOTICE y LICENSE.
import json, numpy as np
from scipy.optimize import least_squares
from variantes import armar, limites, informe
from solver import analizar
r=json.load(open("refinado.json"))[5]; cfg=tuple(r[1]); lo,hi=limites(cfg)
D=json.load(open("diseno_v1.json"))
FV=[145.8e6,145.9e6,146.0e6]; FU=[435.4e6,436.8e6,437.8e6]
def res(p):
    el=armar(p,cfg); out=[]
    for f in FV:
        a=analizar(el,f,seg=0.03); out+=[max(0,a["roe"]-1.25)*4,(7.4-a["gr"])*0.6]
    for f in FU:
        a=analizar(el,f,seg=0.03); out+=[max(0,a["roe"]-1.3)*3,(11.6-a["gr"])*0.9,max(0,14-a["fb"])*0.06]
    # robustez: incertidumbre del modelo (malla gruesa y fina) y de la construccion (+-0.5 %)
    for k,s in ((1,0.045),(1,0.02),(0.995,0.028),(1.005,0.028)):
        e2=[(L*k,y) for L,y in el]
        for f in (145.9e6,435.4e6,436.8e6,437.8e6):
            a=analizar(e2,f,seg=s); out+=[max(0,a["roe"]-1.45)*2]
        a=analizar(e2,437.8e6,seg=s); out+=[max(0,11.2-a["gr"])*0.4]
    ys=np.sort([y for _,y in el]); d=np.diff(ys)
    out+=list(np.maximum(0,0.015-np.pad(d,(0,14-len(d)),constant_values=1))*300)
    out+=[max(0,-ys[0])*100, max(0,ys[-1]-ys[0]-0.785)*100]
    return np.array(out)
p0=np.clip(r[3],lo+1e-4,hi-1e-4)
sol=least_squares(res,p0,bounds=(lo,hi),max_nfev=30,x_scale=(hi-lo)*0.1,diff_step=1e-4)
el=armar(sol.x,cfg)
# nombres en el orden de armar(); se redondea a 5 mm
nom=["Reflector 2 m","Excitado (dos mitades)","Acoplado 70 cm","Director 2 m","Reflector 70 cm A","Reflector 70 cm B","Director 70 cm 1","Director 70 cm 2","Director 70 cm 3","Director 70 cm 4"]
y0=min(y for _,y in el)
fin=sorted([(n,round(L*200)/200,round((y-y0)*200)/200) for n,(L,y) in zip(nom,el)],key=lambda t:t[2])
json.dump(fin,open("diseno.json","w"),ensure_ascii=False,indent=1)
for t in fin: print(t)
print(informe(el,seg=0.03))
