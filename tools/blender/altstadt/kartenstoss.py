"""kartenstoss.py [modul…]: Kartenobjekte, die in der Kollision der Altstadtmodelle stecken oder nicht auf deren Böden stehen.

Vergleicht Bäume, Laternen, Möbel, Schilder, Stellplätze, Mauern und Treppen der Karte mit den fertigen Modellen und nennt die Fundorte.
Mit ALLES=1 stehen alle Orte einer Zeile da statt der ersten vier. Funde gehören in die Listen WEG_* von godot/scripts/altstadt.gd.
Mauern aus MAUERN_KUERZEN und MAUERN_LUECKEN erscheinen weiter mit ihrem vollen Verlauf. Braucht numpy und tools/spaltprobe.py.
"""
import json
import os
import re
import sys

import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
WURZEL = os.path.dirname(os.path.dirname(os.path.dirname(HIER)))
sys.path[:0] = [HIER, os.path.join(WURZEL, 'tools')]
import gelaende
import spaltprobe

GD = open(os.path.join(WURZEL, 'godot/scripts/altstadt.gd')).read()
D = os.path.join(WURZEL, 'godot/assets/models/altstadt/')
P = os.path.expanduser('~/Library/Application Support/Godot/app_userdata/Dresden/data/tiles/')


def liste(n):
    t=re.search(r'const %s := (\[.*?\]\])[ \t]*(?:#[^\n]*)?\n'%n,GD,re.S).group(1); t=re.sub(r'#.*','',t); return [q for q in json.loads(re.sub(r',(\s*\])',r'\1',t))]
WM,WT,WD,WB,WO=[liste(n) for n in('WEG_MAUERN','WEG_TREPPEN','WEG_DENKMAL_ORTE','WEG_BAEUME_ORTE','WEG_OBJEKTE')]
weg=lambda p,L:any(np.hypot(p[0]-q[0],p[1]-q[1])<.4 for q in L)
KA=[('410_5656',0,0),('410_5654',0,0),('412_5656',0,0),('414_5656',0,0)]
OB=[]
for k,ox,oz in KA:
    c=json.load(open(P+k+'/city.json'))
    for t in c.get('trees',[]):
        if not weg(t,WB) and not(600<=t[0]<=925 and -372<=t[1]<=-285): OB.append(('Baum',t[0],t[1],t[2],.25))
    for n in('lamps','signals','props'):
        for t in c.get(n,[]): OB.append((n+(' '+str(t[3]) if n=='props' else ''),t[0],t[1],t[2],.2))
    L=c.get('life',{})
    for t in L.get('furniture',[]): OB.append(('Möbel '+t[0],t[1],t[2],t[3],.3))
    for t in L.get('monuments',[]):
        if not weg(t[1:],WD) and t[5] not in('Abend','Mittag','Morgen','Nacht'): OB.append(('Denkmal '+str(t[5]),t[1],t[2],t[3],.5))
    for t in L.get('signs',[]): OB.append(('Schild',t[2],t[3],t[4],.1))
    for t in L.get('names',[]): OB.append(('Straßenschild '+t[4],t[0],t[1],t[2],.1))
    for t in L.get('boards',[]): OB.append(('Tafel',t[1],t[2],t[3],.1))
    for t in c.get('parked',[]): OB.append(('Parkend',t[0],t[1],t[2],.9))
    for t in c.get('tram_poles',[]): OB.append(('Fahrmast',t[0],t[1],t[2],.15))
    for n,W in(('barriers',WM),('steps',WT)):
        for t in c.get(n,[]):
            p=np.array([q[:2] for q in t['pts']],float)
            if weg(p[0],W): continue
            for a,b in zip(p,p[1:]):
                m=max(1,int(np.hypot(*(b-a))/.5))
                for i in range(m+1): q=a+(b-a)*i/m; OB.append(('%s [%.2f,%.2f]'%('Mauer' if n=='barriers' else 'Treppe',*p[0]),q[0],q[1],None,.05))
OB=[o for o in OB if o[0].startswith(('Mauer','Treppe')) or not weg(o[1:3],WO)]
A=np.array([[o[1],o[2]] for o in OB])
E={}
for z in GD.splitlines():
    m=re.match(r'\s*\{"file": "(\w+)\.glb", "x": ([-\d.]+), "y": ([-\d.]+), "z": ([-\d.]+), "yaw": ([-\d.]+)',z)
    if m: E.setdefault(m[1],tuple(map(float,m.groups()[1:])))
ges=0
for n in(sys.argv[1:] or sorted(E)):
    f=D+n+'.glb'
    if n not in E or not os.path.exists(f): print(n,'fehlt'); continue
    T=[t for a,_,t in spaltprobe.lade(f) if a.lower().startswith('kollision')]
    if not T: print(n,'ohne Kollision'); continue
    T=np.concatenate(T); x,y,z,w=E[n]; a=np.radians(w); c,s=np.cos(a),np.sin(a)
    T=np.stack([T[...,0]*c+T[...,2]*s+x,T[...,1]+y,-T[...,0]*s+T[...,2]*c+z],-1)
    lo,hi=T.min((0,1)),T.max((0,1)); I=np.where((A[:,0]>lo[0]-.5)&(A[:,0]<hi[0]+.5)&(A[:,1]>lo[2]-.5)&(A[:,1]<hi[2]+.5))[0]
    if not len(I): continue
    F=gelaende.Feld(A[I,0].min()-3,A[I,1].min()-3,A[I,0].max()+3,A[I,1].max()+3); aus={}
    nn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); B=T[abs(nn[:,1])>.7*np.linalg.norm(nn,axis=1)]
    for i in I:
        art,px,pz,py,r=OB[i]; g=F(px,pz)
        u,v=B[:,1]-B[:,0],B[:,2]-B[:,0]; d=u[:,0]*v[:,2]-u[:,2]*v[:,0]; d=np.where(abs(d)<1e-9,1e-9,d); qx,qz=px-B[:,0,0],pz-B[:,0,2]
        k,l=(qx*v[:,2]-qz*v[:,0])/d,(u[:,0]*qz-u[:,2]*qx)/d; H=(B[:,0,1]+k*u[:,1]+l*v[:,1])[(k>-1e-6)&(l>-1e-6)&(k+l<1+1e-6)]
        fl=H[(H<g+2.6)&(H>g-3)]; boden=max([g]+list(fl)) if len(fl) else g; h=boden+1.0
        t=T[(T[...,1].min(1)<h)&(T[...,1].max(1)>h)]; ab,drin=99,False
        if len(t):
            seg=[]
            for q in t:
                e=[]
                for a_,b_ in((0,1),(1,2),(2,0)):
                    ya,yb=q[a_,1]-h,q[b_,1]-h
                    if (ya<0)!=(yb<0): e.append((q[a_]+(q[b_]-q[a_])*ya/(ya-yb))[[0,2]])
                if len(e)==2: seg.append(e)
            seg=np.array(seg); a_,b_=seg[:,0],seg[:,1]; e=b_-a_; tt=np.clip(((px-a_[:,0])*e[:,0]+(pz-a_[:,1])*e[:,1])/np.maximum(1e-9,(e**2).sum(1)),0,1); ab=np.hypot(a_[:,0]+tt*e[:,0]-px,a_[:,1]+tt*e[:,1]-pz).min()
            par=lambda p,q,A0,A1:(((a_[:,q]>A1)!=(b_[:,q]>A1))&(A0<a_[:,p]+(A1-a_[:,q])*e[:,p]/np.where(e[:,q]==0,1e-9,e[:,q]))).sum()%2
            drin=par(0,1,px,pz) and par(1,0,pz,px)
        st=[]
        if ab<r or drin: st.append('steckt')
        if boden-g>.12: st.append('Boden %+.2f'%(boden-g))
        if st: aus.setdefault(art,[]).append((round(px,1),round(pz,1),round(g,2),' '.join(st)))
    for k,v in sorted(aus.items()):
        ges+=1; print('%-16s %-44s %3d  %s'%(n,k[:44],len(v),'; '.join('(%s,%s) %s'%(q[0],q[1],q[3]) for q in (v if os.environ.get('ALLES') else v[:4]))))
print('Funde',ges)
