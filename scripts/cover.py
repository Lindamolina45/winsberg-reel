import sys,os; sys.path.insert(0,os.getcwd())
from reel3 import *
im=cv2.fastNlMeansDenoisingColored(PH,None,3,3,5,15)
s=H/768; g=cv2.warpAffine(im,np.float32([[s,0,W/2-s*545],[0,s,0]]),(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
g+=.9*(g-cv2.GaussianBlur(g,(0,0),2.6)); g=np.clip(g,0,255)/255
l=g.mean(2,keepdims=True); g=np.clip(l+(g-l)*1.5,0,1); g=g*g*(3-2*g)*.65+g*.35
g+=(1-l)*np.float32([.035,.012,-.02])+l*np.float32([-.03,0,.025]); g=np.clip(g*SH[:,:,None]*1.05,0,1)*255
r=np.random.default_rng(9); sn=np.zeros((H,W),np.float32)
for _ in range(130):
    z=r.uniform(.3,1); cv2.circle(sn,(int(r.uniform(0,W)),int(r.uniform(0,H))),int(2+5*z),float(.35+.5*z),-1,cv2.LINE_AA)
g+=(255-g)*cv2.GaussianBlur(sn,(0,0),1.6)[:,:,None]*.75
lw=250; lo=np.pad(cv2.resize(lg,(lw,int(lw*lg.shape[0]/lg.shape[1])),interpolation=cv2.INTER_AREA),30)
items=[(lo,np.float32([255]*3),375,0)]+prep([('A','CHRISTMAS',0,240),('B','WEEK',0,330)],875,30)+prep([('s','Winsberg, Boynton Beach',0,92)],1645)
for a,c,cy,_ in items:
    m=place(a,cy,1,0); sh=cv2.GaussianBlur(np.roll(m,10,0),(0,0),16)*.75
    g*=(1-sh)[:,:,None]; g+=(c-g)*m[:,:,None]
g=np.clip(g+r.normal(0,1.2,(H,W,1)),0,255).astype(np.uint8)
cv2.imwrite("cover.png",g)
c=np.full((H,1080+40+1080,3),60,np.uint8); c[:,:W]=g; c[240:1680,W+40:]=g[240:1680]
cv2.imwrite("cov_check.png",cv2.resize(c,None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA))
