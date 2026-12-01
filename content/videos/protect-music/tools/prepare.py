#!/usr/bin/env python3
"""Deja project/assets listo para B-C1-Hx:  python3 tools/prepare.py
- frames de la grabacion de FL (inputs/beat_nuevo.mp4) desde FL0, cortes de locucion segun content/assets/voiceovers/B/CUTS.md
- emojis Fluent 3D de Microsoft (MIT) ampliados x4 con EDSR; el candado se separa en arco y cuerpo para poder cerrarlo
- fuentes, portadas e iconos compartidos con los otros videos."""
import shutil, subprocess, urllib.request
from pathlib import Path
import cv2, numpy as np
HERE=Path(__file__).resolve().parent.parent; REPO=HERE.parents[2]; A=HERE/"project/assets"; IN=HERE/"inputs"; V=REPO/"content/videos"; VO=REPO/"content/assets/voiceovers/B"
FL0=9.80   # segundo de beat_nuevo.mp4 donde arranca el video: el kick de 10.748 cae en 0.948 ("died")
for d in "fl fonts gcovers icons emoji sfx covers".split(): (A/d).mkdir(parents=True,exist_ok=True)
run=lambda *a: subprocess.run(["ffmpeg","-v","error","-y",*map(str,a)],check=True)
run("-ss",FL0,"-t",1.2,"-i",IN/"beat_nuevo.mp4","-vf","fps=30","-q:v",2,A/"fl/%04d.jpg")
for name,src,a,d in (("B-H1","B-hooks.mp3",0,3.805),("B-H2","B-hooks.mp3",4.119,3.782),("B-H3","B-hooks.mp3",8.136,5.337),("B-C1","B-C1-C2.mp3",0,8.842),("B-CTA","B-C3-CTA.mp3",15.389,3.220)):
    run("-ss",a,"-t",d,"-i",VO/src,"-ar",48000,IN/f"{name}.wav")
for src,dst in ((V/"wheel/lab-v2/hyperframes/assets/fonts","fonts"),(V/"placements/project/assets/fonts","fonts"),(V/"placements/project/assets/icons","icons"),(V/"placements/project/assets/sfx","sfx"),(V/"wheel/lab-v2/hyperframes/assets/covers","covers")):
    for f in src.iterdir(): shutil.copy(f,A/dst/f.name)
shutil.copy(V/"add-finder/project/assets/fonts/InterDisplay-Black.otf",A/"fonts")
for f in (REPO/"content/assets/covers").glob("cover-0*.jpg"): shutil.copy(f,A/"gcovers"/f.name)
# ---- emojis (se versionan ya ampliados; esto solo los regenera si faltan)
E=A/"emoji"; BASE="https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/"
if not (E/"laptop.png").exists():
    tmp=HERE/"out/_emoji"; tmp.mkdir(parents=True,exist_ok=True); pb=tmp/"EDSR_x4.pb"
    if not pb.exists(): urllib.request.urlretrieve("https://raw.githubusercontent.com/Saafke/EDSR_Tensorflow/master/models/EDSR_x4.pb",pb)
    sr=cv2.dnn_superres.DnnSuperResImpl_create(); sr.readModel(str(pb)); sr.setModel("edsr",4)   # opencv-contrib-python-headless 4.x
    for out,path in (("laptop","Laptop/3D/laptop_3d.png"),("drum","Drum/3D/drum_3d.png"),("locked","Locked/3D/locked_3d.png")):
        urllib.request.urlretrieve(BASE+path,tmp/(out+".png")); a=cv2.imread(str(tmp/(out+".png")),cv2.IMREAD_UNCHANGED)
        rgb=cv2.inpaint(a[:,:,:3].copy(),((a[:,:,3]<=8)*255).astype(np.uint8),4,cv2.INPAINT_TELEA)
        al=sr.upsample(cv2.cvtColor(a[:,:,3],cv2.COLOR_GRAY2BGR))[:,:,0]
        cv2.imwrite(str(E/(out+".png")),np.dstack([sr.upsample(rgb),al]))
L=cv2.imread(str(E/"locked.png"),cv2.IMREAD_UNCHANGED)
# arco: filas 0-352 y las patas alargadas 260 px hacia abajo (se repite la fila 340) para poder levantarlo; cuerpo: desde la fila 350
sh=np.zeros((1024,1024,4),np.uint8); sh[:346]=L[:346]; sh[346:606]=L[340:341]; cv2.imwrite(str(E/"lock-shackle.png"),sh)
bd=L.copy(); bd[:350]=0; cv2.imwrite(str(E/"lock-body.png"),bd)
print("assets listos:",len(list((A/'fl').glob('*.jpg'))),"frames de FL")
