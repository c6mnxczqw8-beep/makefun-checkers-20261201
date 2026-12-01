import json,os,urllib.request
U=os.environ["MAKEFUN_ENV_URL"]
F=[(i%4)*2+(i//4)%2 for i in range(32)]
R=[i//4 for i in range(32)]
SQ={(F[i],R[i]):i for i in range(32)}
NM=["abcdefgh"[F[i]]+str(R[i]+1) for i in range(32)]
D=[(1,1),(1,-1),(-1,1),(-1,-1)]
NB=[[SQ.get((F[i]+D[d][0],R[i]+D[d][1]),-1) for d in range(4)] for i in range(32)]
JB=[[NB[NB[i][d]][d]if NB[i][d]>=0 else -1 for d in range(4)] for i in range(32)]
DS={"b":(0,2),"w":(1,3),"B":range(4),"W":range(4)}
RB=[0,0,2,4,6,9,13,0]
PM=[RB[R[i]]+(3 if 2<=F[i]<=5 and 2<=R[i]<=5 else 0) for i in range(32)]
PK=[(min(F[i],7-F[i])+min(R[i],7-R[i]))*2 for i in range(32)]
VAL={"b":100,"B":290,"w":100,"W":290}
def jf(bd,i,p,path,acc):
  ext=False
  for d in DS[p]:
    m=NB[i][d];l=JB[i][d]
    if l>=0 and bd[l]=="." and bd[m]!="." and(bd[m]in"wW")!=(p in"wW"):
      q=bd[m];bd[m]=".";bd[i]=".";bd[l]=p
      if R[l]in(0,7):acc.append(path+(l,))
      else:jf(bd,l,p,path+(l,),acc)
      bd[m]=q;bd[i]=p;bd[l]=".";ext=True
  if not ext and len(path)>1:acc.append(path)
def gen(bd,side):
  caps=[];own=[]
  for i in range(32):
    p=bd[i]
    if p!="."and(p in"wW")==side:own.append(i);jf(bd,i,p,(i,),caps)
  if caps:return caps,[]
  qui=[]
  for i in own:
    for d in DS[bd[i]]:
      n=NB[i][d]
      if n>=0 and bd[n]==".":qui.append((i,n))
  return caps,qui
def apply(bd,mv):
  bd=bd[:];p=bd[mv[0]];bd[mv[0]]="."
  for a,b in zip(mv,mv[1:]):
    if abs(R[b]-R[a])==2:bd[SQ[((F[a]+F[b])//2,(R[a]+R[b])//2)]]="."
  if R[mv[-1]]in(0,7):p=p.upper()
  bd[mv[-1]]=p;return bd
def evl(bd,side):
  s=0
  for i,p in enumerate(bd):
    if p==".":continue
    j=i if p in"bB"else 31-i
    v=VAL[p]+(PK[j]if p.isupper()else PM[j])
    s+=v if p in"bB"else -v
  return s if side==0 else -s
TT={};ND=0;CAP=0
def srch(bd,side,depth,alpha,beta,ply,q):
  global ND
  ND+=1
  if ND>CAP:raise TimeoutError
  caps,qui=gen(bd,side)
  if depth<=0 and not caps:return evl(bd,side)
  mvs=caps if caps else qui
  if not mvs:return -100000+ply
  key=("".join(bd),side)
  e=TT.get(key);tm=e[3]if e else None
  if e and e[0]>=depth:
    if e[2]==0:return e[1]
    if e[2]==1:alpha=max(alpha,e[1])
    else:beta=min(beta,e[1])
    if alpha>=beta:return e[1]
  def oscore(mv):
    s=10**7 if mv==tm else 0
    for a,b in zip(mv,mv[1:]):
      if abs(R[b]-R[a])==2:s+=VAL[bd[SQ[((F[a]+F[b])//2,(R[a]+R[b])//2)]]]
    return s
  mvs.sort(key=oscore,reverse=True)
  best=-10**9;bm=None;o=alpha
  for mv in mvs:
    cap=any(abs(R[b]-R[a])==2 for a,b in zip(mv,mv[1:]))
    nq=0 if cap else q+1
    sc=0 if nq>=40 else -srch(apply(bd,mv),1-side,depth-1 if depth>0 else 0,-beta,-alpha,ply+1,nq)
    if sc>best:best=sc;bm=mv
    if sc>alpha:alpha=sc
    if alpha>=beta:break
  TT[key]=(depth,best,(best<=o)*2+(best>=beta),bm)
  return best
def pick(bd,side,q,legal,cap):
  global ND,CAP
  caps,qui=gen(bd,side);mvs=caps if caps else qui
  names={mv:"".join(NM[s]for s in mv)for mv in mvs}
  if len(mvs)==1:cand=names[mvs[0]]
  else:
    best=mvs[0];CAP=ND+cap
    try:
      for depth in range(2,42,2):
        alpha=bb=-10**9;ib=best
        for mv in mvs:
          cp=any(abs(R[b]-R[a])==2 for a,b in zip(mv,mv[1:]))
          nq=0 if cp else q+1
          sc=0 if nq>=40 else -srch(apply(bd,mv),1-side,depth-1,-10**9,-alpha,1,nq)
          if sc>bb:bb=sc;ib=mv
          if sc>alpha:alpha=sc
        best=ib;mvs.sort(key=lambda m:m!=best)
        if ND>=CAP:break
    except TimeoutError:pass
    cand=names[best]
  if cand not in legal:
    cand=next((names[mv]for mv in mvs if names[mv]in legal),legal[0])
  return cand
def post(path,body):
  req=urllib.request.Request(U+path,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
  with urllib.request.urlopen(req)as r:return json.load(r)
while True:
  g=post("/game",{})
  if g["status"]=="done":break
  while g["status"]=="your_move":
    parts=g["position"].split()
    bd=list(parts[0]);side=parts[1]!="b";q=int(parts[2])
    cap=10000 if ND<4e6 else 2500 if ND<8e6 else 1000
    mv=pick(bd,side,q,g["legal_moves"],cap)
    g=post("/move",{"game":g["game"],"move":mv})