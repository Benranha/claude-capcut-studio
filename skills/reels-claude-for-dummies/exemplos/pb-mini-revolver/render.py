import cv2, numpy as np, sys, subprocess, math, os
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=1080,1920,30
rng=np.random.default_rng(5)
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def eout(x): x=min(1,max(0,x)); return 1-(1-x)**3
def eback(x):
    x=min(1,max(0,x)); c=1.9; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def lerp(a,b,x): return a+(b-a)*x
# ------------------------------------------------ hero (premultiplied)
HERO=np.load('hero.npy'); BIG=HERO.shape[0]
_a=HERO[...,3:4].astype(np.float32)/255
HP=np.dstack([(HERO[...,:3]*_a).astype(np.uint8),HERO[...,3]])
MUZ=(-515.0,45.0)
def Hmat(cx,cy,scale,roll=0,yaw=0,pitch=0):
    h=BIG/2; P=np.array([[-h,-h,0],[h,-h,0],[h,h,0],[-h,h,0]],np.float64)
    ya,pi_=math.radians(yaw),math.radians(pitch)
    Ry=np.array([[math.cos(ya),0,math.sin(ya)],[0,1,0],[-math.sin(ya),0,math.cos(ya)]])
    Rx=np.array([[1,0,0],[0,math.cos(pi_),-math.sin(pi_)],[0,math.sin(pi_),math.cos(pi_)]])
    Q=P@Ry.T@Rx.T; f=3200.0; q=Q[:,:2]*(f/(f+Q[:,2:3]))
    r=math.radians(-roll); R=np.array([[math.cos(r),-math.sin(r)],[math.sin(r),math.cos(r)]])
    q=(q@R.T)*scale+np.array([cx,cy])
    src=np.float32([[0,0],[BIG,0],[BIG,BIG],[0,BIG]])
    return cv2.getPerspectiveTransform(src,np.float32(q))
def pt(Hm,rx,ry):
    p=cv2.perspectiveTransform(np.float32([[[BIG/2+rx,BIG/2+ry]]]),Hm)[0,0]; return np.array(p,np.float64)
DIAG=(np.mgrid[0:H,0:W][1]*0.94+np.mgrid[0:H,0:W][0]*0.34).astype(np.float32)
def place(frame,cx,cy,scale,roll=0,yaw=0,pitch=0,bright=1.0,blur=0,sweep=None,sweep_w=130,sweep_s=0.3,glow=0.0,shadow=0.0,shadow_y=None,op=1.0):
    Hm=Hmat(cx,cy,scale,roll,yaw,pitch)
    w=cv2.warpPerspective(HP,Hm,(W,H),flags=cv2.INTER_LINEAR if scale>0.75 else cv2.INTER_AREA)
    if blur>0.6:
        q=cv2.resize(w,(W//4,H//4),interpolation=cv2.INTER_AREA); q=cv2.GaussianBlur(q,(0,0),blur/4+0.01); w=cv2.resize(q,(W,H)) if blur>6 else cv2.GaussianBlur(w,(0,0),blur)
    a=w[...,3]; col=w[...,:3]
    if op<1: a=cv2.convertScaleAbs(a,alpha=op); col=cv2.convertScaleAbs(col,alpha=op)
    if shadow>0:
        q=np.zeros((H//4,W//4),np.uint8); sy=(shadow_y if shadow_y is not None else cy+330*scale)
        cv2.ellipse(q,(int(cx/4),int(sy/4)),(int(420*scale/4),int(46*scale/4)+2),0,0,360,int(255*shadow),-1,cv2.LINE_AA)
        q=cv2.GaussianBlur(q,(0,0),10*scale+3); s=cv2.resize(q,(W,H)); frame=cv2.multiply(frame,cv2.merge([cv2.bitwise_not(s)]*3),scale=1/255)
    if glow>0:
        q=cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA); q=cv2.GaussianBlur(q,(0,0),26); q=cv2.resize(q,(W,H))
        g=cv2.convertScaleAbs(q,alpha=glow); frame=cv2.add(frame,cv2.merge([g,g,g]))
    if bright!=1.0: col=cv2.convertScaleAbs(col,alpha=bright)
    if sweep is not None:
        band=(np.exp(-((DIAG-sweep)/sweep_w)**2)*sweep_s)
        b=(band*a).astype(np.uint8); col=cv2.add(col,cv2.merge([b,b,b]))
    a3=cv2.merge([a,a,a])
    return cv2.add(cv2.multiply(frame,cv2.bitwise_not(a3),scale=1/255),col),Hm
# ------------------------------------------------ backgrounds
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
_r=np.sqrt(((xx-W/2)/(W*0.75))**2+((yy-H*0.42)/(H*0.62))**2)
BGD=np.clip(44-44*_r**1.25,7,255).astype(np.uint8); BGD=cv2.merge([BGD]*3)
BGL=np.clip(250-34*_r**1.6,200,255).astype(np.uint8); BGL=cv2.merge([BGL]*3)
GRAIN=[cv2.merge([rng.integers(0,255,(H,W),dtype=np.uint8)]*3) for _ in range(3)]
def bg(dark): return (BGD if dark else BGL).copy()
def finish(f,n,fade=1.0,flash=0.0):
    if flash>0: f=cv2.addWeighted(f,1,np.full_like(f,255),flash,0)
    f=cv2.addWeighted(f,1,GRAIN[n%3],0.045,-5.7)
    if fade<1: f=cv2.convertScaleAbs(f,alpha=fade)
    return f
# ------------------------------------------------ text
FB='/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'; FR='/usr/share/fonts/opentype/inter/InterDisplay-Regular.otf'; FS='/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf'
for _f in (FR,FS):
    if not os.path.exists(_f): raise SystemExit('font '+_f)
def word(s,font,size,color,track=-0.035):
    f=ImageFont.truetype(font,size); tr=track*size
    ws=[f.getlength(c) for c in s]; tw=int(sum(ws)+tr*(len(s)-1))+2
    asc,desc=f.getmetrics(); pad=int(size*0.25)
    im=Image.new('RGBA',(tw+pad*2,asc+desc+pad*2),(0,0,0,0)); d=ImageDraw.Draw(im); x=pad
    for c,wc in zip(s,ws): d.text((x,pad),c,font=f,fill=tuple(color)+(255,)); x+=wc+tr
    arr=np.array(im); arr=arr[...,[2,1,0,3]].copy()
    return arr,tw,pad,asc
class Line:
    def __init__(s,text,font,size,color,track=-0.035):
        s.size=size; s.words=[]; x=0; sp=size*0.24
        for wd in text.split(' '):
            arr,tw,pad,asc=word(wd,font,size,color,track)
            bl=arr.copy(); bl=cv2.GaussianBlur(bl,(0,0),size*0.09)
            s.words.append((arr,bl,x,tw,pad)); x+=tw+sp
        s.w=x-sp; s.h=arr.shape[0]-2*pad; s.pad=pad
    def xy(s,cx,i): return cx-s.w/2+s.words[i][2]
    def draw(s,f,cx,y,t,t0,stg=0.085,tout=None,rise=46,scale=1.0):
        for i,(arr,bl,x,tw,pad) in enumerate(s.words):
            k=eout((t-t0-i*stg)/0.32)
            if k<=0: continue
            op=min(1,k*1.4); dy=rise*(1-k)
            if tout is not None:
                e=ease((t-tout)/0.18); op*=1-e; dy-=34*e
            if op<=0.004: continue
            a=bl if (k<0.55 or (tout is not None and t>tout+0.06)) else arr
            put(f,a,cx-s.w/2+x-pad,y-pad+dy,op)
        return f
def put(frame,arr,x,y,op=1.0):
    if op<=0.003: return frame
    h,w=arr.shape[:2]; x=int(round(x)); y=int(round(y))
    x0,y0=max(0,x),max(0,y); x1,y1=min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0: return frame
    sub=arr[y0-y:y1-y,x0-x:x1-x]; a=sub[...,3:4].astype(np.float32)*(op/255)
    roi=frame[y0:y1,x0:x1].astype(np.float32); frame[y0:y1,x0:x1]=(roi*(1-a)+sub[...,:3]*a).astype(np.uint8); return frame
def putc(frame,arr,cx,cy,op=1.0,scale=1.0):
    if scale!=1.0: arr=cv2.resize(arr,None,fx=scale,fy=scale,interpolation=cv2.INTER_LINEAR)
    return put(frame,arr,cx-arr.shape[1]/2,cy-arr.shape[0]/2,op)
WHT=(245,245,245); BLK=(17,17,17); GRY=(150,150,150)
def scribble(f,cx,y,w,k,col,th=6):
    if k<=0: return f
    n=40; pts=[]
    for i in range(int(n*k)+1):
        u=i/n; pts.append((cx-w/2+w*u, y+10*math.sin(u*3.1)-6*u+3*math.sin(u*17)))
    if len(pts)>1: cv2.polylines(f,[np.int32(np.array(pts)*16)],False,col,th,cv2.LINE_AA,4)
    return f
def glint(f,p,I,size=120):
    if I<=0.02: return f
    lay=np.zeros((H//2,W//2),np.uint8); x,y=int(p[0]/2),int(p[1]/2); s=int(size/2*(0.6+0.4*I))
    cv2.line(lay,(x-s*2,y),(x+s*2,y),int(255*I),1,cv2.LINE_AA); cv2.line(lay,(x,y-s),(x,y+s),int(200*I),1,cv2.LINE_AA)
    cv2.circle(lay,(x,y),max(2,s//7),int(255*I),-1,cv2.LINE_AA)
    lay=cv2.add(cv2.GaussianBlur(lay,(0,0),2.2),cv2.GaussianBlur(lay,(0,0),9))
    l=cv2.resize(lay,(W,H)); return cv2.add(f,cv2.merge([l,l,l]))
def iris(prev,cur,k,c=(540,800)):
    if k>=1: return cur
    m=np.zeros((H//4,W//4),np.uint8); cv2.circle(m,(c[0]//4,c[1]//4),int(ease(k)*2300/4),255,-1,cv2.LINE_AA)
    m=cv2.resize(cv2.GaussianBlur(m,(0,0),2),(W,H)); m3=cv2.merge([m,m,m])
    return cv2.add(cv2.multiply(prev,cv2.bitwise_not(m3),scale=1/255),cv2.multiply(cur,m3,scale=1/255))
def shade(f,dark,y0=1120,amt=0.75):
    r=np.clip((np.arange(H)-y0)/300.0,0,1); r=r*r*(3-2*r)
    if dark: m=(255*(1-amt*r)).astype(np.uint8); return cv2.multiply(f,cv2.merge([np.repeat(m[:,None],W,1)]*3),scale=1/255)
    m=(255*amt*r).astype(np.uint8); M3=cv2.merge([np.repeat(m[:,None],W,1)]*3)
    return cv2.add(cv2.multiply(f,cv2.bitwise_not(M3),scale=1/255),cv2.multiply(np.full_like(f,244),M3,scale=1/255))
def badge(s,dark):
    a,tw,pad,asc=word(s,FS,40,WHT if dark else BLK,0.02); h=74; w=tw+56
    im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im); c=(255,255,255) if dark else (17,17,17)
    d.rounded_rectangle((1,1,w-2,h-2),h//2,fill=c+(26,),outline=c+(110,),width=2)
    arr=np.array(im)[...,[2,1,0,3]].copy(); t=a[pad:-pad,pad:pad+tw]; y=(h-t.shape[0])//2; x=28
    al=t[...,3:4].astype(np.float32)/255
    arr[y:y+t.shape[0],x:x+tw,:3]=(arr[y:y+t.shape[0],x:x+tw,:3]*(1-al)+t[...,:3]*al).astype(np.uint8)
    arr[y:y+t.shape[0],x:x+tw,3]=np.maximum(arr[y:y+t.shape[0],x:x+tw,3],t[...,3]); return arr
# ------------------------------------------------ shot fx (mono)
def kick(a): return math.exp(-a*6.5)*math.cos(a*16) if a>=0 else 0.0
def kicks(t,ts): return sum(kick(t-x) for x in ts)
def shakeamp(t,ts,amp=24): return sum(amp*math.exp(-(t-x)*9) for x in ts if t>=x)
def shake(f,amp,n):
    if amp<0.6: return f
    r=np.random.default_rng(1000+n); dx,dy=r.uniform(-amp,amp,2)
    return cv2.warpAffine(f,np.float32([[1,0,dx],[0,1,dy]]),(W,H),borderMode=cv2.BORDER_REFLECT)
def fire(frame,Hm,a,seed,size=1.0):
    if a<0 or a>1.1: return frame
    p=pt(Hm,*MUZ); p2=pt(Hm,MUZ[0]-100,MUZ[1]+13); d=p2-p; s=np.linalg.norm(d)/100.9; d/=np.linalg.norm(d)
    size*=s; perp=np.array([-d[1],d[0]]); r=np.random.default_rng(seed); age=int(a*FPS+1e-6)
    q=np.zeros((H//4,W//4),np.uint8)
    for k in range(16):
        v=d*r.uniform(120,520)+perp*r.uniform(-170,170); rad0=r.uniform(22,50)
        pos=p+v*(1-math.exp(-3.2*a))/3.2*size+np.array([0,-70*a*a]); rad=(rad0+150*a)*size; al=0.5*max(0,1-a/1.0)*min(1,a/0.06)
        if al>0: cv2.circle(q,(int(pos[0]/4*16),int(pos[1]/4*16)),int(rad/4*16),int(255*al),-1,cv2.LINE_AA,4)
    if q.max()>0:
        q=cv2.GaussianBlur(q,(0,0),7); sm=cv2.resize(q,(W,H)); s3=cv2.merge([sm,sm,sm])
        frame=cv2.add(cv2.multiply(frame,cv2.bitwise_not(s3),scale=1/255),cv2.multiply(np.full_like(frame,190),s3,scale=1/255))
    if a<0.45:
        for k in range(16):
            v=d*r.uniform(500,1700)+perp*r.uniform(-520,520); a0=max(0,a-0.035)
            p0=p+v*a0*size+np.array([0,300*a0*a0]); p1=p+v*a*size+np.array([0,300*a*a]); c=int(255*(1-a/0.45))
            cv2.line(frame,(int(p0[0]),int(p0[1])),(int(p1[0]),int(p1[1])),(c,c,c),3,cv2.LINE_AA)
    if age<4:
        I=[1.0,0.8,0.4,0.14][age]; lay=np.zeros((H,W,3),np.uint8); rr=np.random.default_rng(seed*7+age)
        def star(scale,col):
            pts=[]; n=14
            for k in range(n):
                th=2*math.pi*k/n; L=(0.16 if k%2 else rr.uniform(0.32,0.62))*scale; u=math.cos(th); w_=math.sin(th)
                if k%2==0: L*=1+1.9*max(0,u)**3
                pts.append(p+d*(u*L+0.10*scale)+perp*(w_*L*0.85))
            cv2.fillPoly(lay,[np.int32(np.array(pts)*16)],col,cv2.LINE_AA,4)
        S=380*size*(0.75+0.35*I); star(S,(150,150,150)); star(S*0.68,(215,215,215)); star(S*0.36,(255,255,255))
        lay=cv2.GaussianBlur(lay,(0,0),5); ql=cv2.GaussianBlur(cv2.resize(lay,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),28)
        frame=cv2.addWeighted(frame,1,cv2.resize(ql,(W,H)),2.2*I,0); frame=cv2.addWeighted(frame,1,lay,I,0)
    return frame
# ------------------------------------------------ copy
L_={ 'a1':Line('Parece',FR,78,WHT),'a2':Line('de verdade.',FB,132,WHT),
     'b1':Line('Mas cabe',FR,78,BLK),'b2':Line('na palma da mão.',FB,112,BLK),
     'c2':Line('detalhes',FR,84,WHT),
     'd1a':Line('Acabamento',FR,78,WHT),'d1b':Line('cromado.',FB,132,WHT),
     'd2a':Line('Cabo',FR,78,BLK),'d2b':Line('texturizado.',FB,128,BLK),
     'd3a':Line('Argola',FR,78,BLK),'d3b':Line('pra chaveiro.',FB,124,BLK),
     'e1':Line('E quando',FR,78,WHT),'e2':Line('dispara…',FB,132,WHT),
     'e3':Line('Chama',FR,78,WHT),'e4':Line('atenção.',FB,132,WHT),
     'f1':Line('Pequeno',FB,150,WHT),'f2':Line('no tamanho.',FR,84,WHT),
     'f3':Line('Gigante',FB,150,BLK),'f4':Line('no estilo.',FR,84,WHT),
     'g1':Line('Mini Revólver',FB,138,BLK),'g2':Line('miniatura cromada',FR,70,BLK),
}
NUM=[word(str(i),FB,520,WHT,0)[0] for i in (1,2,3)]
BANG=word('Bang.',FB,250,WHT)[0]
BD={k:badge(k,True) for k in ('01',)}; BLt={k:badge(k,False) for k in ('02','03')}
def pill():
    a,tw,pad,asc=word('Garanta o seu',FS,58,WHT,-0.02); h=132; w=tw+70+130
    im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,w-1,h-1),h//2,fill=(22,22,22,255))
    cx=w-66; d.ellipse((cx-42,24,cx+42,108),fill=(245,245,245,255))
    d.line((cx,88,cx,46),fill=(22,22,22,255),width=7); d.line((cx-17,62,cx,45,cx+17,62),fill=(22,22,22,255),width=7,joint='curve')
    arr=np.array(im)[...,[2,1,0,3]].copy(); t=a[pad:-pad,pad:pad+tw]; y=(h-t.shape[0])//2-2; x=58; al=t[...,3:4].astype(np.float32)/255
    arr[y:y+t.shape[0],x:x+tw,:3]=(arr[y:y+t.shape[0],x:x+tw,:3]*(1-al)+t[...,:3]*al).astype(np.uint8); return arr
PILL=pill()
def cursor(f,x,y,s=1.0):
    P=np.array([[0,0],[0,62],[16,48],[27,74],[39,69],[28,43],[50,43]],np.float64)*s+np.array([x,y])
    cv2.fillPoly(f,[np.int32(P*16)],(20,20,20),cv2.LINE_AA,4); cv2.polylines(f,[np.int32(P*16)],True,(250,250,250),5,cv2.LINE_AA,4); return f
# ------------------------------------------------ scenes
def sA(t,n):
    f=bg(True); e=eout(t/1.25)
    sc=lerp(2.7,0.80,e); yaw=lerp(55,0,e)+11*math.sin(t*1.3); roll=lerp(-28,-4,e)+2*math.sin(t*1.1)
    f,Hm=place(f,lerp(900,505,e),lerp(900,770,e)+12*math.sin(t*1.7),sc,roll,yaw,6*math.sin(t*0.9),bright=lerp(0.2,1,ease(t/1.3)),blur=lerp(22,0,ease(t/1.0)),sweep=lerp(-300,2300,ease((t-1.2)/1.2)),glow=0.16)
    gI=math.exp(-((t-1.75)/0.22)**2); f=glint(f,pt(Hm,-330,-10),gI,150)
    L_['a1'].draw(f,540,1250,t,0.85); L_['a2'].draw(f,540,1345,t,1.15)
    f=scribble(f,540,1345+L_['a2'].h+34,L_['a2'].w*0.9,eout((t-1.9)/0.45),WHT)
    return finish(f,n,fade=ease(t/0.35))
def sB(t,n):
    f=bg(False); e=eout(t/0.95)
    sc=lerp(0.80,0.33,e)*(1+0.02*math.sin(t*2.2)); roll=lerp(356,-4,e); cy=lerp(770,760,e)+14*math.sin(t*1.9)
    # dial ring
    k=eout((t-0.5)/0.6)
    if k>0:
        ov=f.copy(); R=int(lerp(120,290,k))
        for i in range(72):
            th=2*math.pi*i/72+t*0.35; r0=R; r1=R+(26 if i%6==0 else 13)
            cv2.line(ov,(int((540+r0*math.cos(th))*16),int((760+r0*math.sin(th))*16)),(int((540+r1*math.cos(th))*16),int((760+r1*math.sin(th))*16)),(40,40,40),2,cv2.LINE_AA,4)
        cv2.circle(ov,(540*16,760*16),(R-16)*16,(60,60,60),2,cv2.LINE_AA,4)
        f=cv2.addWeighted(ov,0.55*k,f,1-0.55*k,0)
    f,Hm=place(f,530,cy,sc,roll,14*math.sin(t*1.4),0,sweep=lerp(-300,2300,ease((t-1.4)/1.0)),sweep_s=0.35,shadow=0.42*e,shadow_y=1010)
    L_['b1'].draw(f,540,1245,t,0.7); L_['b2'].draw(f,540,1340,t,1.0)
    f=scribble(f,540,1340+L_['b2'].h+34,L_['b2'].w*0.55,eout((t-2.0)/0.45),BLK)
    return finish(f,n)
def sC(t,n):
    f=bg(True)
    f,Hm=place(f,540+40*t,820,1.75,-8+3*t,25-12*t,0,bright=0.22,blur=9)
    i=min(2,int(t/0.16)); k=eout((t-i*0.16)/0.2) if i<2 else eout((t-0.32)/0.35)
    putc(f,NUM[i],540,800+50*(1-k),min(1,k*1.5),scale=lerp(0.86,1.0,k))
    L_['c2'].draw(f,540,1090,t,0.5)
    return finish(f,n,flash=0.25*math.exp(-t*14))
def sD1(t,n):
    f=bg(True); u=ease(t/2.2); wh=math.exp(-t*8)
    fx=lerp(-440,-20,u)-420*wh; fy=lerp(50,-20,u); sc=lerp(1.55,1.75,u)
    f,Hm=place(f,540-fx*sc,780-fy*sc,sc,-4+8*wh,lerp(22,-14,u),4*math.sin(t*2),sweep=((t%1.1)/1.1)*2600-300,sweep_w=150,sweep_s=0.45,glow=0.14)
    f=glint(f,pt(Hm,-470,-25),math.exp(-((t-0.55)/0.2)**2),170); f=glint(f,pt(Hm,-60,-95),math.exp(-((t-1.55)/0.2)**2),170)
    f=shade(f,True)
    putc(f,BD['01'],540,1290,eout((t-0.15)/0.3)); L_['d1a'].draw(f,540,1350,t,0.25); L_['d1b'].draw(f,540,1440,t,0.5)
    return finish(f,n,flash=0.3*math.exp(-t*14))
def sD2(t,n):
    f=bg(False); u=ease(t/2.2); wh=math.exp(-t*8)
    fx=lerp(400,500,u)+500*wh; fy=lerp(-60,0,u); sc=lerp(1.25,1.42,u)
    f,Hm=place(f,540-fx*sc,800-fy*sc,sc,6-10*wh+2*math.sin(t*2.2),lerp(-18,12,u),0,sweep=((t%1.1)/1.1)*2600-300,sweep_w=150,sweep_s=0.3,shadow=0.3,shadow_y=1090)
    f=shade(f,False)
    putc(f,BLt['02'],540,1290,eout((t-0.15)/0.3)); L_['d2a'].draw(f,540,1350,t,0.25); L_['d2b'].draw(f,540,1440,t,0.5)
    return finish(f,n)
RING=(628.0,70.0)
def sD3(t,n):
    f=bg(False); wh=math.exp(-t*8); u=ease(t/2.2)
    sc=lerp(1.5,1.72,u); fx=RING[0]-70-600*wh; fy=RING[1]-40
    f,Hm=place(f,540-fx*sc,790-fy*sc,sc,8*math.sin(t*1.8)+14*wh,10*math.sin(t*1.5),0,shadow=0.3,shadow_y=1090)
    p=pt(Hm,*RING); k=eout((t-0.55)/0.4)
    if k>0:
        ov=f.copy(); cv2.circle(ov,(int(p[0]*16),int(p[1]*16)),int(lerp(190,92,k)*sc/1.6*16),(17,17,17),5,cv2.LINE_AA,4)
        k2=(t-0.9)%0.9/0.9
        if t>0.9: cv2.circle(ov,(int(p[0]*16),int(p[1]*16)),int(lerp(92,170,k2)*sc/1.6*16),(17,17,17),2,cv2.LINE_AA,4)
        f=cv2.addWeighted(ov,0.8*k,f,1-0.8*k,0)
    f=shade(f,False)
    putc(f,BLt['03'],540,1290,eout((t-0.15)/0.3)); L_['d3a'].draw(f,540,1350,t,0.25); L_['d3b'].draw(f,540,1440,t,0.5)
    return finish(f,n)
SHE=[1.5,2.3,2.7]
def sE(t,n):
    f=bg(True); K=kicks(t,SHE); ant=ease((t-1.0)/0.5)*(1 if t<1.5 else 0)
    e=eout(t/0.7)
    cx=lerp(1500,585,e)+70*K+30*ant+10*math.sin(t*2.3); cy=790+12*math.sin(t*1.9)-20*K
    f,Hm=place(f,cx,cy,0.70*(1+0.05*K)*(1-0.05*ant),lerp(30,-3,e)-15*K+6*ant,8*math.sin(t*1.2),0,glow=0.16,sweep=lerp(-300,2300,ease((t-3.0)/0.9)))
    for i,x in enumerate(SHE): f=fire(f,Hm,t-x,51+i)
    L_['e1'].draw(f,540,1250,t,0.25,tout=1.42); L_['e2'].draw(f,540,1345,t,0.55,tout=1.42)
    if 1.5<=t<3.05:
        j=sum(1 for x in SHE if t>=x)-1; a=t-SHE[j]; k=eout(a/0.16)
        putc(f,BANG,540,1370,min(1,a/0.05)*(1-ease((t-2.95)/0.1)),scale=lerp(1.6,1.0,k)*(1+0.10*j))
    L_['e3'].draw(f,540,1250,t,3.08); L_['e4'].draw(f,540,1345,t,3.3)
    f=shake(f,shakeamp(t,SHE),n)
    return finish(f,n,flash=sum(0.55*math.exp(-(t-x)*13) for x in SHE if t>=x))
def sF(t,n):
    f=bg(True); sw=2.45; g=eback((t-sw)/0.45) if t>sw else 0
    sc=lerp(0.36,0.80,g); cy=lerp(640,690,g)+12*math.sin(t*1.8)
    f,Hm=place(f,520,cy,sc,-4+3*math.sin(t*1.2)+lerp(0,-360,eout((t-sw)/0.6)) if t>sw else -4+3*math.sin(t*1.2),16*math.sin(t*1.3),0,glow=0.18,sweep=lerp(-300,2300,ease((t-sw-0.3)/0.9)))
    y1,y2=1250,1445
    if t<sw+0.02:
        L_['f1'].draw(f,540,y1,t,0.2,tout=sw-0.12); L_['f2'].draw(f,540,y2,t,0.55,tout=sw-0.12)
        k=eout((t-1.75)/0.3)
        if k>0 and t<sw-0.1: cv2.line(f,(int(540-L_['f1'].w/2-20),y1+int(L_['f1'].h*0.58)),(int(540-L_['f1'].w/2-20+(L_['f1'].w+40)*k),y1+int(L_['f1'].h*0.52)),(245,245,245),9,cv2.LINE_AA)
    if t>=sw:
        k=eout((t-sw)/0.28); w=L_['f3'].w+70; h=L_['f3'].h+70; x0=540-w/2
        ov=f.copy(); cv2.rectangle(ov,(int(x0),int(y1-28)),(int(x0+w*k),int(y1-28+h)),(245,245,245),-1); f=cv2.addWeighted(ov,1,f,0,0)
        L_['f3'].draw(f,540,y1+4,t,sw+0.08); L_['f4'].draw(f,540,y2+62,t,sw+0.4)
        f=glint(f,(x0+w,y1-28),math.exp(-((t-sw-0.5)/0.2)**2),130)
    f=shake(f,12*math.exp(-(t-sw)*10) if t>=sw else 0,n)
    return finish(f,n,flash=0.4*math.exp(-(t-sw)*13) if t>=sw else 0)
def sG(t,n):
    f=bg(False); e=eback(t/0.8); click=3.6; ck=math.exp(-((t-click)/0.09)**2) ; sp=eout((t-click-0.1)/0.9) if t>click+0.1 else 0
    f,Hm=place(f,505,lerp(300,720,e)+14*math.sin(t*1.7),0.78*(1+0.04*math.sin(t*1.1)),-5+3*math.sin(t*1.25)-360*sp,15*math.sin(t*1.15),5*math.sin(t*0.8),sweep=lerp(-300,2300,ease((t-1.0)/1.0)) if t<3 else lerp(-300,2300,ease((t-4.4)/1.0)),sweep_s=0.35,shadow=0.45*min(1,t/0.6),shadow_y=1085)
    L_['g1'].draw(f,540,1200,t,0.55); L_['g2'].draw(f,540,1372,t,0.95)
    k=eback((t-1.7)/0.4)
    if t>1.7:
        if t>click:
            a=t-click; rr=int(lerp(80,330,eout(a/0.6))); ov=f.copy(); cv2.ellipse(ov,(540,1590),(rr+140,rr//2+40),0,0,360,(17,17,17),3,cv2.LINE_AA); f=cv2.addWeighted(ov,max(0,0.6*(1-a/0.6)),f,1-max(0,0.6*(1-a/0.6)),0)
        putc(f,PILL,540,1590,min(1,(t-1.7)/0.15),scale=max(0.05,k*(1-0.08*ck)*(1+0.02*math.sin(t*5))))
    if t>2.5:
        u=eout((t-2.5)/0.85); x=lerp(1150,650,u); y=lerp(1900,1608,u)
        f=cursor(f,x,y,1.25*(1-0.14*ck))
    return finish(f,n,fade=1-ease((t-6.1)/0.4))
SC=[(3.4,sA,True),(3.4,sB,False),(1.6,sC,True),(2.2,sD1,True),(2.2,sD2,False),(2.2,sD3,False),(4.0,sE,True),(4.5,sF,True),(6.5,sG,False)]
IR=0.42
def frame(i,t,n):
    dur,fn,dark=SC[i]; f=fn(t,n)
    if i>0 and SC[i-1][2]!=dark and t<IR:
        global _prev
        if _prev is None: _prev=SC[i-1][1](SC[i-1][0]-1/FPS,n-1)
        f=iris(_prev,f,t/IR)
    return f
_prev=None
if __name__=='__main__':
    which=int(sys.argv[1]); T0=sum(s[0] for s in SC[:which]); dur=SC[which][0]; nf=round(dur*FPS); n0=round(T0*FPS)
    if len(sys.argv)>2:
        for ts in sys.argv[2:]:
            t=float(ts); cv2.imwrite(f'frames/r{which}_{ts}.jpg',frame(which,t,n0+int(t*FPS)),[cv2.IMWRITE_JPEG_QUALITY,90])
        sys.exit()
    tmp=f'out2/s{which}.tmp.mp4'
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-video_track_timescale','15360',tmp],stdin=subprocess.PIPE)
    for k in range(nf): p.stdin.write(frame(which,k/FPS,n0+k).tobytes())
    p.stdin.close()
    if p.wait()==0: os.rename(tmp,f'out2/s{which}.mp4')
