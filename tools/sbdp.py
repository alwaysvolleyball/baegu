import subprocess,numpy as np,cv2,sys
sys.path.insert(0,'/home/user/work/code')
V="/mnt/project-files/Fleetwood vs Salish.mp4";X0,Y0,WW,HH=100,150,500,260;FPS=2
full=cv2.imread('full300.png');T=cv2.cvtColor(full[239:307,232:322],cv2.COLOR_BGR2GRAY)
p=subprocess.Popen(['ffmpeg','-v','error','-i',V,'-t','1360','-vf',f'fps={FPS},crop={WW}:{HH}:{X0}:{Y0}','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
C=[];M=[]
while True:
    b=p.stdout.read(WW*HH*3)
    if len(b)<WW*HH*3:break
    im=np.frombuffer(b,np.uint8).reshape(HH,WW,3);g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
    _,mx,_,(x,y)=cv2.minMaxLoc(cv2.matchTemplate(g,T,cv2.TM_CCOEFF_NORMED))
    c=im[max(0,y+15):y+60,max(0,x-4):x+96];c=cv2.resize(c,(100,45))
    C.append(c[:,:,2].astype(np.float32)-c[:,:,1].astype(np.float32));M.append(mx)
np.save('sb2.npy',np.array(C));np.save('sb2m.npy',np.array(M));print(len(C))
