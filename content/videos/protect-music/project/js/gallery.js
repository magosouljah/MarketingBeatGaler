/* Escena 4: la camara sube a traves de las nubes hasta la Gallery de BeatGaler. Las portadas (las copias guardadas) bajan de la
   nube y forman la rejilla; el candado cae abierto y se cierra en "cloud". En la escena 5 la rejilla se desplaza y las mismas
   portadas despegan hacia la rueda (fly.js). */
const GAL=(function(){
  const D=2500, world=$("world"), gal=$("gal"), galc=$("galc"), clouds=$("clouds"), head=$("ghead"), dim=$("galdim"), sheen=$("sheen"), txt=$("s4txt"), lock=$("lock"), shk=$("lshk"), ring=$("lring"), glow=$("lglow"), fe=$("mbfe");
  const whip=t=>E.ioC(seg(t,T.WHIP0,T.WHIP1));
  /* nubes: manchas blancas desenfocadas a caballo del borde entre el lienzo claro y el cielo oscuro */
  const g=mulberry(909), CL=[]; for(let i=0;i<16;i++){ const e=document.createElement("div"); e.className="puff"; const w=420+g()*520, h=w*(.42+g()*.2); e.style.width=w+"px"; e.style.height=h+"px"; clouds.appendChild(e);
    CL.push({e,x:-200+g()*1480-w/2,y:-520+g()*640-h/2,p:.82+g()*.5,dx:(g()-.5)*160}); }
  /* Gallery: barra de tags y tarjetas reales (metricas de placements / old-beats) */
  const TAGC={trap:"#34C759",rnb:"#AF52DE",drill:"#FF3B30",dark:"#a3a3a3",melodic:"#007AFF",sample:"#FFCC00",jerk:"#FF9500",afro:"#5AC8FA",boombap:"#FF6482",lofi:"#8E8E93"};
  const BAR=["All","trap","rnb","drill","dark","melodic","sample","jerk","afro","boombap","lofi"];
  $("tagtrack").innerHTML=BAR.map((n,i)=>`<span class="tg" style="color:${i?`color-mix(in srgb,${TAGC[n]} 55%,#fff)`:"#f2f2f2"};font-weight:${i?400:700}">${n}</span>`).join("");
  const COV=["017","011","041","006","023","045","034","026","055","022","010","027","018","039","024","035","029","033","007","057","048","020","002","059","053","042","011","041"];
  const NAME=["Night Bus","Ruby","Static","Cold Brew","bosque","Gold Teeth","Blue Hour","Nylon","Mirage","Low Tide","Ember","Glass","Halo","Velvet","Orbit","Tartan","Monkeys","Sticky","Squirrel","Laundry","Chain","Honk","Bones","Blaze","Pixels","Fangs","Swirl","Wax"];
  const KEYS=["am","Bb","G","abm","Fm","C#m","Dm","Eb","F#m","Cm"], OT=Object.keys(TAGC), colX=[200,540,880], PITCH=470, ROW0=672, ents=[], g2=mulberry(2511);
  for(let i=0;i<28;i++){ const tg=[OT[Math.floor(g2()*OT.length)]].concat(g2()<.5?[OT[Math.floor(g2()*OT.length)]]:[]); if(tg[1]===tg[0])tg.pop();
    const st=3+Math.floor(g2()*3), bk=`${Math.round(82+g2()*88)} BPM · ${KEYS[Math.floor(g2()*KEYS.length)]}`, el=document.createElement("div"); el.className="ent";
    el.innerHTML=`<div class="tile"><img src="assets/gcovers/cover-${COV[i]}.jpg" alt=""></div><div class="meta"><div class="title"><span>${NAME[i]}</span><i>···</i></div><div class="detail"><div class="stars">${"★".repeat(st)}<s>${"★".repeat(5-st)}</s></div><div class="bk">${bk}</div></div><div class="tags">${tg.map(t=>`<span class="tag" style="color:${TAGC[t]};background:color-mix(in srgb,${TAGC[t]} 10%,transparent);border-color:color-mix(in srgb,${TAGC[t]} 32%,#2c2c2c)">${t}</span>`).join("")}</div></div>`;
    $("gents").appendChild(el); const r=Math.floor(i/3), c=i%3;
    /* aterrizaje: fila de arriba primero; las dos de abajo esperan a que salga el texto */
    const land=r===0?T.WHIP1+.10+c*.055:r===1?T.COPY+.74+c*.045:r===2?T.COPY+.84+c*.045:0;
    ents.push({el,tile:el.firstChild,meta:el.children[1],i,r,c,x:colX[c],y:ROW0+r*PITCH,land,rz:(g2()-.5)*46,sx:(c-1)*-90+(g2()-.5)*120,cov:COV[i]}); }
  /* orden de despegue hacia la rueda: la lider es la tarjeta del centro; despues, por cercania y hacia abajo */
  const LEAD=4, order=[LEAD,...ents.map(e=>e.i).filter(i=>i!==LEAD).sort((a,b)=>{ const A=ents[a],B=ents[b]; return (A.r*3+Math.abs(A.c-1)*.5+(A.r<2?-1:0))-(B.r*3+Math.abs(B.c-1)*.5+(B.r<2?-1:0)); })];
  let FE=null, FS0=null;
  const flyEnd=j=>FE?FE[j]:T.WH+j*.03, flyStart=j=>(j===0&&FS0!==null)?FS0:flyEnd(j)-.55;
  /* desplazamiento de la rejilla mientras la Gallery "se vacia" hacia la rueda: arranca suave y acelera, sin parar */
  const SC0=T.LKX+.12, scroll=t=>{ const u=seg(t,SC0,T.WH+1.25); return 3330*(.3*u+.7*u*u); };
  const src=(j,t)=>{ const e=ents[order[j]]; return {x:e.x,y:e.y-scroll(t),size:304}; };
  const back=u=>{ const c=1.05; return 1+(c+1)*Math.pow(u-1,3)+c*Math.pow(u-1,2); };
  const SW=[["KEEP",T.KEEP],["A COPY",T.COPY]], sw=SW.map(([s])=>{ const e=document.createElement("span"); e.textContent=s; txt.appendChild(e); return e; }), TX=T.COPY+.36;
  function frame(t){
    const u=whip(t), v=(whip(t+1/60)-whip(t-1/60))*30*D;       // px/s del barrido
    world.style.transform=u>0?`translateY(${(D*u).toFixed(2)}px)`:"none";
    const gOn=t>=T.WHIP0&&t<T.END+.3; gal.style.visibility=gOn?"visible":"hidden"; clouds.style.visibility=t>=T.WHIP0-.02&&t<T.WHIP1+.5?"visible":"hidden";
    const sd=Math.min(46,Math.abs(v)/60*.55); fe.setAttribute("stdDeviation",`0 ${sd.toFixed(2)}`); const mb=sd>1.2?"url(#mb)":"none"; world.style.filter=mb; 
    if(!gOn){ lock.style.opacity=0; txt.style.opacity=0; dim.style.opacity=0; return; }
    gal.style.transform=`translateY(${(-D*(1-u)).toFixed(2)}px)`;
    const J=D*u; CL.forEach(c=>{ c.e.style.transform=`translate(${(c.x+c.dx*(u-.5)).toFixed(1)}px,${(J*c.p+c.y+ (1-c.p)*900).toFixed(1)}px)`; });
    clouds.style.opacity=(1-seg(t,T.WHIP1+.1,T.WHIP1+.45)).toFixed(3);
    /* camara de la Gallery: llega inclinada y con zoom, se asienta y sigue empujando despacio */
    const a=E.outC(seg(t,T.WHIP0+.2,T.COPY+.7)), push=seg(t,T.WHIP1,T.WH), lk=seg(t,T.LK0-.05,T.LK0+.16)*(1-seg(t,T.LKX-.04,T.LKX+.2));
    const out=E.inQ(seg(t,T.WH+.9,T.WH+1.3));
    galc.style.transform=`perspective(1700px) rotateX(${lerp(13,0,a).toFixed(3)}deg) scale(${(lerp(1.1,1,a)+.028*push-.03*lk+pulse(t,T.LKC,.022,9,26)).toFixed(5)})`;
    galc.style.filter=(sd>1.2?"url(#mb) ":"")+(lk>.01?`blur(${(5.5*lk).toFixed(2)}px)`:""); if(!galc.style.filter) galc.style.filter="none";
    dim.style.opacity=(.5*lk).toFixed(3);
    const hu=E.outC(seg(t,T.WHIP1-.1,T.WHIP1+.3)), hx=E.inC(seg(t,SC0,SC0+.3)); head.style.opacity=(hu*(1-hx)).toFixed(3); head.style.transform=`translateY(${(lerp(-70,0,hu)-160*hx).toFixed(2)}px)`;
    $("tagtrack").style.transform=`translateX(${(-60*seg(t,T.WHIP1,T.WH)).toFixed(2)}px)`;
    const sc=scroll(t), sv=(scroll(t+1/60)-scroll(t-1/60))*30;
    ents.forEach(e=>{ const j=order.indexOf(e.i), fs=flyStart(j); let x=e.x, y=e.y-sc, tr="", op=1;
      if(e.r<3&&t<e.land+.02){ const a0=e.land-.44; if(t<a0){ e.el.style.opacity=0; return; } const q=seg(t,a0,e.land), b=back(q), m=E.outC(q);
        x=lerp(e.x+e.sx,e.x,m); y=lerp(-420,e.y,b); tr=` rotateX(${lerp(74,0,m).toFixed(2)}deg) rotateZ(${lerp(e.rz,0,m).toFixed(2)}deg) scale(${lerp(.5,1,m).toFixed(4)})`; }
      if(y>2300||y<-500){ e.el.style.opacity=0; return; }
      const rp=pulse(t,T.LKC+Math.hypot(e.x-540,e.y-900)/3800,.05,10,24);
      e.el.style.opacity=op; e.el.style.transform=`translate(${x.toFixed(2)}px,${y.toFixed(2)}px)${tr} scale(${(1+rp).toFixed(4)})`;
      e.tile.style.visibility=t>=fs?"hidden":"visible";
      const mi=seg(t,e.land+.02,e.land+.2), mo=1-seg(t,fs-.16,fs-.02); e.meta.style.opacity=(mi*mo).toFixed(3); e.meta.style.transform=`translateY(${lerp(14,0,E.outC(mi)).toFixed(2)}px)`; });
    $("mbfe2").setAttribute("stdDeviation",`0 ${Math.min(14,sv/260).toFixed(1)}`); $("gents").style.filter=sv>900?"url(#mb2)":"none";
    /* texto de la escena 4 */
    sw.forEach((e,k)=>{ const a=SW[k][1], q=E.outB(seg(t,a,a+.15)), d=Math.sin(Math.PI/2*seg(t,a+.15,TX+.3)), x=E.inC(seg(t,TX-.1+k*.02,TX+.04+k*.02));
      e.style.opacity=t>=a&&x<1?1:0; e.style.transform=`translateY(${(lerp(50,0,q)-10*d).toFixed(2)}px) rotate(${lerp(k?3:-3,0,q).toFixed(2)}deg) scale(${((lerp(.6,1,q)+.05*d)*(1-x)).toFixed(4)})`; });
    txt.style.opacity=t>=T.KEEP&&t<TX+.1?1:0;
    /* candado: cae abierto, se cierra de golpe en LKC (onda, destello y pulso en las tarjetas) y se encoge */
    if(t<T.LK0||t>T.LKX+.2){ lock.style.opacity=0; } else { const q=seg(t,T.LK0,T.LK0+.26), b=back(q), cl=E.inC(seg(t,T.LKC-.075,T.LKC)), x=E.inC(seg(t,T.LKX,T.LKX+.2)), ant=Math.sin(Math.PI*seg(t,T.LKX-.1,T.LKX+.06));
      const hov=6*Math.sin((t-T.LK0)*5), wob=lerp(-14,0,E.outC(q))+pulse(t,T.LK0+.2,5,8,24);
      lock.style.opacity=1; lock.style.transform=`translate(540px,${(lerp(-360,900,b)+hov*(1-cl)+250*x).toFixed(2)}px) rotate(${(wob+pulse(t,T.LKC,-2.4,10,30)).toFixed(2)}deg) scale(${((.44+pulse(t,T.LKC,.075,10,27)+.05*ant)*(1-x)).toFixed(5)},${((.44+pulse(t,T.LKC,-.05,12,33)+.05*ant)*(1-x)).toFixed(5)})`;
      shk.style.transform=`translateY(${(-128*(1-cl)+pulse(t,T.LKC,10,14,40)).toFixed(2)}px)`;
      const r=seg(t,T.LKC,T.LKC+.5); ring.style.opacity=(t>=T.LKC?(1-r)*.9:0).toFixed(3); ring.style.transform=`scale(${(.5+E.outC(r)*4.2).toFixed(4)})`;
      glow.style.opacity=(t>=T.LKC?.85*(1-seg(t,T.LKC,T.LKC+.32)):0).toFixed(3); }
    const s=seg(t,T.LKC+.02,T.LKC+.52); sheen.style.opacity=s>0&&s<1?.6*Math.sin(Math.PI*s):0; sheen.style.transform=`translateX(${lerp(-1500,1500,E.ioS(s)).toFixed(1)}px) skewX(-20deg)`;
  }
  return {frame,ents,order,src,flyStart,flyEnd,setFly(a){FE=a;},setLeadStart(t){FS0=t;},LEAD};
})();
