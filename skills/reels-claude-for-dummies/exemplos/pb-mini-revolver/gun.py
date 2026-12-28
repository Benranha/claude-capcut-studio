import cv2, numpy as np
from functools import lru_cache
CAN=1500
LASTH=None
def cut(i):
    img=cv2.imread(f'fa/{i:03d}.jpg'); m=cv2.imread(f'ma/{i:03d}.png',0)
    H,W=m.shape
    b=(m>170).astype(np.uint8)
    ycc=cv2.cvtColor(img,cv2.COLOR_BGR2YCrCb); cr=ycc[...,1].astype(np.int16)-128; cb=ycc[...,2].astype(np.int16)-128
    L=ycc[...,0]
    skin=((cr>9)&(cb<-3)&(L>70)).astype(np.uint8)
    skin=cv2.morphologyEx(skin,cv2.MORPH_OPEN,np.ones((7,7),np.uint8))
    n,lab,st,cen=cv2.connectedComponentsWithStats(skin)
    sk=np.zeros_like(skin)
    for j in range(1,n):
        if st[j,4]>2500: sk[lab==j]=1
    sk=cv2.dilate(sk,np.ones((9,9),np.uint8))
    b[sk>0]=0
    n,lab,st,cen=cv2.connectedComponentsWithStats(b); k=1+int(np.argmax(st[1:,4])); b=(lab==k).astype(np.uint8)
    M=cv2.moments(b); gx,gy=M['m10']/M['m00'],M['m01']/M['m00']
    # fill every hole first
    inv=1-b; n2,lab2,st2,_=cv2.connectedComponentsWithStats(inv)
    for j in range(1,n2):
        x,y,w,h,a=st2[j]
        if x>0 and y>0 and x+w<W and y+h<H: b[lab2==j]=1
        elif a<4000: b[lab2==j]=1
    # trigger-guard hole: dark, smooth background seen through the guard
    Lb=cv2.GaussianBlur(L,(0,0),3).astype(np.float32)
    gxx=cv2.Sobel(Lb,cv2.CV_32F,1,0); gyy=cv2.Sobel(Lb,cv2.CV_32F,0,1)
    grad=cv2.GaussianBlur(cv2.magnitude(gxx,gyy),(0,0),4)
    thr=max(125,0.74*float(np.median(L[b>0])))
    cand=((b>0)&(Lb<thr)&(grad<8)).astype(np.uint8)
    cand=cv2.morphologyEx(cand,cv2.MORPH_OPEN,np.ones((9,9),np.uint8))
    n3,lab3,st3,cen3=cv2.connectedComponentsWithStats(cand)
    best=None
    for j in range(1,n3):
        x,y,w,h,a=st3[j]; cx,cy=cen3[j]
        if a>5000 and cy>gy+20 and -60<cx-gx<330 and w<420 and h<420:
            if best is None or a>st3[best,4]: best=j
    hole=np.zeros_like(b)
    global LASTH
    if best is None and LASTH is not None:
        hh=cv2.warpAffine(LASTH,np.float32([[1,0,gx-CAN/2],[0,1,gy-CAN/2]]),(W,H)); b[hh>0]=0; print('fallback',i)
    if best is not None:
        hole=(lab3==best).astype(np.uint8)
        hole=cv2.dilate(hole,np.ones((13,13),np.uint8))
        b[hole>0]=0
        LASTH=cv2.warpAffine(hole,np.float32([[1,0,CAN/2-gx],[0,1,CAN/2-gy]]),(CAN,CAN))
    a=cv2.erode(b*255,np.ones((3,3),np.uint8))
    a=cv2.GaussianBlur(a,(0,0),1.6)
    # fade where the grip leaves the source frame / hand
    # levels inside the mask
    v=L[b>0]; lo,hi=np.percentile(v,1.5),np.percentile(v,99.5)
    lut=np.clip((np.arange(256)-lo)/(hi-lo),0,1)
    lut=(lut**1.08*255); 
    f=img.astype(np.float32)
    sc=(lut[L]/np.maximum(L,1)).astype(np.float32)
    f=np.clip(f*sc[...,None],0,255)
    # desaturate slightly, cool chrome
    g=f.mean(2,keepdims=True); f=g+(f-g)*0.55
    f*=np.array([1.04,1.0,0.97],np.float32)
    f=np.clip(f,0,255).astype(np.uint8)
    out=np.zeros((CAN,CAN,4),np.uint8)
    T=np.float32([[1,0,CAN/2-gx],[0,1,CAN/2-gy]])
    rgba=np.dstack([f,a])
    out=cv2.warpAffine(rgba,T,(CAN,CAN),flags=cv2.INTER_LINEAR)
    xs=np.arange(CAN,dtype=np.float32)-CAN/2
    r=np.clip((455-xs)/150.0,0,1); r=r*r*(3-2*r)
    out[...,3]=(out[...,3].astype(np.float32)*r[None,:]).astype(np.uint8)
    return out
@lru_cache(4)
def gun(i): return cut(i)
if __name__=='__main__':
    import sys,os
    ids=[int(x) for x in sys.argv[1:]]
    tiles=[]
    for i in ids:
        if not os.path.exists(f'ma/{i:03d}.png'): continue
        g=cut(i); bg=np.full((CAN,CAN,3),(60,20,90),np.float32)
        al=g[...,3:4].astype(np.float32)/255
        c=(g[...,:3]*al+bg*(1-al)).astype(np.uint8)[250:1250,150:1500]
        cv2.putText(c,str(i),(30,80),cv2.FONT_HERSHEY_SIMPLEX,2,(255,255,255),4)
        tiles.append(cv2.resize(c,(675,500)))
    while len(tiles)%3: tiles.append(np.zeros_like(tiles[0]))
    rows=[np.hstack(tiles[k:k+3]) for k in range(0,len(tiles),3)]
    cv2.imwrite('frames/guns.jpg',np.vstack(rows))
