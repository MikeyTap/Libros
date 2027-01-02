# RadioPases · Copyright (C) 2026 HJ8MEC (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de origen: ver NOTICE y LICENSE.
import json, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.backends.backend_pdf import PdfPages
AZUL,ROJO,NEG="#1f5fbf","#c0392b","#222222"
nom=["R2","UA","UB","U1","EXC","AC","U2","D2","U3","U4"]
def pos(y): return round(y*100+0.7,1)
plt.rcParams["font.family"]="DejaVu Sans"
D=json.load(open("diseno.json"))
f1=plt.figure(figsize=(11.69,8.27)); ax=f1.add_axes([0.05,0.06,0.9,0.86])
ax.add_patch(Rectangle((0,-1.27),80,2.54,color="#d8b483"))
for n,(t,L,y) in zip(nom,D):
    x=pos(y); h=L*50; col=ROJO if n=="EXC" else NEG if n in("R2","D2") else AZUL
    for a,b in (((0.5,h),(-h,-0.5)) if n=="EXC" else ((-h,h),)):
        ax.add_patch(Rectangle((x-1.25,a),2.5,b-a,color=col,alpha=.85))
    dy={"UA":6,"UB":1,"AC":6,"EXC":1}.get(n,1)
    ax.text(x,h+dy,f"{n}\n{L*100:.1f}",ha="center",va="bottom",fontsize=9,color=col,weight="bold")
    ax.plot([x,x],[-1.3,-57],color="gray",lw=.5,ls=":")
    ax.text(x,-58-(5 if n in("AC","UB") else 0),f"{x:.1f}",ha="center",va="top",fontsize=9)
ax.annotate("",xy=(84,60),xytext=(62,60),arrowprops=dict(arrowstyle="-|>",lw=2)); ax.text(73,62,"hacia el satélite",ha="center")
ax.text(40,-70,"Posición del CENTRO de cada cinta, en cm desde el extremo trasero del palo",ha="center",fontsize=10)
ax.set_xlim(-5,86); ax.set_ylim(-73,68); ax.set_aspect("equal"); ax.axis("off")
f1.suptitle("Bibanda 2 m / 70 cm de cinta métrica · un solo cable · palo de 80 cm\nnombre y largo total de cada elemento en cm (negro: 2 m · azul: 70 cm · rojo: excitado, dos mitades)",fontsize=12)
f2=plt.figure(figsize=(8.27,11.69)); ax=f2.add_axes([0.06,0.05,0.88,0.9]); ax.axis("off")
filas=[[n,t.replace(" (dos mitades)","").replace("Director 70 cm 1","Pasivo 70 cm"),f"{pos(y):.1f}",("2 × %.1f"%(L*50-0.5)) if n=="EXC" else f"{L*100:.1f}"] for n,(t,L,y) in zip(nom,D)]
tab=ax.table(cellText=filas,colLabels=["Marca","Función","Posición (cm)","Cortar (cm)"],loc="upper center",cellLoc="center",colWidths=[.12,.46,.2,.2])
tab.auto_set_font_size(False); tab.set_fontsize(11); tab.scale(1,2)
ax.text(0,0.42,"""Conexión (vista desde arriba, en la posición %.1f):

      mitad izquierda ═══════o   o═══════ mitad derecha     (1 cm entre puntas)
                             |   |
                          malla  centro  del coaxial de 50 ohm
                             |   |
                     ferritas pegadas a la conexión → a la radio

- Raspa la pintura hasta el metal donde vaya la conexión.
- Terminales de ojo con tornillo (mejor que soldar sobre la cinta).
- Cada mitad mide 49,0 cm; con 1 cm de separación, 99 cm de punta a punta.
- La cara cóncava de todas las cintas mira hacia el mismo lado.
- Ningún elemento toca a otro ni lleva cable, salvo el excitado.
- Cinta necesaria: unos 5,2 m de 25 mm de ancho."""%pos(D[4][2]),va="top",fontsize=10.5,family="DejaVu Sans Mono",transform=ax.transAxes)
f2.suptitle("Lista de corte y conexión",fontsize=14)
with PdfPages("../descargas/Bibanda-cinta-80cm.pdf", metadata={"CreationDate":None,"Creator":None,"Producer":None}) as p: p.savefig(f1); p.savefig(f2)
f1.savefig("../img/Bibanda-cinta-80cm_plano.png",dpi=130,metadata={"Software":None}); f2.savefig("../img/Bibanda-cinta-80cm_lista.png",dpi=90,metadata={"Software":None})
