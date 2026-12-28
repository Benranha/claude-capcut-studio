import cv2, numpy as np, sys
import gun, grip
def gray(g):
    y=cv2.cvtColor(g[...,:3],cv2.COLOR_BGR2GRAY); return np.dstack([y,y,y,g[...,3]])
def build(dx=450,dy=-70,ang=0,sc=1.0,fa=10,fc=1,x0=250,x1=400,gl=-215,gw=90,save=None):
    A=gun.cut(fa).copy(); C=grip.cutc(fc).copy(); CAN=gun.CAN
    # undo nothing: re-fade A earlier/later
    xs=np.arange(CAN,dtype=np.float32)-CAN/2
    # grip: tighter left fade
    r=np.clip((xs-gl)/gw,0,1); r=r*r*(3-2*r)
    C[...,3]=(C[...,3].astype(np.float32)*r[None,:]).astype(np.uint8)
    ra=np.clip((x1-xs)/(x1-x0),0,1); ra=ra*ra*(3-2*ra)
    A[...,3]=(A[...,3].astype(np.float32)*ra[None,:]).astype(np.uint8)
    M=cv2.getRotationMatrix2D((CAN/2,CAN/2),ang,sc); M[0,2]+=dx; M[1,2]+=dy
    BIG=1900; off=(BIG-CAN)//2
    Ab=np.zeros((BIG,BIG,4),np.uint8); Ab[off:off+CAN,off:off+CAN]=A
    M2=M.copy(); M2[0,2]+=off*(1-M[0,0])-off*M[0,1]+0; 
    Cb=np.zeros((BIG,BIG,4),np.uint8); Cb[off:off+CAN,off:off+CAN]=C
    Mb=cv2.getRotationMatrix2D((BIG/2,BIG/2),ang,sc); Mb[0,2]+=dx; Mb[1,2]+=dy
    Cw=cv2.warpAffine(Cb,Mb,(BIG,BIG),flags=cv2.INTER_LINEAR)
    Ab=gray(Ab); Cw=gray(Cw)
    ac=Cw[...,3:4].astype(np.float32)/255; aa=Ab[...,3:4].astype(np.float32)/255
    col=Cw[...,:3]*ac+Ab[...,:3]*(1-ac)
    al=ac+aa*(1-ac)
    # un-premultiply-ish: colour where alpha>0
    out=np.dstack([np.clip(col/np.maximum(al,1e-3),0,255),al*255]).astype(np.uint8)
    if save:
        for name,bg in (('d',(18,18,18)),('l',(240,240,240))):
            a=out[...,3:4]/255.0; c=(out[...,:3]*a+np.array(bg)*(1-a)).astype(np.uint8)
            cv2.imwrite(f'frames/hero_{name}.jpg',cv2.resize(c[450:1500,250:1850],(960,630)))
    return out
if __name__=='__main__':
    kw=dict(a.split('=') for a in sys.argv[1:]); kw={k:float(v) if k not in('fa','fc') else int(v) for k,v in kw.items()}
    o=build(save=True,**kw); np.save('hero.npy',o)
