import sys,os; sys.path.insert(0,os.getcwd())
import reel3 as R; from reel3 import *
# caption 1 removed (cover replaces it); Winsberg waits until cover has dissolved
R.S[0]=(-1,-1)+R.S[0][2:]; R.S[1]=(2.4,)+R.S[1][1:]
R.SN=R.SN[:0]
src=open("cover.py").read(); pre=src[src.index("im=cv2"):src.index("r=np.random")]
exec(pre); BG=g.copy()
exec(src[src.index("lw=250"):src.index("for a,c,cy,_")])
A=np.zeros((H,W,1),np.float32); SHD=A.copy(); C=np.zeros((H,W,3),np.float32)
for a,c,cy,_ in items:
    m=place(a,cy,1,0)[:,:,None]; SHD=np.maximum(SHD,cv2.GaussianBlur(np.roll(m[:,:,0],10,0),(0,0),16)[:,:,None]*.75); A=np.maximum(A,m); C=np.where(m>0,c,C)
rr=np.random.default_rng(9); FL=[(rr.uniform(0,W),rr.uniform(0,H),rr.uniform(.3,1),rr.uniform(0,6.3)) for _ in range(130)]
def fr(i):
    t=i/FPS; v=sm((t-T0)/(T1-T0))
    if v>=1: return R.frame(i)
    b=BG.copy(); sn=np.zeros((H,W),np.float32)
    for x,y,z,p in FL:
        cv2.circle(sn,(int(16*((x+30*np.sin(t*1.3+p))%W)),int(16*((y+t*(130+230*z))%H))),int(16*(2+5*z)),float(.35+.5*z),-1,cv2.LINE_AA,4)
    b+=(255-b)*cv2.GaussianBlur(sn,(0,0),1.6)[:,:,None]*.75
    b*=1-SHD; b+=(C-b)*A
    z=1+.012*t; b=cv2.warpAffine(b,np.float32([[z,0,W/2*(1-z)],[0,z,H/2*(1-z)]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    if v>0:
        o=R.T0,R.T1; n=R.frame_video(i); b=b*(1-v)+n*v
    return np.clip(b,0,255).astype(np.uint8)
def frame_video(i):
    x=cover(SRC[max(0,i-int(T0*FPS))],232,416,W/464*1.002); x+=.55*(x-cv2.GaussianBlur(x,(0,0),2.2))
    x=np.clip(x,0,255)/255; l=x.mean(2,keepdims=True); x=np.clip(l+(x-l)*1.4,0,1); x=x*x*(3-2*x)*.55+x*.45
    x+=(1-l)*np.float32([.035,.012,-.02])+l*np.float32([-.03,0,.025]); return np.clip(x*SH[:,:,None],0,1)*255
R.frame_video=frame_video
if __name__=="__main__":
    from collections import deque
    ff=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","60","-i","-","-threads","6","-c:v","libx264","-preset","veryfast","-crf","18","-maxrate","18M","-bufsize","27M","-pix_fmt","yuv420p","intro.mp4"],stdin=subprocess.PIPE)
    with Pool(6) as p:
        q=deque(); n=0
        while n<250 or q:
            while n<250 and len(q)<10: q.append(p.apply_async(fr,(n,))); n+=1
            ff.stdin.write(q.popleft().get().tobytes())
    ff.stdin.close(); print("rc",ff.wait())
