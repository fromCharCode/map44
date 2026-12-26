"""Zeichnet jedes Hausmodell (nahe Stufe) aus 8 Richtungen leicht von unten und sucht Stellen, an denen die vorderste Fläche ihre Rückseite zeigt. Dort schaut man ins Haus.

  python3 tools/blasewitz/einblick.py                 alle Häuser, einige Minuten
  python3 tools/blasewitz/einblick.py ufer/ber14 …    nur diese
  LOCH=1 python3 …                                    nur eingefasste Stellen: Löcher in einer Wand oder Fenster ohne Scheibe, keine Dachuntersichten, keine Brandwände

Braucht numpy und scipy. Ausgabe je Stelle: Fläche, Richtung 0 bis 7, Werkstoff der sichtbaren Rückseite, Lage im Modell, Anteil des Randes auf Vorderseiten, Tiefe von Rand und Stelle.
"""
import sys,json,glob,os,math
from multiprocessing import Pool
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','')
sys.path.insert(0,R+'tools/blasewitz')
import numpy as np, dachluecke as D
from scipy import ndimage
PX=0.05
def bild(T,az,el):
    r=np.array([math.sin(az)*math.cos(el),math.sin(el),math.cos(az)*math.cos(el)])         # Blickrichtung
    x=np.array([math.cos(az),0,-math.sin(az)]); y=np.cross(r,x); y*=np.sign(y[1])
    U,V,W=T@x,T@y,T@r; n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])@r
    u0,v0=U.min(),V.min(); b,h=int((U.max()-u0)/PX)+2,int((V.max()-v0)/PX)+2
    Z=np.full((h,b),1e9); H=np.zeros((h,b),bool); Q=np.full((h,b),-1,np.int32)
    U=(U-u0)/PX; V=(V-v0)/PX; f=(U[:,1]-U[:,0])*(V[:,2]-V[:,0])-(U[:,2]-U[:,0])*(V[:,1]-V[:,0])
    for i in np.nonzero(abs(f)>0.6)[0]:
        a0,a1=int(math.ceil(U[i].min())),int(U[i].max())+1; c0,c1=int(math.ceil(V[i].min())),int(V[i].max())+1
        if a0>=a1 or c0>=c1: continue
        gx,gy=np.arange(a0,a1)[None,:],np.arange(c0,c1)[:,None]
        w1=((gx-U[i,0])*(V[i,2]-V[i,0])-(U[i,2]-U[i,0])*(gy-V[i,0]))/f[i]; w2=((U[i,1]-U[i,0])*(gy-V[i,0])-(gx-U[i,0])*(V[i,1]-V[i,0]))/f[i]
        z=W[i,0]+w1*(W[i,1]-W[i,0])+w2*(W[i,2]-W[i,0]); s=(slice(c0,c1),slice(a0,a1)); k=(w1>=-1e-6)&(w2>=-1e-6)&(w1+w2<=1+1e-6)&(z<Z[s])
        Z[s]=np.where(k,z,Z[s]); H[s]=np.where(k,n[i]>0,H[s]); Q[s]=np.where(k,i,Q[s])
    return H,Q,Z,(x,y,r,u0,v0)
def haus(a):
    f,ort=a; r=D.lade(f,'_nah')
    if r is None: return None
    T,M=r; aus=[]
    lo,hi=T.min((0,1)),T.max((0,1)); y0=0.6                       # Boden, Vorderseite nach unten: Sonst schaut man von unten in jedes Haus
    e=[np.array(q,float) for q in((lo[0],y0,lo[2]),(hi[0],y0,lo[2]),(hi[0],y0,hi[2]),(lo[0],y0,hi[2]))]
    T=np.concatenate([T,[[e[0],e[1],e[2]],[e[0],e[2],e[3]]]]); M=np.append(M,['Boden']*2)
    for j in range(8):
        H,Q,Z,(x,y,r_,u0,v0)=bild(T,j*math.pi/4+0.2,0.2)
        vv,uu=np.nonzero(H); hy=y[1]*(vv*PX+v0)+x[1]*(uu*PX+u0)+r_[1]*Z[vv,uu]; H[vv,uu]=hy>0.75       # unter der Bodenplatte zählt nichts
        L,n=ndimage.label(ndimage.binary_opening(H,np.ones((2,2))))
        if not n: continue
        g=ndimage.sum(H,L,range(1,n+1))*PX*PX
        for k in np.nonzero(g>0.05)[0]:
            v,u=np.nonzero(L==k+1); m=len(u)//2; p=x*(u[m]*PX+u0)+y*(v[m]*PX+v0)+r_*Z[v[m],u[m]]
            # eingefasst: Rand der Stelle liegt fast überall auf Vorderseiten, die mindestens 0,2 m näher sind. Das ist ein Loch in einer Wand, keine Untersicht und keine Brandwand
            t_=slice(max(v.min()-3,0),v.max()+4),slice(max(u.min()-3,0),u.max()+4); m_=L[t_]==k+1; rd=ndimage.binary_dilation(m_,iterations=2)&~m_; zz=ndimage.grey_dilation(np.where(m_,Z[t_],-1e9),size=(5,5))
            gut=(Q[t_]>=0)&~H[t_]&(Z[t_]<zz-0.04); ein=float(gut[rd].mean()) if rd.any() else 0.0
            aus.append((round(float(g[k]),2),j,M[Q[v[m],u[m]]],[round(float(t),1) for t in p],round(ein,2),[round(float(np.median(Z[t_][rd&gut])) if (rd&gut).any() else 0,1),round(float(Z[v[m],u[m]]),1)]))
    return os.path.basename(f)[:-4],os.path.basename(os.path.dirname(f)),aus,ort
if __name__=='__main__':
    A=[]
    for f in sorted(glob.glob(R+'godot/assets/models/blasewitz/*/modelle.json')):
        for t,l in json.load(open(f)).items():
            for m in l:
                p=os.path.join(os.path.dirname(f),m['datei']+'.glb')
                if m['weg'] and os.path.exists(p) and (len(sys.argv)<2 or os.path.basename(os.path.dirname(f))+'/'+m['datei'] in sys.argv[1:]): A.append((p,m['ort']))
    with Pool(int(os.environ.get('N','8'))) as P: E=[e for e in P.imap_unordered(haus,A,2) if e]
    if os.environ.get('AUS'): json.dump(E,open(os.environ['AUS'],'w'),default=str)
    if os.environ.get('LOCH'): E=[(n,o,[x for x in l if x[4]>=0.9],t) for n,o,l,t in E]
    F=[e for e in E if e[2]]; F.sort(key=lambda e:-sum(x[0] for x in e[2])); print(len(A),'Häuser,',len(F),'mit Einblick')
    for n,o,l,_ in F[:150]: print('%-11s %-16s %3d Stellen %6.2f m²'%(o,n,len(l),sum(x[0] for x in l)),[(x[0],x[1],str(x[2]),x[3],*x[4:]) for x in sorted(l,key=lambda x:-x[0])[:2]])
