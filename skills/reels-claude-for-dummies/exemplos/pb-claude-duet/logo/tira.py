import cv2,json,numpy as np
a=cv2.imread('logo/app.png'); m=(cv2.GaussianBlur(a[...,0],(0,0),1.2)>165).astype(np.uint8)*255; m[:150]=0; m[870:]=0; m[:,:150]=0; m[:,870:]=0
c=max(cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=cv2.contourArea); c=cv2.approxPolyDP(c,1.6,True)[:,0].astype(float); mn,mx=c.min(0),c.max(0); c=(c-(mn+mx)/2)/(mx-mn).max(); c[:,1]*=-1
print(json.dumps([[round(x,4),round(y,4)] for x,y in c]))