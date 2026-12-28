import cv2,json,numpy as np
a=cv2.imread('logo/duet.png'); a=cv2.resize(a,(1536,1536),interpolation=cv2.INTER_CUBIC); a=cv2.GaussianBlur(a,(0,0),3).astype(int); mx=a.max(2)
sq=((mx<105)*255).astype(np.uint8); or_=(((a[...,2]-a[...,0]>60)&(mx>105))*255).astype(np.uint8)
or_=cv2.morphologyEx(or_,cv2.MORPH_OPEN,np.ones((15,15),np.uint8)); bl=cv2.morphologyEx(cv2.copyMakeBorder(or_,200,200,200,200,cv2.BORDER_CONSTANT),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(181,181)))[200:-200,200:-200]
f=lambda c:[[round((x-768)/1536,4),round((768-y)/1536,4)] for x,y in cv2.approxPolyDP(c,1.5,True)[:,0].astype(float)]
b=max(cv2.findContours(bl,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=cv2.contourArea); s=[f(c) for c in cv2.findContours(sq,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)[0] if cv2.contourArea(c)>900]
print(json.dumps([f(b),s]))