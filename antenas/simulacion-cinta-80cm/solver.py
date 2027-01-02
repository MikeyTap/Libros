# RadioPases · Copyright (C) 2026 HJ8MEC (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de origen: ver NOTICE y LICENSE.
"""Metodo de momentos (Galerkin, base senoidal por tramos) para elementos rectos paralelos en un boom.
Elementos a lo largo de X, boom a lo largo de +Y (el haz sale hacia +Y). Corriente simetrica en X.
Cinta metrica: radio equivalente = ancho/4; perdidas por efecto pelicular del acero."""
import numpy as np
C, ETA, MU0 = 299792458.0, 376.730313668, 4e-7*np.pi
_GX, _GW = np.polynomial.legendre.leggauss(8)

_px,_pw = np.polynomial.legendre.leggauss(8)
_s = (_px+1)/2
_PHI, _WPHI = np.pi*_s**2, _s*_pw            # puntos apretados cerca de phi=0 (singularidad logaritmica)

def _mutua(k, xm, dm, pts, coef, R):
    """Integral de reaccion de una lista de pares (base de prueba, base fuente) separados R."""
    tot = 0
    for lado in (0,1):                                  # dos mitades de la base de prueba
        lo = xm - dm if lado==0 else xm
        hi = xm if lado==0 else xm + dm
        t0 = np.arcsinh((lo[:,None]-pts)/R[:,None]); t1 = np.arcsinh((hi[:,None]-pts)/R[:,None])
        t = (t0+t1)[...,None]/2 + (t1-t0)[...,None]/2*_GX
        x = pts[:,:,None] + R[:,None,None]*np.sinh(t)
        fm = np.sin(k*(dm[:,None,None]-np.abs(x-xm[:,None,None])))/np.sin(k*dm)[:,None,None]
        g = np.exp(-1j*k*R[:,None,None]*np.cosh(t))*fm
        tot = tot + (((g*_GW).sum(-1)*(t1-t0)/2)*coef).sum(-1)
    return tot

def resolver(elem, f, ancho=0.025, seg=0.045, sigma=5e6, mur=50.0, perdidas=True):
    """elem: lista de (largo_total, posicion_boom); elem[1] es el excitado (alimentado al centro).
    Devuelve (Z, corriente, malla)."""
    a = ancho/4; k = 2*np.pi*f/C
    xc, d, el, y, esp = [], [], [], [], []          # bases de la mitad x>=0
    for e,(L,pos) in enumerate(elem):
        n = 2*max(3, int(np.ceil(L/2/seg)))           # segmentos (par: hay nodo central)
        h = L/n
        for i in range(n//2):
            xc.append(i*h); d.append(h); el.append(e); y.append(pos); esp.append(i>0)
    xc, d, el, y, esp = map(np.array, (xc,d,el,y,esp))
    N = len(xc)
    rho = np.where(el[:,None]==el[None,:], a, np.sqrt((y[:,None]-y[None,:])**2 + a*a*0))
    rho = np.maximum(rho, a)
    Z = np.zeros((N,N), complex)
    for espejo in (1,-1):
        cols = np.ones(N,bool) if espejo==1 else esp    # la base central no se duplica
        j = np.nonzero(cols)[0]
        xs, ds = espejo*xc[j], d[j]
        pts = np.stack([xs-ds, xs, xs+ds], 1)                       # [n,3]
        coef = np.stack([np.ones_like(ds), -2*np.cos(k*ds), np.ones_like(ds)], 1)/np.sin(k*ds)[:,None]
        R = rho[:, j]
        # entre elementos distintos: distancia entre ejes
        mm, nn = np.nonzero(el[:,None]!=el[j][None,:])
        tot = np.zeros((N, len(j)), complex)
        tot[mm,nn] = _mutua(k, xc[mm], d[mm], pts[nn], coef[nn], R[mm,nn])
        # mismo elemento: nucleo exacto (promedio alrededor del cilindro), converge al afinar la malla
        mm, nn = np.nonzero(el[:,None]==el[j][None,:])
        suma = 0
        for phi,wp in zip(_PHI,_WPHI):
            suma = suma + wp*_mutua(k, xc[mm], d[mm], pts[nn], coef[nn], np.full(len(mm), 2*a*np.sin(phi/2)))
        tot[mm,nn] = suma
        Z[:, j] += 30j*tot
    # la base central de prueba solo integra sobre su mitad propia del problema simetrico
    Z[~esp] *= 0.5
    if perdidas:
        Rs = np.sqrt(np.pi*f*mur*MU0/sigma); z1 = (1+1j)*Rs/(2*ancho)
        for e in range(len(elem)):
            ix = np.nonzero(el==e)[0]; h = d[ix[0]]; n=len(ix)
            G = np.zeros((n,n))
            for i in range(n):
                G[i,i] = (2*h/3) if i else h/3
                if i+1<n: G[i,i+1] = G[i+1,i] = h/6
            Z[np.ix_(ix,ix)] += z1*G
    b = np.zeros(N, complex)
    i0 = np.nonzero((el==1)&~esp)[0][0]
    b[i0] = 0.5            # V=1 en el hueco; mitad del problema simetrico
    I = np.linalg.solve(Z, b)
    return 1/I[i0], I, (xc,d,el,y,esp,k)

def campo(I, malla, dirs):
    """|N_perp|^2 en las direcciones dirs [n,3]."""
    xc,d,el,y,esp,k = malla
    u = dirs[:,0:1]; v = dirs[:,1:2]
    den = 1-u*u; den = np.where(den<1e-9, 1e-9, den)
    F = 2*(np.cos(k*d*u)-np.cos(k*d))/(k*den*np.sin(k*d))
    fx = np.where(esp, 2*np.cos(k*xc*u), 1.0)
    N = (F*fx*np.exp(1j*k*y*v)) @ I
    return np.abs(N)**2 * den[:,0]

def ganancia_db(Z, I, malla, dirs):
    k = malla[-1]
    P = 0.5*np.real(np.conj(1/Z))
    U = ETA*k*k/(32*np.pi**2)*campo(I, malla, np.atleast_2d(dirs))
    return 10*np.log10(4*np.pi*U/P + 1e-12)

def roe(Z, z0=50):
    g = abs((Z-z0)/(Z+z0)); return (1+g)/(1-g+1e-12)

def analizar(elem, f, **kw):
    Z,I,m = resolver(elem, f, **kw)
    g = ganancia_db(Z,I,m,np.array([[0,1,0],[0,-1,0]]))
    r = roe(Z)
    perd = 10*np.log10(1-((r-1)/(r+1))**2)
    return dict(Z=Z, roe=r, g=g[0], fb=g[0]-g[1], gr=g[0]+perd)
