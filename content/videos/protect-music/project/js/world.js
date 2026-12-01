/* Escenas 2 y 3: lienzo claro con camara. El laptop y el tambor (emojis Fluent 3D, MIT) son objetos del mundo; los beats
   (portadas y archivos) caen a un agujero con fisica real: tabla precalculada a 240 Hz, pura en t. */
const WORLD=(function(){
  const cam=$("wcam"), lap=$("laptop"), drum=$("drum"), hole=$("hole"), fall=$("fall"), spk=[...document.querySelectorAll(".spk")], wshadow=$("holeglow");
  /* ---- camara: dentro de la pantalla del laptop (escena 1) -> retroceso -> inclinacion hacia el agujero */
  const LB={x:540,y:900,W:960}, LS={x:292,y:470,W:400}, DB={x:540,y:1060,W:820}, DS={x:794,y:486,W:380};
  const MW=1073, MH=653, sL=LB.W/MW, Z1=1.03/(0.28644*sL), C1={x:540,y:LB.y+(293-MH/2)*sL};   // la camara arranca dentro de la pantalla del MacBook
  function camAt(t){
    if(t<T.PB0){ const z=Z1*(1+.045*E.ioS(seg(t,0,T.PB0))+pulse(t,HOOK.FREEZE,.012,10,34)); return {cx:C1.x+pulse(t,HOOK.FREEZE,5,9,40),cy:C1.y+10*seg(t,0,HOOK.FREEZE),z}; }
    if(t<T.PB1){ const u=seg(t,T.PB0,T.PB1), e=lerp(E.inC(u),E.ioC(u),.5), z=Math.exp(lerp(Math.log(Z1*1.045),0,e)); return {cx:540,cy:lerp(C1.y+10,960,E.ioC(u)),z}; }
    const tilt=E.ioC(seg(t,T.HOLE-.05,T.HOLE+.45)), f=seg(t,T.REL,T.WHIP0);
    return {cx:540+pulse(t,T.HOLE+.1,7,7,31), cy:960+110*tilt+pulse(t,T.SLAM,-9,10,30)+pulse(t,T.DRUM+.05,-12,10,30)+pulse(t,T.HOLE+.1,10,6,27)+26*E.ioS(f), z:1+pulse(t,T.SLAM,.03,10,28)+pulse(t,T.DRUM+.05,.035,10,28)+.045*E.ioS(f)};
  }
  /* ---- objetos reemplazables */
  const arc=(A,B,u,h)=>({x:lerp(A.x,B.x,u),y:lerp(A.y,B.y,u)-h*Math.sin(Math.PI*u),W:lerp(A.W,B.W,u)});
  function lapAt(t){ const u=E.ioC(seg(t,T.LM0,T.LM1)), p=arc(LB,LS,u,150), sh=pulse(t,T.HOLE+.1,1,7,30);
    return {...p, r:-9*Math.sin(Math.PI*u)+pulse(t,T.LM1-.04,2.6,9,22)+1.4*sh+1.3*Math.sin(t*1.9)*seg(t,T.LM1,T.LM1+.4), s:1+pulse(t,T.SLAM,.05,11,30)+pulse(t,T.LM1-.04,.045,10,26), y:p.y+3*sh+5*Math.sin(t*2.3)*seg(t,T.LM1,T.LM1+.4)}; }
  function drumAt(t){ const a=E.outB(seg(t,T.DRUM,T.DRUM+.17)), u=E.ioC(seg(t,T.DM0,T.DM1)), p=arc(DB,DS,u,170), sh=pulse(t,T.HOLE+.14,1,7,30);
    p.y+=5*Math.sin(t*2.6+2)*seg(t,T.DM1,T.DM1+.4); return {...p, r:lerp(-16,0,a)+10*Math.sin(Math.PI*u)+pulse(t,T.DRUM+.14,4,9,30)+pulse(t,T.DM1-.04,-2.6,9,22)-1.4*sh+1.4*Math.sin(t*2.1+1)*seg(t,T.DM1,T.DM1+.4), s:a*(1+pulse(t,T.DM1-.04,.045,10,26)), sy:1+pulse(t,T.DRUM+.12,-.09,13,36), on:t>=T.DRUM}; }
  /* ---- palabras del mundo: [inicio, fin, texto, y, tamano]. Una a la vez, grandes, sin detenerse del todo */
  const WD=[[T.PB1-.02,T.LM0+.02,"NEW",410,180],[T.NOBK,T.HOLE-.01,"NO BACKUP",782,128],[T.HOLE,T.GONE-.02,"YOUR BEATS",782,128],[T.GONE,T.FOREVER-.01,"GONE",776,180],[T.FOREVER,T.WHIP1,"FOREVER",780,150]];
  const wl=$("wwords"), we=WD.map(([a,b,s,y,z])=>{ const e=document.createElement("div"); e.className="ww"; e.textContent=s; e.style.top=(y-z/2)+"px"; e.style.fontSize=z+"px"; e.style.lineHeight=z+"px"; wl.appendChild(e); return e; });
  /* ---- beats: 9 portadas + 3 archivos de proyecto, en rejilla 4x3 */
  const COV=["023","011","041","017","034","045","006","026","055"], IT=[], g=mulberry(4242), S=170;
  const kinds=["c","c","f","c","c","c","c","a","c","f","c","c"]; let ci=0;
  for(let i=0;i<12;i++){ const r=Math.floor(i/4), c=i%4, k=kinds[i], el=document.createElement("div"); el.className="it "+(k==="c"?"cv":"ic");
    el.innerHTML=`<img src="${k==="c"?`assets/gcovers/cover-${COV[ci++]}.jpg`:`assets/icons/${k==="f"?"flp":"als"}.png`}" alt="">`; fall.appendChild(el);
    IT.push({el,x0:240+c*200,y0:1000+r*200,r,c,ap:T.ITEMS+g()*.74,r0:(g()-.5)*50,ph:g()*6.28,
      rel:T.REL+(2-r)*.17+Math.abs(c-1.5)*.035+g()*.09, vx:(g()-.5)*520, vy:-140-g()*260, w:(g()<.5?-1:1)*(160+g()*420), tx:(g()-.5)*2.4, ty:(g()-.5)*2.4}); }
  const HX=540, HY=1642, RX=392, RY=94, G=4300, DT=1/240, P0=T.REL-.02, NS=Math.ceil((T.WHIP1-P0)/DT)+2;
  IT.forEach(o=>{ const X=o.X=new Float32Array(NS), Y=o.Y=new Float32Array(NS), A=o.A=new Float32Array(NS), D=o.D=new Float32Array(NS);
    let x=o.x0,y=o.y0,vx=0,vy=0,a=0,w=0,d=0,rel=false,ins=false,b=0;
    for(let i=0;i<NS;i++){ const t=P0+i*DT;
      if(!rel&&t>=o.rel){ rel=true; vx=o.vx; vy=o.vy; w=o.w; y+=14; }
      if(rel&&!ins){ const near=clamp((y-860)/560,0,1); vy+=G*DT; vx+=((HX-x)*9*near-vx*.9*near)*DT; x+=vx*DT; y+=vy*DT; a+=w*DT;
        if(y+34>=HY){ if(Math.abs(x-HX)<RX-96||b>=1){ ins=true; } else { b++; y=HY-34; vy=-vy*.36; vx+=Math.sign(HX-x)*560; w=Math.sign(HX-x)*(380+Math.abs(w)*.5); } } }
      else if(ins){ vy+=G*.5*DT; vy*=1-1.1*DT; vx+=((HX-x)*14-vx*3)*DT; x+=vx*DT; y+=vy*DT; a+=w*DT; d=y+34-HY; }
      X[i]=x; Y[i]=y; A[i]=a; D[i]=d; } });
  const tab=(arr,t)=>{ const q=clamp((t-P0)/DT,0,NS-1.001), i=Math.floor(q); return arr[i]+(arr[i+1]-arr[i])*(q-i); };
  function frame(t){
    const wOn=t<T.WHIP1+.05; $("world").style.visibility=wOn?"visible":"hidden"; if(!wOn) return;
    const c=camAt(t); cam.style.transform=`translate(540px,960px) scale(${c.z.toFixed(5)}) translate(${(-c.cx).toFixed(2)}px,${(-c.cy).toFixed(2)}px)`;
    const L=lapAt(t); lap.style.transform=`translate(${(L.x-MW/2).toFixed(2)}px,${(L.y-MH/2).toFixed(2)}px) rotate(${L.r.toFixed(2)}deg) scale(${(L.W/MW*L.s).toFixed(5)})`;
    const Dm=drumAt(t); drum.style.opacity=Dm.on?1:0; drum.style.transform=`translate(${(Dm.x-512).toFixed(2)}px,${(Dm.y-512).toFixed(2)}px) rotate(${Dm.r.toFixed(2)}deg) scale(${(Dm.W/1024*Dm.s).toFixed(5)},${(Dm.W/1024*Dm.s*Dm.sy).toFixed(5)})`;
    spk.forEach((e,k)=>{ const a=T.SLAM+.03+k*.07, u=seg(t,a,a+.42); e.style.opacity=u>0&&u<1?1:0; e.style.transform=`scale(${(Math.sin(Math.PI*u)*(1.25-k*.2)).toFixed(4)}) rotate(${(u*70).toFixed(1)}deg)`; });
    we.forEach((e,k)=>{ const [a,b]=WD[k]; if(t<a||t>b){ e.style.opacity=0; return; } const u=E.outB(seg(t,a,a+.14)), d=Math.sin(Math.PI/2*seg(t,a+.14,b+.3)), x=E.inC(seg(t,b-.07,b));
      e.style.opacity=x<1?1:0; e.style.transform=`translateY(${(lerp(40,0,u)-10*d).toFixed(2)}px) rotate(${lerp(k%2?3:-3,0,u).toFixed(2)}deg) scale(${((lerp(.62,1,u)+.05*d)*(1-x)).toFixed(4)})`; });
    /* agujero: se abre con rebote y respira */
    const ho=E.outB(seg(t,T.HOLE,T.HOLE+.34))*(1-E.inC(seg(t,T.SHUT,T.SHUT+.13))), hs=ho*(1+.02*Math.sin((t-T.HOLE)*5.2)), rx=RX*hs, ry=RY*hs;
    hole.style.opacity=t>=T.HOLE?1:0; hole.style.transform=`translate(${HX}px,${HY}px) scale(${hs.toFixed(4)})`; wshadow.style.opacity=(ho*.9).toFixed(3);
    fall.style.clipPath=t>=T.HOLE&&rx>4?`path('M -4000 -4000 L 6000 -4000 L 6000 ${HY} L ${(HX+rx).toFixed(1)} ${HY} A ${rx.toFixed(1)} ${ry.toFixed(1)} 0 0 1 ${(HX-rx).toFixed(1)} ${HY} L -4000 ${HY} Z')`:"none";
    IT.forEach(o=>{ const e=o.el; if(t<o.ap){ e.style.opacity=0; return; }
      let x=o.x0,y=o.y0,a=0,s=E.outB(seg(t,o.ap,o.ap+.2)),br=1,rx3=0,ry3=0,z=2;
      a=o.r0*(1-E.outC(seg(t,o.ap,o.ap+.24))); if(t<o.rel){ y+=5*Math.sin(t*2.7+o.ph); a+=1.6*Math.sin(t*2.2+o.ph*1.3); }
      if(t>=T.HOLE&&t<o.rel){ const k=E.inQ(seg(t,T.HOLE,o.rel)), am=1.5+5.5*k; x+=am*Math.sin(t*41+o.ph); y+=am*Math.cos(t*47+o.ph*1.7)+14*k; a+=2.2*k*Math.sin(t*33+o.ph); }
      if(t>=o.rel){ x=tab(o.X,t); y=tab(o.Y,t); a=tab(o.A,t); const d=tab(o.D,t), tt=t-o.rel; rx3=o.tx*tt*120; ry3=o.ty*tt*120;
        if(d>0){ const p=1/(1+d/300); s=p; x=lerp(HX,x,lerp(p,1,.35)); y=HY-34+d*p*.62+30*(1-p); br=Math.pow(p,1.25); z=1; if(p<.1){ e.style.opacity=0; return; } } }
      e.style.opacity=1; e.style.zIndex=z; e.style.filter=br<1?`brightness(${br.toFixed(3)})`:"none";
      e.style.transform=`translate(${(x-S/2).toFixed(2)}px,${(y-S/2).toFixed(2)}px) rotate(${a.toFixed(2)}deg) rotateX(${rx3.toFixed(1)}deg) rotateY(${ry3.toFixed(1)}deg) scale(${s.toFixed(4)})`; });
  }
  return {frame,camAt};
})();
