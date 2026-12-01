/* Escena 1 (modulo de hook H1): FL Studio real a pantalla completa. Vive DENTRO de la pantalla del laptop del mundo: la camara
   esta metida en ella y la escena 2 es solo un retroceso. En FREEZE el frame se congela, se rompe en franjas y sale el error. */
const HOOKS=(function(){
  const img=$("flimg"), bands=$("bands"), veil=$("veil"), dl=$("dlgs"), txt=$("hooktxt"), flash=$("scrflash");
  const src=i=>`assets/fl/${String(i).padStart(4,"0")}.jpg`; let cur=1; img.src=src(1);
  const FZ=Math.floor(HOOK.FREEZE*30+1e-4)+1;
  const NB=9, bs=[]; for(let i=0;i<NB;i++){ const b=document.createElement("div"); b.className="band"; b.style.backgroundImage=`url(${src(FZ)})`; bands.appendChild(b); bs.push(b); }
  const FILES=["bosque pero jerk.flp","bosque pero jerk (backup).flp","night bus v3.flp","ruby FINAL.flp","cold brew 140.flp","gold teeth.flp","blue hour (2).flp"];
  const POS=[[0,0],[64,52],[-84,100],[76,148],[-56,196],[88,244],[0,296]], ds=[];
  FILES.forEach((f,i)=>{ const d=document.createElement("div"); d.className="dlg"; d.style.left=(1475-440+POS[i][0])+"px"; d.style.top=(838+POS[i][1])+"px";
    d.innerHTML=`<div class="dt"><span>FL Studio</span><i>✕</i></div><div class="db"><div class="dx"><svg viewBox="0 0 24 24"><path d="M7 7l10 10M17 7L7 17" stroke="#fff" stroke-width="3.2" stroke-linecap="round"/></svg></div><div class="dm"><b>Can't open project</b><p>${f}</p><p class="s">The file is corrupted or unreadable.</p></div></div><div class="df"><span>OK</span></div>`;
    dl.appendChild(d); ds.push(d); });
  const DT=[HOOK.ERR,HOOK.ERR2,...HOOK.CASCADE];
  const mk=(g,arr)=>arr.map(([a,s,red])=>{ const e=document.createElement("span"); e.textContent=s; if(red)e.className="red"; g.appendChild(e); return {a,e}; });
  const g1=document.createElement("div"), g2=document.createElement("div"); txt.appendChild(g1); txt.appendChild(g2);
  const w1=mk(g1,HOOK.WORDS1), ws=mk(g2,HOOK.WORDS);
  const ready=img.decode();
  async function frame(t){
    const on=t<T.SLAM+.32; $("scr").style.visibility=on?"visible":"hidden";
    if(!on) return;
    const f=clamp(Math.floor(Math.min(t,HOOK.FREEZE)*30+1e-4)+1,1,FZ);
    if(f!==cur){ cur=f; img.src=src(f); await img.decode(); }
    /* congelado: franjas desplazadas (semilla por frame), luego gris y atenuado */
    const g2=t-(HOOK.ERR2+.4), g=g2>=0&&g2<.1?g2+.12:t-HOOK.FREEZE, gl=g>=0&&g<.24;   // segundo tiron corto antes de la segunda frase
    bands.style.visibility=gl?"visible":"hidden";
    if(gl){ const r=mulberry(977+Math.floor(g*30)*31), amp=260*(1-g/.24)+30; let y=0;
      bs.forEach((b,i)=>{ const h=i===NB-1?1920-y:60+r()*330, dx=(r()<.62?(r()-.5)*2*amp:0); b.style.top=y+"px"; b.style.height=h+"px"; b.style.backgroundPosition=`${-131+dx}px ${-y}px`; b.style.filter=r()<.3?"hue-rotate(160deg) saturate(2.2)":"none"; y+=h; }); }
    const fz=seg(t,HOOK.FREEZE,HOOK.FREEZE+.3);
    img.style.filter=t>=HOOK.FREEZE?`grayscale(${(.85*fz).toFixed(3)}) brightness(${(1-.42*seg(t,HOOK.FREEZE+.1,HOOK.ERR+.1)).toFixed(3)})`:"none";
    veil.style.opacity=(t>=HOOK.FREEZE&&t<HOOK.FREEZE+.09?.5*(1-(t-HOOK.FREEZE)/.09):0).toFixed(3);
    ds.forEach((d,i)=>{ const a=DT[i]; if(t<a){ d.style.opacity=0; return; } const u=E.outB(seg(t,a,a+.13));
      d.style.opacity=1; d.style.transform=`translateY(${(lerp(26,0,u)).toFixed(2)}px) scale(${lerp(.82,1,u).toFixed(4)})`; d.style.filter=`brightness(${i<ds.length-1&&t>DT[i+1]?(1-.16*seg(t,DT[i+1],DT[i+1]+.1)).toFixed(3):1})`; });
    /* primera frase: palabra por palabra sobre FL; "DIED" entra con el corte. Sale entera antes de la segunda */
    const o1=E.inC(seg(t,HOOK.OUT1-.09,HOOK.OUT1)); g1.style.opacity=o1<1?1:0; g1.style.transform=`scale(${(1-.5*o1).toFixed(4)})`;
    w1.forEach(({a,e},k)=>{ const u=E.outB(seg(t,a,a+.13)), d=Math.sin(Math.PI/2*seg(t,a+.13,HOOK.OUT1+.3));
      e.style.opacity=t>=a?1:0; e.style.transform=`translateY(${(lerp(40,0,u)-6*d).toFixed(2)}px) rotate(${lerp(k%2?3:-3,0,u).toFixed(2)}deg) scale(${(lerp(.7,1,u)+.03*d+(e.className?pulse(t,HOOK.FREEZE,.12,12,34):0)).toFixed(4)})`; });
    /* palabras del hook: entran grandes con rebote, nunca se quedan quietas, y caen al salir */
    ws.forEach(({a,e},k)=>{ const u=E.outB(seg(t,a,a+.15)), d=Math.sin(Math.PI/2*seg(t,a+.15,T.PB0+.3));
      e.style.opacity=t>=a?1:0; e.style.transform=`translateY(${(lerp(46,0,u)-8*d).toFixed(2)}px) rotate(${lerp(k%2?4:-4,0,u).toFixed(2)}deg) scale(${(lerp(.7,1,u)+.035*d).toFixed(4)})`; });
    /* pantalla nueva en SLAM: destello y la captura desaparece (queda la pantalla limpia del emoji) */
    const s=seg(t,T.SLAM,T.SLAM+.06); flash.style.opacity=(t<T.SLAM?0:1-seg(t,T.SLAM+.05,T.SLAM+.3)).toFixed(3);
    $("scrc").style.opacity=(1-s).toFixed(3);
  }
  return {frame,ready};
})();
