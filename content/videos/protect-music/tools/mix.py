#!/usr/bin/env python3
"""Mezcla de B-C1-H1:  python3 tools/mix.py [salida.m4a]
Tiempos = project/js/timing.js. El beat (audio de la grabacion de FL) suena hasta FREEZE, se atasca y muere; vuelve en BEAT.
Entre medias solo hay voz, un zumbido de tension y efectos. Efectos bajos (peticion del propietario)."""
import subprocess, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent.parent; IN=HERE/"inputs"; SFX=HERE/"project/assets/sfx"
OUT=sys.argv[1] if len(sys.argv)>1 else str(HERE/"out/audio.m4a")
HOOK=dict(vo="B-H1",dur=3.805,FL0=9.80,FREEZE=.948,ERR=1.26,ERR2=1.62,CASCADE=[2.32,2.50,2.68,3.12,3.38])
B0=HOOK["dur"]; C0=B0+8.842; DUR=16.2
PB0,SLAM,LM0,DRUM,DM0=B0+.10,B0+.84,B0+1.44,B0+2.02,B0+2.50
ITEMS,HOLE,REL,SHUT=B0+3.08,B0+4.52,B0+4.98,B0+6.14
WHIP0,WHIP1,BEAT,COPY,LK0,LKC,LKX,WH=B0+6.30,B0+6.84,B0+6.783,B0+7.04,B0+7.76,B0+8.28,B0+8.50,C0+.234
BEAT_F=10.118                     # kick mas fuerte del archivo: cae en BEAT
VO_GAIN,BEAT_A,BEAT_B,BEAT_SOLO=3.6,.80,.62,.90
ms=lambda t:int(round(t*1000)); ST="aresample=48000,pan=stereo|c0=c0|c1=c0"
ins=[]; f=[]; tags=[]
def add(path,chain,t,g=None):
    n=len(ins); ins.append(path); d=ms(max(0,t)); tag=f"a{n}"; f.append(f"[{n}:a]{chain}{'' if g is None else f',volume={g}'},adelay={d}|{d}[{tag}]"); tags.append(f"[{tag}]")
fz=HOOK["FREEZE"]; F=HOOK["FL0"]
# beat A: hasta el corte, y el ultimo trozo de 46 ms repetido 5 veces apagandose (bufer atascado)
add(IN/"beat_nuevo.mp4",f"atrim={F}:{F+fz+.046},asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:st=0:d=0.02,afade=t=out:st={fz+.043}:d=0.003",0,BEAT_A)
for k in range(5): add(IN/"beat_nuevo.mp4",f"atrim={F+fz}:{F+fz+.046},asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:st=0:d=0.002,afade=t=out:st=0.043:d=0.003",fz+.046*(k+1),BEAT_A*(.92-.13*k))
# beat B: vuelve con las copias; bajo la voz cede un poco, al final sube
end=F+0  # (sin uso)
L=DUR-BEAT; add(IN/"beat_nuevo.mp4",f"atrim={BEAT_F}:{BEAT_F+L},asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:st=0:d=0.006,afade=t=out:st={L-.4:.3f}:d=0.4,apad=whole_dur={L:.3f},volume=eval=frame:volume='{BEAT_B}+{BEAT_SOLO-BEAT_B}*clip((t-{C0+3.16-BEAT:.3f})/0.25,0,1)'",BEAT)
for name,t in ((HOOK["vo"],0),("B-C1",B0),("B-CTA",C0)): add(IN/f"{name}.wav",f"{ST},volume={VO_GAIN},alimiter=limit=0.9:attack=3:release=60:level=0",t)
S=lambda name,t,g,pk=0: add(SFX/name,ST,t-pk,g)
S("glitch.wav",fz+.25,.30); S("hdd.wav",fz+.30,.30); S("error.wav",HOOK["ERR"],.30); S("error2.wav",HOOK["ERR2"],.22); S("glitch.wav",HOOK["ERR2"]+.4,.14)
for k,t in enumerate(HOOK["CASCADE"]): S("error2.wav",t,.20-.02*k)
add(SFX/"drone.wav",f"{ST},atrim=0:{WHIP0+.3-fz-.3:.3f},afade=t=in:st=0:d=1.2,afade=t=out:st={WHIP0-fz-.55:.3f}:d=0.5",fz+.3,.20)
S("whoosh_long.wav",PB0+.42,.20,.51); S("thud.wav",SLAM,.42); S("sparkle.wav",SLAM+.04,.13)
S("whoosh_soft.wav",LM0+.26,.15,.30); S("drum.wav",DRUM+.02,.50); S("whoosh_soft.wav",DM0+.26,.15,.30)
for k in range(12): S(f"tick{k%4}.wav",ITEMS+k*.062,.09)
S("whomp.wav",HOLE,.55); S("slide.wav",HOLE-.08,.10)
for k,t in enumerate((REL+.05,REL+.26,REL+.47)): S("drop.wav",t,.13-.02*k)
S("pop.wav",SHUT+.12,.34); S("riser.wav",BEAT,.20,.9); S("whoosh_long.wav",WHIP0+.3,.20,.51)
for k,t in enumerate([WHIP1+.10+c*.055 for c in range(3)]+[COPY+.74+c*.045 for c in range(3)]+[COPY+.84+c*.045 for c in range(3)]): S(f"tick{(k*2)%4}.wav",t,.07)
S("whoosh_low.wav",LK0+.12,.13,.27); S("slide.wav",LKC,.12,.09); S("lock.wav",LKC,.52); S("whoosh_long.wav",WH-.12,.17,.51)
f.append(f"{''.join(tags)}amix=inputs={len(tags)}:normalize=0:duration=longest,alimiter=limit=0.89:attack=2:release=80:level=0[out]")
cmd=["ffmpeg","-v","error","-y"]+sum((["-i",str(p)] for p in ins),[])+["-filter_complex",";".join(f),"-map","[out]","-t",f"{DUR:.3f}","-ar","48000","-c:a","aac","-b:a","256k",OUT]
subprocess.run(cmd,check=True); print("OK",OUT,f"{DUR:.2f}s")
