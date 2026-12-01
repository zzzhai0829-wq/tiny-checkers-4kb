import os,json,time,urllib.request as u
U=os.environ.get('MAKEFUN_ENV_URL','')
MATE=100000
N=[0]
BUD=30000
TT={}
class Out(Exception):pass
def tick():
 N[0]+=1
 if N[0]>BUD:raise Out
def V(a,b):return a*8+b if 0<=a<8 and 0<=b<8 else -1
NB=[]
for s in range(64):
 r,f=divmod(s,8)
 NB.append([(V(r+dr,f+df),V(r+2*dr,f+2*df)) for dr,df in((1,-1),(1,1),(-1,-1),(-1,1))])
PM=tuple(r*5+min(f,7-f) for r in range(8) for f in range(8))
PK=tuple((min(f,7-f)+min(r,7-r))*2 for r in range(8) for f in range(8))
E=[(-175-PK[i^56],-100-PM[i^56],0,100+PM[i],175+PK[i]) for i in range(64)]
def dirs(p,sd):
 return range(4)if abs(p)==2 else((0,1)if sd==1 else(2,3))
def cp(b,s,sd,path,out):
 f=0
 for i in dirs(b[s],sd):
  st,ju=NB[s][i]
  if st>=0 and ju>=0 and b[st]*sd<0 and b[ju]==0:
   f=1;p=b[s];v=b[st]
   b[s]=0;b[st]=0;b[ju]=p
   if abs(p)==1 and (ju>55 if sd==1 else ju<8):
    b[ju]=2*sd;out.append(path+[ju])
   else:cp(b,ju,sd,path+[ju],out)
   b[s]=p;b[st]=v;b[ju]=0
 if not f and len(path)>1:out.append(path)
def caps(b,sd):
 out=[]
 for s,p in enumerate(b):
  if p*sd>0:cp(b,s,sd,[s],out)
 return out
def qui(b,sd):
 out=[]
 for s,p in enumerate(b):
  if p*sd>0:
   for i in dirs(p,sd):
    st,_=NB[s][i]
    if st>=0 and b[st]==0:out.append([s,st])
 return out
def gen(b,sd):
 c=caps(b,sd)
 return c if c else qui(b,sd)
def hasq(b,sd):
 for s,p in enumerate(b):
  if p*sd>0:
   for i in dirs(p,sd):
    st,_=NB[s][i]
    if st>=0 and b[st]==0:return 1
 return 0
def do(b,m,sd):
 o=b[m[0]];b[m[0]]=0;u=[]
 for a,c in zip(m,m[1:]):
  if abs(a-c)>9:
   q=(a+c)//2;u.append((q,b[q]));b[q]=0
 e=m[-1];b[e]=2*sd if abs(o)==1 and (e>55 if sd==1 else e<8) else o
 return o,u
def un(b,m,o,u):
 b[m[0]]=o;b[m[-1]]=0
 for q,v in u:b[q]=v
def ev(b):
 return sum(E[i][p+2] for i,p in enumerate(b))
def qs(b,sd,al,be,pl):
 tick()
 s=ev(b)*sd
 if s>=be:return be
 if s>al:al=s
 mv=caps(b,sd)
 if not mv:
  if not hasq(b,sd):return -MATE+pl
  return al
 for m in mv:
  o,u=do(b,m,sd)
  s=-qs(b,-sd,-be,-al,pl+1)
  un(b,m,o,u)
  if s>=be:return be
  if s>al:al=s
 return al
def sr(b,sd,d,al,be,pl):
 tick()
 if d==0:return qs(b,sd,al,be,pl)
 mv=gen(b,sd)
 if not mv:return -MATE+pl
 k=(bytes([x&7 for x in b]),sd)
 e=TT.get(k);ao=al
 if e and e[0]>=d:
  if e[1]==0:return e[2]
  if e[1]==1:al=max(al,e[2])
  elif e[2]<be:be=e[2]
  if al>=be:return e[2]
 mv.sort(key=lambda m:(0,-len(m)) if len(m)>2 or abs(m[0]-m[1])>9 else (1,0))
 if e and e[3] in mv:mv.remove(e[3]);mv.insert(0,e[3])
 best=-MATE;bm=None
 for m in mv:
  o,u=do(b,m,sd)
  s=-sr(b,-sd,d-1,-be,-al,pl+1)
  un(b,m,o,u)
  if s>best:best=s;bm=m
  if s>al:al=s
  if al>=be:break
 fl=2 if best<=ao else (1 if best>=be else 0)
 if len(TT)>300000:TT.clear()
 TT[k]=(d,fl,best,bm)
 return best
def root(b,sd,mv):
 if len(mv)==1:return mv[0]
 best=mv[0];N[0]=0;d=1
 try:
  while d<50:
   al=-MATE;bm=None
   for m in mv:
    o,u=do(b,m,sd)
    s=-sr(b,-sd,d-1,-MATE,-al,1)
    un(b,m,o,u)
    if s>al:al=s;bm=m
   if bm:best=bm
   d+=1
 except Out:pass
 return best
def call(p,o):
 return json.load(u.urlopen(u.Request(U+p,data=json.dumps(o).encode(),headers={'Content-Type':'application/json'}),timeout=30))
def parse(pos):
 t,sd,_=pos.split()
 b=[0]*64
 mp={'b':1,'B':2,'w':-1,'W':-2}
 for i,ch in enumerate(t):
  if ch!='.':
   r=i//4;k=i%4;f=2*k+(r&1)
   b[r*8+f]=mp[ch]
 return b,1 if sd=='b' else -1
def sq(s):return (int(s[1])-1)*8+ord(s[0])-97
def main():
 if not U:
  print('MAKEFUN_ENV_URL not set');return
 while True:
  g=None
  for _ in range(60):
   try:g=call('/game',{});break
   except Exception:time.sleep(1)
  if g is None:return
  if g.get('status')=='done':return
  n=g['game']
  try:
   while g.get('status')=='your_move':
    mv=g.get('legal_moves') or []
    if not mv:break
    b,sd=parse(g['position'])
    ps=[([sq(m[i:i+2]) for i in range(0,len(m),2)],m) for m in mv]
    try:ch=root(b,sd,[p for p,_ in ps])
    except Exception:ch=ps[0][0]
    s=next((st for p,st in ps if p==ch),ps[0][1])
    g=call('/move',{'game':n,'move':s})
  except Exception:
   try:call('/resign',{'game':n})
   except Exception:pass
main()
