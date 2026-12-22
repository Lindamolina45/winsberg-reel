import sys,subprocess,numpy as np,cv2
from multiprocessing import Pool
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
W,H,FPS=1080,1920,60; OFF=3.55
raw=np.memmap("src.raw",np.uint8,"r"); SRC=raw.reshape(-1,832,464,3)
def imread(p,f=1): return cv2.imdecode(np.fromfile(p,np.uint8),f)
PH=imread("../assets/photo.jpg")
BEATS=[b-OFF for b in [3.55,4.11,4.67,5.15,5.62,6.08,6.55,7.01,7.48,7.92,8.38,8.85,9.31,9.78,10.24,10.7,11.17,11.61,12.07,12.54,13.0,13.47,13.93,14.4,14.86,15.33,15.77,16.23,16.7,17.16,17.62,18.09,18.55,18.99,19.46,19.92,20.39,20.85,21.32,21.78]]
DUR=21.2
F={'s':'georgiai.ttf','B':'seguibl.ttf','A':'seguibl.ttf'}
AMB=(255,34,34); WHT=(255,255,255)
# start,end,kind,params,sky-text bottom y, lines(style,text,delay,maxsize), ground lines
# captions: start,end,sky bottom y,sky lines,ground lines
S=[
(0,2.0,870,[('s','starting off',.1,104),('B','CHRISTMAS',.1,230),('B','WEEK',.56,330)],[]),
(2.1,4.35,705,[('s','on site at',0,104),('B','WINSBERG',.1,230)],[('s','Boynton Beach, Florida',.46,88)]),
(4.37,6.67,690,[('s','this week:',0,104),('B','FOOTERS',.1,240)],[]),
(6.69,8.97,690,[('A','1ST LIFT',0,220),('B','VERTICALS',.3,230)],[]),
(8.99,12.2,610,[('s','and starting',0,104),('A','LEVEL 2',.1,250),('B','DECKING',.46,250)],[]),
(12.22,16.4,545,[('s','the work keeps',0,112),('B','RISING',.3,250)],[]),
]
def line_img(st,txt,mx):
    size=mx
    while True:
        f=ImageFont.truetype("C:/Windows/Fonts/"+F[st],size); l,t,r,b=f.getbbox(txt)
        if r-l<=930: break
        size-=4
    p=60; im=Image.new("L",(r-l+2*p,b-t+2*p)); ImageDraw.Draw(im).text((p-l,p-t),txt,font=f,fill=255)
    return np.asarray(im,np.float32)/255,(AMB if st=='A' else WHT),b-t
def prep(lines,bottom,gap=34):
    out=[];y=bottom
    for st,txt,d,mx in reversed(lines):
        a,c,h=line_img(st,txt,mx); out.append((a,np.float32(c[::-1]),y-h/2,d)); y-=h+gap
    return out[::-1]
SKY=[prep(s[3],s[2]) for s in S]; GND=[prep(s[4],1500) for s in S]
lg=imread("../assets/logo.png",-1)[:,:,3].astype(np.float32)/255
lg=cv2.resize(lg,(600,int(600*lg.shape[0]/lg.shape[1])),interpolation=cv2.INTER_AREA)
END=[(np.pad(lg,40),np.float32([255]*3),510,.0)]+prep([('s','Happy holidays',.93,130)],925)+prep([('s','from the jobsite',1.4,84)],1035)
rng=np.random.default_rng(4); N=150
SN=np.c_[rng.uniform(0,W,N),rng.uniform(0,H,N),rng.uniform(.3,1,N),rng.uniform(0,6.3,N)]
def place(a,cy,sc,dy):
    M=np.float32([[sc,0,W/2-sc*a.shape[1]/2],[0,sc,cy+dy-sc*a.shape[0]/2]])
    return cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR)
yy=np.linspace(0,1,H,dtype=np.float32)[:,None]
xx=np.linspace(-1,1,W,dtype=np.float32)[None]
SH=(1-.42*np.clip((.56-yy)/.3,0,1)-.35*np.clip((yy-.68)/.32,0,1))*(1-.2*xx**2)
def sm(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def cover(im,bx,by,sc):
    M=np.float32([[sc,0,W/2-sc*bx],[0,sc,H/2-sc*by]])
    return cv2.warpAffine(np.ascontiguousarray(im),M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
def photo(bx,z): return cover(PH,bx,384,H/768*z)
T0,T1=1.65,2.45; E0,E1=16.3,17.3
def frame(i):
    t=i/FPS; g=0
    v=sm((t-T0)/(T1-T0))*(1-sm((t-E0)/(E1-E0)))
    if v>0: g=g+v*cover(SRC[min(len(SRC)-1,max(0,i-int(T0*FPS)))],232,416,W/464*1.002)
    if t<T1: g=g+(1-v)*photo(545,1.0+.03*t)
    e=sm((t-E0)/(E1-E0))
    if t>E0: g=g+(1-v)*photo(400+55*sm((t-E0)/(DUR-E0+1.5)),1.03)
    g+=.55*(g-cv2.GaussianBlur(g,(0,0),2.2))
    g=np.clip(g,0,255)/255; l=g.mean(2,keepdims=True); g=np.clip(l+(g-l)*1.4,0,1)
    g=g*g*(3-2*g)*.55+g*.45
    g+=(1-l)*np.float32([.035,.012,-.02])+l*np.float32([-.03,0,.025]); g*=1-.45*e
    g=np.clip(g*SH[:,:,None],0,1)*255
    sa=max(1-sm((t-T0)/(T1-T0)),e)
    if sa>0:
        sn=np.zeros((H,W),np.float32)
        for x,y,z,ph in SN:
            cv2.circle(sn,(int(16*((x+30*np.sin(t*1.3+ph))%W)),int(16*((y+t*(130+230*z))%H))),int(16*(2+5*z)),float(.35+.5*z),-1,cv2.LINE_AA,4)
        g+=(255-g)*cv2.GaussianBlur(sn,(0,0),1.6)[:,:,None]*.8*sa
    def put(items,st,en):
        for a,c,cy,d in items:
            al=sm((t-st-d)/.4)*(1-sm((t-en+.3)/.3))
            if al<=0: continue
            m=place(a,cy,1,28*(1-sm((t-st-d)/.5)))*al
            hh=a.shape[0]//2+80; y0,y1=max(0,int(cy-hh)),min(H,int(cy+hh)); m=m[y0:y1]
            sh=cv2.GaussianBlur(cv2.warpAffine(m,np.float32([[1,0,0],[0,1,8]]),(W,y1-y0)),(0,0),14)*.6
            r=g[y0:y1]; r*=(1-sh)[:,:,None]; r+=(c-r)*m[:,:,None]
    for k,q in enumerate(S):
        if q[0]<=t<q[1]: put(SKY[k],q[0],q[1]); put(GND[k],q[0],q[1])
    if t>=17.0: put(END,17.0,DUR+9)
    if t>DUR-.7: g*=max(0,(DUR-t)/.7)
    g+=np.random.default_rng(i).normal(0,1.2,(H//2,W//2,1)).astype(np.float32).repeat(2,0).repeat(2,1)
    return np.clip(g,0,255).astype(np.uint8)
if __name__=="__main__":
    if sys.argv[1]=="still":
        ts=[float(x) for x in sys.argv[2:]]
        with Pool(5) as p: fr=p.map(frame,[int(t*FPS) for t in ts])
        r=[cv2.resize(f,(450,800),interpolation=cv2.INTER_AREA) for f in fr]; n=(len(r)+1)//2
        r+=[r[0]*0]*(2*n-len(r)); cv2.imwrite("st.png",np.vstack([np.hstack(r[:n]),np.hstack(r[n:])]))
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3])
        ff=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-threads","6","-preset","veryfast","-crf","20","-maxrate","18M","-bufsize","27M","-pix_fmt","yuv420p",sys.argv[4]],stdin=subprocess.PIPE)
        with Pool(6) as p:
            from collections import deque
            q=deque(); n=a
            while n<b or q:
                while n<b and len(q)<10: q.append(p.apply_async(frame,(n,))); n+=1
                ff.stdin.write(q.popleft().get().tobytes())
        ff.stdin.close(); print("rc",ff.wait())
