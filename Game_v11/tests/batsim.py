#mini simulator of the .bat commands we use. batsim.py file.bat fake_C_drive downloads_dir
import re,sys,os,shutil,hashlib,zipfile,glob
bat,C,DL=sys.argv[1:4]; L=[l for l in open(bat,newline='').read().split('\r\n')]
lab={l[1:].split()[0].upper():n for n,l in enumerate(L) if l.startswith(':')}
env={'~dp0':'Z:\\pkg\\','USERPROFILE':'U:','TEMP':'T:'}; out=[]
R={'C:':C,'Z:\\pkg':os.path.dirname(os.path.abspath(bat)),'U:\\Downloads':DL,'T:':'/tmp/simT'}; os.makedirs('/tmp/simT',exist_ok=True)
def P(p):
    p=p.strip().strip('"')
    for k,v in R.items():
        if p.upper().startswith(k.upper()): return v+p[len(k):].replace('\\','/')
    raise Exception('path outside: '+p)
def ex(s,a):
    s=s.replace('%~1',a or '').replace('%~dp0',env['~dp0'])
    s=re.sub(r'%(\w+)%',lambda m:env.get(m[1].upper(),''),s); return s.replace('%%','%')
class Exit(Exception): pass
def run(n,a=None):
    err=0
    while n<len(L):
        l=ex(L[n],a); n+=1
        while True:
            t=l.strip().lstrip('@'); m=re.match(r'if (not )?exist ("[^"]*"|\S+) (.*)',t)
            if m:
                if os.path.exists(P(m[2]))!=bool(m[1]): l=m[3]; continue
                t='';break
            m=re.match(r'if (not )?errorlevel 1 (.*)',t)
            if m:
                if (err>=1)!=bool(m[1]): l=m[2]; continue
                t='';break
            m=re.match(r'if (not )?defined (\w+) (.*)',t)
            if m:
                if bool(env.get(m[2].upper()))!=bool(m[1]): l=m[3]; continue
                t='';break
            break
        if not t or t[0]==':' or t in('echo off','setlocal','pause','pause >nul') or t.startswith('title'): continue
        c=t.split()[0].lower()
        if c.startswith('echo'):
            m=re.match(r'echo[ .](.*?)(>>|>)"([^"]*)"$',t)
            if m: open(P(m[3]),'a' if m[2]=='>>' else 'w').write(m[1]+'\n')
            else: out.append(t[5:]); 
        elif c=='set': k,v=re.match(r'set "(\w+)=(.*)"',t).groups(); env[k.upper()]=v
        elif c=='goto': n=lab[t.split()[1].upper()]+1
        elif c=='call': err=run(lab[t.split()[1][1:].upper()]+1,re.search(r'"(.*)"',t)[1])
        elif c=='exit':
            if a is None: raise Exit(int(t.split()[-1]))
            return int(t.split()[-1])
        elif c=='copy':
            x,y=re.findall(r'"([^"]*)"',t)
            try: shutil.copy(P(x),P(y)); err=0
            except OSError as e: err=1; out.append('COPY ERR %s'%e)
        elif c=='ren': x,y=re.findall(r'"([^"]*)"',t); os.rename(P(x),os.path.join(os.path.dirname(P(x)),y))
        elif c=='del': os.remove(P(re.search(r'"(.*)"',t)[1])); err=0
        elif c=='mkdir': os.makedirs(P(t[6:]))
        elif c=='rmdir': shutil.rmtree(P(re.search(r'"(.*)"',t)[1]))
        elif c=='findstr': k,f=re.match(r'findstr /c:"([^"]*)" "([^"]*)"',t).groups(); err=0 if k in open(P(f)).read() else 1
        elif c=='certutil': f,h=re.search(r'-hashfile "([^"]*)".*findstr /i "(\w+)"',t).groups(); err=0 if hashlib.sha256(open(P(f),'rb').read()).hexdigest()==h.lower() else 1
        elif c=='for' and '/r' not in t:
            for q in re.findall(r'"([^"]*\*[^"]*)"',t):
                for z in sorted(glob.glob(P(q))): env['ZIP']=[k for k in R if z.startswith(R[k])][0]+z[len(R[[k for k in R if z.startswith(R[k])][0]]):].replace('/','\\')
        elif c=='powershell': zipfile.ZipFile(P(env['ZIP'])).extractall(P(env['TMPD'])); err=0
        elif c=='for':
            for d,_,fs in os.walk(P(env['TMPD'])):
                if 'ygoprodll.exe' in fs: shutil.copy(d+'/ygoprodll.exe',P(env['SRC']+'\\EDOPro.exe'))
        else: raise Exception('unknown command: '+t)
try: run(0); code='END'
except Exit as e: code=e
print('\n'.join(x for x in out if not x.startswith(' Copying'))); print('copied:',sum(x.startswith(' Copying') for x in out),'exit',code)
