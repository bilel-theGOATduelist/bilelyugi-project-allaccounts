# record duels: format per duel -> /tmp/wt/dNNN.bin ; card data cards.txt ; scripts /tmp/wt/s
import drv,v9,random,os,struct,shutil,sys,re
PZ=v9.PZ; mode,idx,seed=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
src=open('drv.py').read()
rec=[]
G=drv.run.__globals__
orig=drv.C.CDLL
class Lib:
    def __init__(s,l): s.l=l
    def __getattr__(s,n):
        f=getattr(s.l,n)
        if n=='OCG_DuelSetResponse':
            def g(d,b,k): rec.append(('R',bytes(b[:k]))); return f(d,b,k)
            return g
        if n=='OCG_DuelProcess':
            def h(d): rec.append(('P',b'')); return f(d)
            return h
        return f
class CC:
    def __getattr__(s,n): return getattr(__import__('ctypes'),n)
    def CDLL(s,p): return Lib(orig(p))
    def string_at(s,p,n):
        b=__import__('ctypes').string_at(p,n); rec.append(('M',b)); return b
G['C']=CC()
cards={}
drv.srd=drv.srd.replace("if os.path.exists(p):","if os.path.exists(p):\n            import shutil; shutil.copy(p,'/tmp/wt/s/'+base)")
drv.defs=drv.defs+"\n_cr=card_reader\ndef card_reader(a,code,out):\n    _cr(a,code,out); d=out.contents\n    CARDS[code]=[d.code,d.alias,d.type,d.level,d.attribute,d.race,d.attack,d.defense,d.lscale,d.rscale,d.link_marker]+[x for x in (d.setcodes[i] for i in range(5)) if 1][:0]+(list(iter_sc(d)))\n"
def iter_sc(d):
    r=[];i=0
    if not d.setcodes: return r
    while d.setcodes[i]: r.append(d.setcodes[i]); i+=1
    return r
import builtins; builtins.CARDS=cards; builtins.iter_sc=iter_sc
pz=[None]; op=drv.drv_puzzle
if mode=='gem': o=None
real=drv.puzzle
def cap(f):
    b=real(f); pz[0]=b; return b
if mode=='fuzz': run.__globals__['puzzle']=cap; r=one(seed)
else:
    r=v9.one(idx,seed); pz[0]=open(PZ[idx],'rb').read()
k=sys.argv[4]
with open('/tmp/wt/d%s.bin'%k,'wb') as f:
    f.write(struct.pack('<I',len(pz[0]))+pz[0])
    for t,b in rec: f.write(t.encode()+struct.pack('<I',len(b))+b)
with open('/tmp/wt/c%s.txt'%k,'w') as f:
    for c,v in cards.items(): f.write(' '.join(map(str,[c]+v+[0]))+'\n')
print(k,mode,'messages',sum(t=='M' for t,_ in rec),'answers',sum(t=='R' for t,_ in rec))
