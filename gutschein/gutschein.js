/* Virtueller Gutschein: liest die Angaben aus dem Link (#g=…), zeigt die Karte in 3D.
   Die Angaben stehen nur im Link hinter dem #, sie gehen nie an den Server. */
(function(){
'use strict';
const $=s=>document.querySelector(s);
const scene=$('#gs-scene'), card=$('#gs-card');
const film=/[?&]film\b/.test(location.search);
const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;

/* ---------- Angaben aus dem Link ---------- */
function readData(){
  const h=location.hash.slice(1);
  if(!h) return null;
  const p=new URLSearchParams(h);
  let d=null;
  if(p.get('g')){
    try{
      const b=p.get('g').replace(/-/g,'+').replace(/_/g,'/');
      const bin=atob(b+'==='.slice((b.length+3)%4));
      d=JSON.parse(new TextDecoder().decode(Uint8Array.from(bin,c=>c.charCodeAt(0))));
    }catch(e){d=null}
  }else{
    d={};['n','w','f','v','d','m'].forEach(k=>{if(p.get(k))d[k]=p.get(k)});
  }
  if(!d||typeof d!=='object') return null;
  const clean={};
  for(const k of ['n','w','f','v','d','m']) if(d[k]!=null&&String(d[k]).trim()) clean[k]=String(d[k]).trim().slice(0,k==='m'?220:60);
  return Object.keys(clean).length?clean:null;
}
const data=readData();
function fmtDate(s){const m=/^(\d{4})-(\d{2})-(\d{2})$/.exec(s||'');return m?`${m[3]}.${m[2]}.${m[1]}`:(s||'')}
function fmtVal(s){return String(s||'').replace(/\s*(€|eur|euro)\s*$/i,'')}

function el(tag,cls,text){const e=document.createElement(tag);if(cls)e.className=cls;if(text!=null)e.textContent=text;return e}

if(data){
  const val=fmtVal(data.w), date=fmtDate(data.d);
  document.querySelectorAll('[data-face="bot"]').forEach(f=>{
    if(val) f.appendChild(el('span','gs-ov amt',val));
    if(data.f) f.appendChild(el('span','gs-ov ln f1',data.f));
    if(data.v) f.appendChild(el('span','gs-ov ln f2',data.v));
    if(date) f.appendChild(el('span','gs-ov ln f3',date));
    if(data.n){const n=el('span','gs-ov nr','Gutschein-Nr.');n.appendChild(el('b',null,data.n));f.appendChild(n);}
    f.appendChild(el('span','gs-ov dig','Digital gültig'));
  });
  if(data.m) document.querySelectorAll('[data-face="top"]').forEach(f=>f.appendChild(el('span','gs-ov ded',data.m)));
  // Überschrift und Fakten
  if(data.f) $('#gs-title').textContent=`Ein Gutschein für ${data.f}`;
  $('#gs-sub').textContent=data.v
    ? `Danke für deinen Kauf, ${data.v}! Hier ist der Tattoo-Gutschein. Er ist digital genauso gültig wie die gedruckte Karte.`
    : 'Danke für deinen Kauf! Hier ist dein Tattoo-Gutschein. Er ist digital genauso gültig wie die gedruckte Karte.';
  const facts=$('#gs-facts');
  [['Wert',val?val+' €':''],['Gutschein-Nr.',data.n],['Für',data.f],['Von',data.v],['Ausgestellt am',date]].forEach(([k,v])=>{
    if(!v) return; const d=el('div');d.appendChild(el('dt',null,k));d.appendChild(el('dd',null,v));facts.appendChild(d);
  });
  if(data.n){
    $('#gs-wa').href='https://wa.me/491778033553?text='+encodeURIComponent(`Hallo! Ich habe einen Ebenholz-Gutschein (Nr. ${data.n}) und möchte gern einen Termin anfragen.`);
  }
}else{
  document.body.classList.add('no-data');
  $('#gs-title').textContent='Der Ebenholz-Gutschein';
  $('#gs-sub').textContent='Ein Stück Kunst, das bleibt. Ohne Ablaufdatum, bei allen unseren Artists einlösbar.';
}

/* ---------- 3D-Bewegung ---------- */
const S={ry:0,rx:8,open:0}, T={ry:0,rx:8,open:0};
let mode='idle', t0=performance.now(), dragging=false, last=0;
function apply(){
  scene.style.setProperty('--ry',S.ry.toFixed(2)+'deg');
  scene.style.setProperty('--rx',S.rx.toFixed(2)+'deg');
  scene.style.setProperty('--open',S.open.toFixed(4));
  const a=((S.ry%360)+540)%360-180; // -180..180
  card.style.setProperty('--shine',(-120+Math.min(1,Math.abs(a)/80)*240).toFixed(1)+'%'); // Glanz nur beim Drehen
  $('#gs-open').textContent=T.open>.5?'Zuklappen':'Gutschein öffnen';
}
const ease=x=>1-Math.pow(1-x,3);
function frame(now){
  const dt=Math.min(.05,(now-(last||now))/1000); last=now;
  const t=(now-t0)/1000;
  if(mode==='intro'){
    const k=Math.min(1,t/1.8);
    S.ry=-540*(1-ease(k)); S.rx=8+14*(1-ease(k));
    if(k>=1){mode='idle';T.ry=0;T.rx=8;if(data){T.open=1;}}
  }else{
    if(!dragging){
      const sway=T.open>.5?0:Math.sin(t*.9)*9;
      const tilt=Math.sin(t*.6)*2.5;
      S.ry+=(T.ry+sway-S.ry)*Math.min(1,dt*4);
      S.rx+=(T.rx+tilt-S.rx)*Math.min(1,dt*4);
    }
    S.open+=(T.open-S.open)*Math.min(1,dt*3.2);
  }
  apply();
  requestAnimationFrame(frame);
}
function snapFront(){T.ry=Math.round(S.ry/360)*360}
function toggleOpen(){
  if(T.open>.5){T.open=0;}
  else{snapFront();T.rx=8;T.open=1;}
}
$('#gs-open').addEventListener('click',toggleOpen);
$('#gs-turn').addEventListener('click',()=>{
  if(T.open>.5){T.open=0;setTimeout(()=>{T.ry=Math.round(S.ry/180)*180+180},500);}
  else T.ry=Math.round(T.ry/180)*180+180;
});

// Ziehen mit Maus oder Finger (Pointer Events, Wischen nach oben/unten scrollt weiter)
let sx=0,sy=0,ry0=0,rx0=0,moved=false,pid=null;
scene.addEventListener('pointerdown',e=>{
  pid=e.pointerId;sx=e.clientX;sy=e.clientY;ry0=S.ry;rx0=S.rx;moved=false;dragging=true;mode='idle';
  scene.classList.add('drag');
});
scene.addEventListener('pointermove',e=>{
  if(!dragging||e.pointerId!==pid) return;
  const dx=e.clientX-sx, dy=e.clientY-sy;
  if(!moved&&Math.hypot(dx,dy)>6){moved=true;try{scene.setPointerCapture(pid)}catch(_){}}
  if(!moved) return;
  S.ry=ry0+dx*.45; S.rx=Math.max(-25,Math.min(35,rx0-dy*.2));
});
function end(e){
  if(!dragging||e.pointerId!==pid) return;
  dragging=false;scene.classList.remove('drag');
  if(!moved){toggleOpen();return;}
  if(T.open>.5&&Math.abs(((S.ry%360)+540)%360-180)<120){T.open=0;}
  T.ry=Math.round(S.ry/180)*180; T.rx=8;
}
scene.addEventListener('pointerup',end);
scene.addEventListener('pointercancel',e=>{if(e.pointerId===pid){dragging=false;scene.classList.remove('drag');T.ry=Math.round(S.ry/180)*180;T.rx=8;}});
scene.addEventListener('contextmenu',e=>e.preventDefault());
scene.tabIndex=0;
scene.addEventListener('keydown',e=>{
  if(e.key==='Enter'||e.key===' '){e.preventDefault();toggleOpen();}
  if(e.key==='ArrowLeft'){T.open=0;T.ry-=180;}
  if(e.key==='ArrowRight'){T.open=0;T.ry+=180;}
});

/* ---------- Knöpfe ---------- */
const status=$('#gs-status');
$('#gs-print').addEventListener('click',()=>window.print());
$('#gs-copy').addEventListener('click',async()=>{
  try{await navigator.clipboard.writeText(location.href);status.textContent='Link kopiert.';}
  catch(e){status.textContent='Kopieren ging nicht. Einfach die Adresse oben im Browser kopieren.';}
});

/* ---------- Start ---------- */
if(film){
  // Für Vorschaubilder: Bewegung von außen steuern
  window.gsSet=(ry,rx,open)=>{S.ry=ry;S.rx=rx;S.open=open;T.ry=ry;T.rx=rx;T.open=open;apply();};
  apply();
}else{
  if(reduce){ if(data){S.open=T.open=1;} apply(); }
  else{ mode='intro'; t0=performance.now(); }
  if(!reduce) requestAnimationFrame(frame);
  else { // ruhige Variante: nur weich nachführen
    const calm=()=>{S.ry+=(T.ry-S.ry)*.2;S.rx+=(T.rx-S.rx)*.2;S.open+=(T.open-S.open)*.2;apply();requestAnimationFrame(calm)};
    requestAnimationFrame(calm);
  }
}
})();
