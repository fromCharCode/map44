"""Fährt beide Wagen rechnerisch durch Strecke und Stationen und meldet feste Bauteile im Umriss des Wagens."""
import json,math,struct,sys
import numpy as np
M=sys.argv[1]
def lade(f):
    b=open(f"{M}/{f}","rb").read(); n=struct.unpack("<I",b[12:16])[0]; J=json.loads(b[20:20+n]); B=b[28+n:]
    def acc(i):
        a=J["accessors"][i]; v=J["bufferViews"][a["bufferView"]]; o=v.get("byteOffset",0)+a.get("byteOffset",0)
        t={5126:"<f4",5125:"<u4",5123:"<u2",5121:"u1"}[a["componentType"]]; k={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4}[a["type"]]
        assert v.get("byteStride",0) in (0,np.dtype(t).itemsize*k)
        return np.frombuffer(B,t,a["count"]*k,o).reshape(-1,k)
    for nd in J["nodes"]:
        if "mesh" not in nd: continue
        for p in J["meshes"][nd["mesh"]]["primitives"]:
            P=acc(p["attributes"]["POSITION"]).astype(float)+np.array(nd.get("translation",[0,0,0])); I=acc(p["indices"]).ravel() if "indices" in p else np.arange(len(P))
            yield nd["name"],J["materials"][p["material"]]["name"],P[I].reshape(-1,3,3)
def punkte(T,ab=.25):
    aus=[]
    L=np.linalg.norm(T-np.roll(T,1,1),axis=2).max(1)
    for n in np.unique(np.clip(np.ceil(L/ab).astype(int),1,60)):
        t=T[np.clip(np.ceil(L/ab).astype(int),1,60)==n]
        for i in range(n+1):
            for j in range(n+1-i): aus.append(t[:,0]+(t[:,1]-t[:,0])*i/n+(t[:,2]-t[:,0])*j/n)
    return np.concatenate(aus)
W={}
for n,m,T in lade("sb_wagen.glb"):
    if n.endswith("_nah"): W.setdefault(n[:-4],[]).append((m,punkte(T,.05)))
for s,l in W.items():
    A=np.concatenate([p for _,p in l]); print(s,"Hülle",A.min(0).round(2),A.max(0).round(2))
U=np.array([0.95340829,-0.30168301]); Q=np.array([0.30168301,0.95340829]); namen=[]; X=[]; K=[]
for f in ("sb_strecke.glb","sb_tal.glb","sb_berg.glb"):
    for n,m,T in lade(f):
        if not n.endswith("_nah"): continue
        q=T[:,:,[0,2]]@Q; T=T[(q.min(1)<4.6)&(q.max(1)>-4.6)]          # nur Dreiecke im Streifen der Bahn
        if not len(T): continue
        p=punkte(T); p=p[np.abs(p[:,[0,2]]@Q)<4.6]; namen.append((n,m)); X.append(p); K.append(np.full(len(p),len(namen)-1))
X=np.concatenate(X); K=np.concatenate(K); T0=X[:,[0,2]]@U; o=np.argsort(T0); X=X[o]+np.array([6104.17,0,-279.06]); K=K[o]; T0=T0[o]
print("feste Punkte",len(X),flush=True)
D=json.load(open(f"{M}/schwebebahn.json")); A=np.array(D["achse"]); t0=D["t0"]
w=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1))])
def punkt(s,q):
    i=min(max(int(np.searchsorted(w,s,side="right"))-1,1),len(A)-3); u=(s-w[i])/(w[i+1]-w[i]); f=(A[i+1]-A[i-1])*(1-u)+(A[i+2]-A[i])*u; f[1]=0; f/=np.linalg.norm(f)
    return A[i]*(1-u)+A[i+1]*u+np.cross(f,[0,1,0])*q
bei=lambda t:np.interp(t-t0,np.arange(len(A)),w)
for nr,(seite,q) in enumerate((("links",-1),("rechts",1))):
    P=np.concatenate([p for _,p in W[seite]]); funde={}
    # Raumraster der Wagenoberfläche mit 7 cm Kantenlänge, je Zelle der Werkstoff des Wagens
    Z=.07; o0=P.min(0)-Z; dim=np.ceil((P.max(0)-o0)/Z).astype(int)+2; G=np.full(dim,-1,np.int16); mn=[m for m,_ in W[seite]]
    for i,(m,p) in enumerate(W[seite]): c=((p-o0)/Z).astype(int); G[c[:,0],c[:,1],c[:,2]]=i
    for s in np.arange(bei(D["halt_tal"]),bei(D["halt_berg"])+.01,1.):
        a=punkt(s-2.35*1.06,q*D["abstand"]); b=punkt(s+2.35*1.06,q*D["abstand"]); d=b-a; fl=np.array([d[0],0,d[2]]); L=np.linalg.norm(fl); z=-fl/L; x=np.cross([0,1,0],z)
        w0=math.atan2(d[1],L)-math.atan(.33); c,si=math.cos(w0),math.sin(w0); B=np.stack([x,np.array([0,1.,0]),z],1)@np.array([[1,0,0],[0,c,-si],[0,si,c]]); O=(a+b)/2
        tm=(O[[0,2]]-np.array([6104.17,-279.06]))@U; i0,i1=np.searchsorted(T0,[tm-6.5,tm+6.5]); F=X[i0:i1]; kk=K[i0:i1]
        c=np.floor(((F-O)@B-o0)/Z).astype(int); g=((c>=0)&(c<dim)).all(1); c=c[g]; kk=kk[g]; l=((F-O)@B)[g]; h=G[c[:,0],c[:,1],c[:,2]]; g=h>=0; l=l[g]; kk=kk[g]*1000+h[g]
        for q0 in np.unique(kk):
            r=l[kk==q0]; e=funde.setdefault((namen[q0//1000][0]+' '+namen[q0//1000][1],mn[q0%1000]),[1e9,-1e9,0,[],0]); e[0]=min(e[0],s); e[1]=max(e[1],s); e[2]+=len(r); e[3].append(np.r_[r.min(0),r.max(0)])
    print("==",seite)
    for (n,m),e in sorted(funde.items()):
        V=np.array(e[3]); print(f"  {n} an Wagen {m}: Weg {e[0]:.0f} bis {e[1]:.0f}, {e[2]} Punkte, lokal x {V[:,0].min():.2f}..{V[:,3].max():.2f} y {V[:,1].min():.2f}..{V[:,4].max():.2f} z {V[:,2].min():.2f}..{V[:,5].max():.2f}")
