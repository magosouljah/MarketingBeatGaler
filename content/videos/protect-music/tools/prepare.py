#!/usr/bin/env python3
"""Deja project/assets listo para B-C1-Hx:  python3 tools/prepare.py
- frames de la grabacion de FL (inputs/beat_nuevo.mp4) desde FL0, cortes de locucion segun content/assets/voiceovers/B/CUTS.md
- iconos recortados de las capturas del propietario en inputs/ (apple-macbook.png, apple-folder.jpg, apple-locks.jpg)
- fuentes, portadas e iconos compartidos con los otros videos."""
import shutil, subprocess, urllib.request
from pathlib import Path
import cv2, numpy as np
HERE=Path(__file__).resolve().parent.parent; REPO=HERE.parents[2]; A=HERE/"project/assets"; IN=HERE/"inputs"; V=REPO/"content/videos"; VO=REPO/"content/assets/voiceovers/B"
FL0=9.80   # segundo de beat_nuevo.mp4 donde arranca el video: el kick de 10.748 cae en 0.948 ("died")
for d in "fl fonts gcovers icons sfx covers".split(): (A/d).mkdir(parents=True,exist_ok=True)
run=lambda *a: subprocess.run(["ffmpeg","-v","error","-y",*map(str,a)],check=True)
run("-ss",FL0,"-t",1.2,"-i",IN/"beat_nuevo.mp4","-vf","fps=30","-q:v",2,A/"fl/%04d.jpg")
for name,src,a,d in (("B-H1","B-hooks.mp3",0,3.805),("B-H2","B-hooks.mp3",4.119,3.782),("B-H3","B-hooks.mp3",8.136,5.337),("B-C1","B-C1-C2.mp3",0,8.842),("B-CTA","B-C3-CTA.mp3",15.389,3.220)):
    run("-ss",a,"-t",d,"-i",VO/src,"-ar",48000,IN/f"{name}.wav")
for src,dst in ((V/"wheel/lab-v2/hyperframes/assets/fonts","fonts"),(V/"placements/project/assets/fonts","fonts"),(V/"placements/project/assets/icons","icons"),(V/"placements/project/assets/sfx","sfx"),(V/"wheel/lab-v2/hyperframes/assets/covers","covers")):
    for f in src.iterdir(): shutil.copy(f,A/dst/f.name)
shutil.copy(V/"add-finder/project/assets/fonts/InterDisplay-Black.otf",A/"fonts")
for f in (REPO/"content/assets/covers").glob("cover-0*.jpg"): shutil.copy(f,A/"gcovers"/f.name)
# ---- iconos: recortes de las capturas que mando el propietario (MacBook de developer.apple.com/macos, carpeta de Archivos, candados emoji)
AP=A/"apple"; AP.mkdir(exist_ok=True)
def cut(img,thr=34,holes=False):
    """Quita el fondo negro: relleno desde los bordes; con holes=True tambien los huecos negros encerrados (interior del arco)."""
    g=img.max(axis=2); h,w=g.shape; ff=(g<thr).astype(np.uint8); m=np.zeros((h+2,w+2),np.uint8)
    for x,y in [(0,0),(w-1,0),(0,h-1),(w-1,h-1),(w//2,0),(w//2,h-1),(0,h//2),(w-1,h//2)]:
        if ff[y,x]==1: cv2.floodFill(ff,m,(x,y),2)
    if holes:
        n,lab,st,_=cv2.connectedComponentsWithStats((ff==1).astype(np.uint8))
        for i in range(1,n):
            if st[i,cv2.CC_STAT_AREA]>400: ff[lab==i]=2
    al=cv2.GaussianBlur(np.where(ff==2,0,255).astype(np.uint8),(0,0),.8); ys,xs=np.where(al>40)
    return np.dstack([img,al])[max(0,ys.min()-4):ys.max()+5,max(0,xs.min()-4):xs.max()+5]
mac=cut(cv2.imread(str(IN/"apple-macbook.png"))[1040:1740,30:1150]); cv2.imwrite(str(AP/"macbook.png"),mac)
f=cv2.imread(str(IN/"apple-folder.jpg"))[90:320,70:350]; fc=cut(f,40)       # solo la carpeta; el nombre se escribe en el video
pb=HERE/"out/_sr/EDSR_x4.pb"; pb.parent.mkdir(parents=True,exist_ok=True)
if not pb.exists(): urllib.request.urlretrieve("https://raw.githubusercontent.com/Saafke/EDSR_Tensorflow/master/models/EDSR_x4.pb",pb)
sr=cv2.dnn_superres.DnnSuperResImpl_create(); sr.readModel(str(pb)); sr.setModel("edsr",4)   # opencv-contrib-python-headless 4.x
rgb=cv2.inpaint(fc[:,:,:3].copy(),((fc[:,:,3]<=8)*255).astype(np.uint8),4,cv2.INPAINT_TELEA)
fa=cv2.GaussianBlur(cv2.erode(sr.upsample(cv2.cvtColor(fc[:,:,3],cv2.COLOR_GRAY2BGR))[:,:,0],np.ones((13,13),np.uint8)),(0,0),1.6)   # se come el borde oscuro del fondo negro
cv2.imwrite(str(AP/"folder.png"),np.dstack([sr.upsample(rgb),fa]))
# candados a tamano real (el propietario pidio no ampliarlos): misma caja para los dos, alineada por el cuerpo amarillo
lk=cv2.imread(str(IN/"apple-locks.jpg")); b_,g_,r_=[lk[:,:,i].astype(int) for i in range(3)]; yel=((r_>120)&(g_>110)&(b_<110)).astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(yel); big=sorted(range(1,n),key=lambda i:-st[i,cv2.CC_STAT_AREA])[:2]; big.sort(key=lambda i:st[i,cv2.CC_STAT_LEFT])
for name,i in zip(("lock-open","lock-closed"),big):
    x,y,w,h=st[i,:4]; box=lk[y+h-330:y+h+14,x-34:x+w+34]
    full=np.dstack([box,np.zeros(box.shape[:2],np.uint8)]); g=box.max(axis=2); ff=(g<26).astype(np.uint8); m=np.zeros((g.shape[0]+2,g.shape[1]+2),np.uint8)
    for sx,sy in [(0,0),(g.shape[1]-1,0),(0,g.shape[0]-1),(g.shape[1]-1,g.shape[0]-1)]:
        if ff[sy,sx]==1: cv2.floodFill(ff,m,(sx,sy),2)
    k,lb,ss,_=cv2.connectedComponentsWithStats((ff==1).astype(np.uint8))
    for j in range(1,k):
        if ss[j,cv2.CC_STAT_AREA]>400: ff[lb==j]=2
    full[:,:,3]=cv2.GaussianBlur(np.where(ff==2,0,255).astype(np.uint8),(0,0),.7); cv2.imwrite(str(AP/(name+".png")),full); print(name,full.shape,(x,y,w,h))
print("assets listos:",len(list((A/'fl').glob('*.jpg'))),"frames de FL")
