import cv2,subprocess,time,sys,os,numpy as np,random
def sh(c): subprocess.run(c,shell=True)
def shot(p): sh('DISPLAY=:9 import -window root '+p); return cv2.imread(p)
T={'pass':cv2.imread('/tmp/pass.png'),'no':cv2.imread('/tmp/no.png')}
def click(x,y,w=.2): sh('DISPLAY=:9 xdotool mousemove %d %d; sleep .25; DISPLAY=:9 xdotool click 1'%(x,y)); time.sleep(w)
N=int(sys.argv[1]); vex=len(sys.argv)>2; last=None; same=0; os.system('mkdir -p /tmp/auto; rm -f /tmp/auto/*')
def col(im,x,y): b,g,r=[int(v) for v in im[y,x]]; return r,g,b
for k in range(N):
    sh('DISPLAY=:9 xdotool mousemove 1330 560'); time.sleep(1.3); im=shot('/tmp/z.png'); act='?'
    # option buttons: chip column x=655..690, body x=970
    rows=[]
    for y in range(230,480):
        r,g,b=col(im,970,y)
        kind=None
        if g>r+35 and g>b+20 and 70<g<160 and r<80: kind='green'
        elif r>100 and 70<g<130 and b<75 and r>g+20: kind='gold'
        elif abs(r-g)<14 and b>r+8 and 45<r<100 and b<120: kind='grey'
        elif r>70 and r>g*1.7 and r>b*1.7 and r<130: kind='red'
        if kind: rows.append((y,kind))
    btn=[]
    for y,kd in rows:
        if btn and btn[-1][2]==kd and y-btn[-1][1]<=2: btn[-1][1]=y
        else: btn.append([y,y,kd])
    btn=[(int((a+b)/2),kd) for a,b,kd in btn if b-a>=10]
    v=cv2.minMaxLoc(cv2.matchTemplate(im,T['no'],cv2.TM_CCOEFF_NORMED))
    kinds=[b[1] for b in btn]
    sel=col(im,1100,135)
    issel=sel[2]>150 and sel[2]>sel[1]+55 and max(col(im,900,372)[:2])<110 and abs(col(im,1213,300)[0]-col(im,1213,200)[0])<30
    if issel: btn=[]
    if v[1]>.93: act='No'; click(v[3][0]+20,v[3][1]+10)
    elif len(btn)>=2 or (btn and btn[0][1]=='gold'):
        c=[b for b in btn if b[1] in('green','gold')]; g=[b for b in btn if b[1]=='grey']
        if os.environ.get('CLAIM') and im[318,815][1]>im[318,815][2]+30 and len(c)>=2:
            print('CLAIM',c); click(800,c[1][0],0)
            for q in range(14): shot('/tmp/claim%02d.png'%q)
            sys.exit()
        pick=(random.choice(c) if c and random.random()<(.05 if os.environ.get('CLAIM') and not(im[318,815][1]>im[318,815][2]+30) else .95) else g[0] if g else btn[0]); act='menu %s -> %s'%(kinds,pick); click(800,pick[0])
    elif sel[2]>150 and sel[2]>sel[1]+55 and max(col(im,900,372)[:2])<110 and abs(col(im,1213,300)[0]-col(im,1213,200)[0])<30: act='select'; [click(x,270,.3) for x in (630,755,880,1005,1130)[:random.choice((5,1,2,3,4))]]; click(880,402)
    else:
        f=im[418:575,560:1200].astype(int); lit=((f[:,:,2]>150)&(f[:,:,1]>130)&(f[:,:,0]<130)&(f[:,:,2]-f[:,:,0]>60)).mean()
        if lit>.035: act='zone'; [click(x,y,.3) for y in (450,535) for x in (770,650,890,1000,1110)]
        else:
            act="idle"; click(887,344,.2);  (sys.exit() if os.environ.get("STOP") and col(im,560,38)[0]>80 else None); click(1070,262,.2); click(1070,274,.2)
            if random.random()<.3: click(random.randint(700,1060),632,.4); click(random.randint(700,1060),560,.3)
    print(k,act,flush=True); cv2.imwrite('/tmp/auto/%03d.png'%k,im)
    if not subprocess.run('pgrep -f WindBot.exe',shell=True,capture_output=True).stdout: print('BOT GONE'); break
