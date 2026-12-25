"""Bauzäune der Karte vor fertigen Häusern: schreibt assets/models/facade/zaun_weg.json (gelesen von facade_parts.gd).
Aufruf: fence_gone.py <Ordner tiles> <Ordner assets/models/facade>, braucht shapely."""
import collections, json, math, os, sys
from shapely.geometry import Polygon,Point
from shapely import STRtree
D, F = (os.path.join(q, "") for q in sys.argv[1:3])
def js(p): return json.load(open(p)) if os.path.exists(p) else {}
Z=[];H=[]
for k in sorted(os.listdir(D)):
    c=js(D+k+"/city.json")
    if not c: continue
    z=[f for f in c["life"]["furniture"] if f[0]=="construction_fence"] if c.get("life") else []
    if not z: continue
    Z+=[(k,f) for f in z]; blk=js(F+f"dom_blocks/{k}.json"); gone=set(blk.get("weg",[]))
    for art,L in (("Karte",[b for b in c["buildings"] if b["id"] not in gone]),("ergänzt",js(F+f"lod2_parts/{k}.json").get("teile",[])),("ersetzt",blk.get("teile",[]))):
        H+=[(art,b["id"],b["gid"],Polygon([q[:2] for q in b["rings"][0]]).buffer(0),b["eave"]) for b in L if len(b["rings"][0])>2 and not b.get("elev") and b["eave"]>3.5]
print(len(Z),"Zaunfelder in",len({k for k,_ in Z}),"Kacheln; Beispiel",Z[0])
# Zaunfelder zu Baustellen verbinden (Abstand bis 12 m, Lücken sind Zufahrten)
P=[Point(f[1],f[2]) for _,f in Z]; T=STRtree(P); par=list(range(len(P)))
def fd(i):
    while par[i]!=i: par[i]=par[par[i]]; i=par[i]
    return i
for i,j in zip(*T.query(P,"dwithin",12.0)): par[fd(int(i))]=fd(int(j))
G=collections.defaultdict(list)
for i in range(len(P)): G[fd(i)].append(i)
hs=STRtree([h[3] for h in H])
W=collections.defaultdict(list); why=collections.Counter(); sites=[]
neu=[h[3] for h in H if h[0]!="Karte"]; ns=STRtree(neu); nah={int(i) for i in ns.query(P,"dwithin",3.0)[0]}
for g in G.values():
    ring=Polygon([(P[i].x,P[i].y) for i in g]).convex_hull if len(g)>2 else P[g[0]].buffer(3)
    if ring.area<1: ring=ring.buffer(2)
    cov=sum(H[j][3].intersection(ring).area for j in hs.query(ring))/ring.area
    v=sum(i in nah for i in g); full=cov>.6 and ring.area>300 or v>=.5*len(g)
    for i in g:
        if full or i in nah:
            f=Z[i][1]; W[Z[i][0]]+=[round(f[1]*100),round(f[2]*100)]; why["ganze Baustelle" if full else "einzeln vor neuem Haus"]+=1
    if full: sites.append((len(g),round(cov,2),v,Z[g[0]][0],round(ring.centroid.x),round(ring.centroid.y)))
json.dump(W,open(F+"zaun_weg.json","w"),separators=(",",":")); print(dict(why),{k:len(v)//2 for k,v in W.items()})
for q in sorted(sites,reverse=True): print("  weg",*q)
