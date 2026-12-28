import cv2, numpy as np
from functools import lru_cache
CAN=1500
def cutc(i):
    img=cv2.imread(f'fc/{i:03d}.jpg'); m=cv2.imread(f'mc/{i:03d}.png',0); H,W=m.shape
    b=(m>170).astype(np.uint8)
    ycc=cv2.cvtColor(img,cv2.COLOR_BGR2YCrCb); L=ycc[...,0]; cr=ycc[...,1].astype(np.int16)-128; cb=ycc[...,2].astype(np.int16)-128
    skin=((cr>9)&(cb<-3)&(L>70)).astype(np.uint8); skin=cv2.morphologyEx(skin,cv2.MORPH_OPEN,np.ones((7,7),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(skin); sk=np.zeros_like(skin)
    for j in range(1,n):
        if st[j,4]>2500: sk[lab==j]=1
    b[cv2.dilate(sk,np.ones((9,9),np.uint8))>0]=0
    n,lab,st,_=cv2.connectedComponentsWithStats(b); b=(lab==1+int(np.argmax(st[1:,4]))).astype(np.uint8)
    d=((b>0)&(L<95)).astype(np.uint8); d=cv2.morphologyEx(d,cv2.MORPH_OPEN,np.ones((15,15),np.uint8))
    n,lab,st,cen=cv2.connectedComponentsWithStats(d); k=1+int(np.argmax(st[1:,4])); gx,gy=cen[k]
    a=cv2.GaussianBlur(cv2.erode(b*255,np.ones((3,3),np.uint8)),(0,0),1.6)
    v=L[b>0]; lo,hi=np.percentile(v,1.0),np.percentile(v,99.5)
    lut=np.clip((np.arange(256)-lo)/(hi-lo),0,1)**0.9*255
    f=img.astype(np.float32)*(lut[L]/np.maximum(L,1)).astype(np.float32)[...,None]
    g=f.mean(2,keepdims=True); f=np.clip((g+(f-g)*0.5)*np.array([1.04,1.0,0.97],np.float32),0,255).astype(np.uint8)
    out=cv2.warpAffine(np.dstack([f,a]),np.float32([[1,0,CAN/2-gx],[0,1,CAN/2-gy]]),(CAN,CAN))
    xs=np.arange(CAN,dtype=np.float32)-CAN/2; r=np.clip((xs+330)/170.0,0,1); r=r*r*(3-2*r)
    out[...,3]=(out[...,3].astype(np.float32)*r[None,:]).astype(np.uint8); return out
@lru_cache(4)
def grip(i): return cutc(i)
if __name__=='__main__':
    t=[]
    for i in (1,12,24,34,40):
        g=cutc(i); al=g[...,3:4]/255.0
        t.append(cv2.resize((g[...,:3]*al+np.array([60,20,90])*(1-al)).astype(np.uint8)[350:1150,250:1250],(400,320)))
    cv2.imwrite('frames/grip.jpg',np.hstack(t))
