"""Standseilbahn: geglättete Achse und Gleishöhe. Aufruf: ss_masse.py <standseilbahn.json> <ss_bau.json>, danach ss_boden.py für das Gelände.
Achse aus OpenStreetMap, Höhe aus DOM1 mit den Grenzen des Betreibers (9,5 bis 29 Prozent, 95 m Höhenunterschied)."""
import json,sys,numpy as np
from scipy.interpolate import splprep,splev
from scipy.optimize import lsq_linear
sys.path.insert(0,"."); from geo import dom,ter
d=np.load("stand.npz"); A,s=d["A"],d["s"]
from scipy.optimize import minimize
W={w["id"]:np.array(w["p"],float) for w in json.load(open("osm.json"))["wege"] if w["id"] in (216271601,)}
Z=W[216271601]                                              # zweites Gleis der Ausweiche
def auf(L,p):
    b=(1e9,None)
    for u,v in zip(L[:-1],L[1:]):
        k=np.clip((p-u)@(v-u)/((v-u)@(v-u)),0,1); q=u+(v-u)*k; e=np.hypot(*(p-q)); b=min(b,(e,tuple(q)))
    return np.array(b[1]),b[0]
# Mittelachse: in der Ausweiche die Mitte beider Gleise
M=[]; halb=[]
for p,t in zip(A,s):
    if 239.5<t<317: q,e=auf(Z,p); M.append((p+q)/2); halb.append(e/2)
    else: M.append(p)
M=np.array(M)
for i in range(1,len(M)-1):                                  # hinter dem unteren Tunnel liegt die ebene Trasse im Gelände weiter links als bei OSM
    if 95<s[i]<112: e=(M[i+1]-M[i-1])/np.hypot(*(M[i+1]-M[i-1])); M[i]-=.5*np.array([-e[1],e[0]])
print("halber Gleisabstand",np.round(halb,2))
sm=np.r_[0,np.cumsum(np.hypot(*np.diff(M,axis=0).T))]
f=np.arange(0,sm[-1]+.01,2.0); G=np.c_[np.interp(f,sm,M[:,0]),np.interp(f,sm,M[:,1])]
# Glättung mit Schranke: Krümmungsänderung klein, Eckpunkte höchstens 0,35 m entfernt (innen an den Ecken liegt die wahre Kurve außerhalb der Sehne)
k=len(f); D3=np.diff(np.eye(k),3,axis=0); gew=np.ones(k)*.02
for i in [np.abs(f-x).argmin() for x in sm]: gew[i]=1.0
for _ in range(40):
    L=np.linalg.solve(np.diag(gew)+300*D3.T@D3,gew[:,None]*G); e=np.hypot(*(L-G).T)
    ix=[np.abs(f-x).argmin() for x in sm]; schl=[i for i in ix if e[i]>.30]
    if not schl: break
    for i in schl: gew[i]*=1.5
tck,_=splprep(L.T,u=f,s=0,k=4); P=np.array(splev(np.arange(0,sm[-1],.05),tck)).T
w=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; t=np.arange(0,int(w[-1])+1.0); P=np.c_[np.interp(t,w,P[:,0]),np.interp(t,w,P[:,1])]
A=M
ab=[np.min(np.hypot(*(P-a).T)) for a in A]; print("Abweichung von OSM höchstens %.2f m, Mittel %.2f"%(max(ab[1:-1]),np.mean(ab)))
E=np.gradient(P,axis=0); E/=np.hypot(*E.T)[:,None]; N=np.c_[-E[:,1],E[:,0]]; kr=np.abs(np.gradient(np.unwrap(np.arctan2(*E.T[::-1])))); print("kleinster Radius %.0f m bei %d"%(1/kr[3:-3].max(),3+kr[3:-3].argmax()))
TU=[(16,101.5),(471,519.5)]; offen=np.ones(len(t),bool)
for a,b in TU: offen&=~((t>=a)&(t<=b))
offen&=(t>=0)&(t<=len(t))
Y=np.array([np.median([dom(*(p+n*q)) for q in(-.6,-.3,0,.3,.6)]) for p,n in zip(P,N)])
offen[t>534]=False; offen[t<2]=False; Y[(t<16)|(t>519.5)]=[ter(*p)+.06 for p in P[(t<16)|(t>519.5)]]          # unter den Dächern der Stationen zählt nur die Randbedingung
n=len(t); C=np.tril(np.ones((n,n)),-1); C=np.c_[np.ones(n),C[:,:n-1]]          # y = y0 + Summe der Steigungen
D2=np.zeros((n-2,n)); 
for i in range(n-2): D2[i,i+1],D2[i,min(i+2,n-1)]=-1,1
gw=np.where(offen,1.0,0.0); y0,y1=7.1,7.1+95.0
for _ in range(12):
    M=np.r_[C*gw[:,None]**.5,D2*60,C[[0]]*6,C[[-1]]*6]; b=np.r_[Y*gw**.5,np.zeros(n-2),[y0*6,y1*6]]
    r=lsq_linear(M,b,(np.r_[-50,np.full(n-1,.095)],np.r_[200,np.full(n-1,.29)])).x; y=C@r; e=Y-y; gw=np.where(offen,1/np.maximum(np.abs(e),.15)*.15*np.where(e>0,.6,1.0),0)
g=np.r_[r[1:],r[-1]]; print("Steigung %.3f bis %.3f, Höhe %.1f bis %.1f"%(g.min(),g.max(),y[0],y[-1])); print("Restfehler offen Median %.2f, 80 %% %.2f"%(np.median(np.abs(e[offen])),np.percentile(np.abs(e[offen]),80)))
for a in range(0,n,24): print(a,"Gleis %.1f  DOM %.1f  Gelände %.1f  Steigung %.1f %%"%(y[a],Y[a],ter(*P[a]),g[a]*100))
# an beiden Enden gerade verlängert: Prellböcke und Hallen
VOR,NACH=8,12
e0,e1=P[1]-P[0],P[-1]-P[-2]; P=np.r_[[P[0]-e0*k for k in range(VOR,0,-1)],P,[P[-1]+e1*k for k in range(1,NACH+1)]]; y=np.r_[[y[0]-.10*k for k in range(VOR,0,-1)],y,[y[-1]+.23*k for k in range(1,NACH+1)]]
E=np.gradient(P,axis=0); E/=np.hypot(*E.T)[:,None]; N=np.c_[-E[:,1],E[:,0]]
lauf={"quelle":"Achse OpenStreetMap (ODbL), Höhen DOM1 und DGM1 GeoSN (dl-de/by-2-0)","t0":-VOR,"schritt":1.0,"achse":[[round(float(x),3),round(float(h),3),round(float(z),3)] for (x,z),h in zip(P,y)],
 "abstand":1.25,"weichen":[234.0,247.0,311.0,324.0],"halt_tal":7.4,"halt_berg":543.0,"fahrzeit":300.0,"abfahrt_minuten":[0,15,30,45],"betrieb":[6.5,21.0]}
json.dump(lauf,open(sys.argv[1],"w"),separators=(",",":"))
Q=range(-16,17)
json.dump({"t0":-VOR,"q0":-16,"tunnel":[[17.0,100.8],[471.5,519.3]],"viadukt":[233.0,335.0],"weg":[211.0,225.5],"profil":[[round(ter(*(p+q*m)),2) for q in Q] for p,m in zip(P,N)]},open(sys.argv[2],"w"),separators=(",",":"))
