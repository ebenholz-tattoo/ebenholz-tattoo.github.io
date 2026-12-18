/* Virtueller Gutschein: liest die Angaben aus dem Link (#g=…), zeigt die Karte in 3D.
   Die Angaben stehen nur im Link hinter dem #, sie gehen nie an den Server. */
(function(){
'use strict';
const $=s=>document.querySelector(s);
const scene=$('#gs-scene'), card=$('#gs-card');
const film=/[?&]film\b/.test(location.search);
const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;

/* ---------- Angaben aus dem Link ---------- */
const KEYS=['n','w','f','v','d','m','x','c']; // x=1: vom Käufer verschenkt, c: Prüfcode aus dem Werkzeug des Ateliers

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
    d={};KEYS.forEach(k=>{if(p.get(k))d[k]=p.get(k)});
  }
  if(!d||typeof d!=='object') return null;
  const clean={};
  for(const k of KEYS) if(d[k]!=null&&String(d[k]).trim()) clean[k]=String(d[k]).trim().slice(0,k==='m'?220:60);
  return Object.keys(clean).length?clean:null;
}
let data=readData();
function fmtDate(s){const m=/^(\d{4})-(\d{2})-(\d{2})$/.exec(s||'');return m?`${m[3]}.${m[2]}.${m[1]}`:(s||'')}
function fmtVal(s){return String(s||'').replace(/\s*(€|eur|euro)\s*$/i,'')}

function el(tag,cls,text){const e=document.createElement(tag);if(cls)e.className=cls;if(text!=null)e.textContent=text;return e}

function encode(d){
  const o={};for(const k of KEYS) if(d[k]) o[k]=d[k];
  const bytes=new TextEncoder().encode(JSON.stringify(o));let bin='';bytes.forEach(c=>bin+=String.fromCharCode(c));
  return location.origin+location.pathname+'#g='+btoa(bin).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');
}
function render(){
  document.querySelectorAll('.gs-ov').forEach(e=>e.remove());
  const facts=$('#gs-facts');facts.textContent='';
  if(!data){
    document.body.classList.add('no-data');
    $('#gs-title').textContent='Der Ebenholz-Gutschein';
    $('#gs-sub').textContent='Ein Stück Kunst, das bleibt. Ohne Ablaufdatum, bei allen unseren Artists einlösbar.';
    return;
  }
  const val=fmtVal(data.w), date=fmtDate(data.d);
  document.querySelectorAll('[data-face="bot"]').forEach(f=>{
    if(val) f.appendChild(el('span','gs-ov amt',val));
    if(data.f) f.appendChild(el('span','gs-ov ln f1',data.f));
    if(data.v) f.appendChild(el('span','gs-ov ln f2',data.v));
    if(date) f.appendChild(el('span','gs-ov ln f3',date));
    if(data.n){const n=el('span','gs-ov nr','Gutschein-Nr.');n.appendChild(el('b',null,data.n));if(data.c){n.appendChild(el('em',null,'Prüfcode '+data.c));}f.appendChild(n);}
    f.appendChild(el('span','gs-ov dig','Digital gültig'));
  });
  if(data.m) document.querySelectorAll('[data-face="top"]').forEach(f=>f.appendChild(el('span','gs-ov ded',data.m)));
  // Überschrift: Käufer sieht „Danke“, Beschenkte sehen, von wem er ist
  $('#gs-title').textContent=data.f?`Ein Gutschein für ${data.f}`:'Danke für deinen Kauf!';
  $('#gs-sub').textContent=data.x
    ? (data.v?`${data.v} schenkt dir ein Tattoo im Ebenholz. Ein Stück Kunst, das bleibt.`:'Hier ist dein Tattoo-Gutschein vom Ebenholz. Ein Stück Kunst, das bleibt.')
    : (data.v?`Danke für deinen Kauf, ${data.v}! Hier ist der Tattoo-Gutschein. Er ist digital genauso gültig wie die gedruckte Karte.`
             :'Hier ist dein Tattoo-Gutschein. Er ist digital genauso gültig wie die gedruckte Karte.');
  [['Wert',val?val+' €':''],['Gutschein-Nr.',data.n],['Prüfcode',data.c],['Für',data.f],['Von',data.v],['Ausgestellt am',date]].forEach(([k,v])=>{
    if(!v) return; const d=el('div');d.appendChild(el('dt',null,k));d.appendChild(el('dd',null,v));facts.appendChild(d);
  });
  if(data.n){
    $('#gs-wa').href='https://wa.me/491778033553?text='+encodeURIComponent(`Hallo! Ich habe einen Ebenholz-Gutschein (Nr. ${data.n}) und möchte gern einen Termin anfragen.`);
  }
  // Frage „für mich oder verschenken?“ nur für Käufer, solange noch nicht verschenkt
  $('#gs-who').hidden=!!data.x;
}
render();

/* ---------- Für mich oder verschenken ---------- */
const who=$('#gs-who'), form=$('#gs-gift'), share=$('#gs-share');
const keep={...(data||{})};
$('#gs-me').addEventListener('click',()=>{
  form.hidden=true;share.hidden=true;$('#gs-me-ok').hidden=false;
  $('#gs-me').setAttribute('aria-pressed','true');$('#gs-give').setAttribute('aria-pressed','false');
});
$('#gs-give').addEventListener('click',()=>{
  $('#gs-me-ok').hidden=true;form.hidden=false;
  $('#gs-give').setAttribute('aria-pressed','true');$('#gs-me').setAttribute('aria-pressed','false');
  $('#gs-gf').value=keep.x?keep.f||'':'';$('#gs-gv').value=keep.v||'';$('#gs-gm').value=keep.m||'';
  $('#gs-gf').focus();showOpen();
});
function draft(){return {...keep,f:$('#gs-gf').value.trim().slice(0,40),v:$('#gs-gv').value.trim().slice(0,40),m:$('#gs-gm').value.trim().slice(0,160),x:'1'}}
form.addEventListener('input',()=>{data=draft();render();$('#gs-who').hidden=false;share.hidden=true;showOpen();});
form.addEventListener('submit',e=>{
  e.preventDefault();
  if(!$('#gs-gf').value.trim()){$('#gs-gf').focus();return;}
  data=draft();render();$('#gs-who').hidden=false;
  const url=encode(data);
  $('#gs-glink').textContent=url;
  const msg=`${data.v?data.v+' schenkt dir':'Für dich:'} einen Tattoo-Gutschein vom Ebenholz in Leipzig 🖤 Hier kannst du ihn öffnen: ${url}`;
  $('#gs-sw').href='https://wa.me/?text='+encodeURIComponent(msg);
  $('#gs-sm').href='mailto:?subject='+encodeURIComponent('Ein Tattoo-Gutschein für dich 🖤')+'&body='+encodeURIComponent(msg);
  share.hidden=false;share.dataset.url=url;share.dataset.msg=msg;
  $('#gs-sn').hidden=!navigator.share;
  share.scrollIntoView({behavior:reduce?'auto':'smooth',block:'nearest'});
});
$('#gs-sc').addEventListener('click',async()=>{
  try{await navigator.clipboard.writeText(share.dataset.url);$('#gs-sst').textContent='Geschenk-Link kopiert.';}
  catch(e){$('#gs-sst').textContent='Kopieren ging nicht, bitte den Link oben markieren.';}
});
$('#gs-sn').addEventListener('click',async()=>{
  try{await navigator.share({title:'Ein Tattoo-Gutschein für dich',text:share.dataset.msg});}catch(e){}
});

/* ---------- 3D-Bewegung ----------
   Endlosschleife: zeigen, aufklappen, offen halten, zuklappen, umdrehen, zurück.
   Alles zeitbasiert mit weichen Kurven, damit nichts ruckelt. Anfassen pausiert die Schleife. */
const sine=x=>.5-.5*Math.cos(Math.PI*x);                 // weich rein und raus
const ease=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;       // für Tweens
const lerp=(a,b,k)=>a+(b-a)*k;
// Abschnitte: [Dauer, von, bis] für ry, rx, open
const SEG=[
 [1.6,{ry:0,rx:9,open:0},{ry:-10,rx:9,open:0}],
 [1.8,{ry:-10,rx:9,open:0},{ry:0,rx:14,open:1}],
 [2.8,{ry:0,rx:14,open:1},{ry:0,rx:14,open:1}],
 [1.6,{ry:0,rx:14,open:1},{ry:0,rx:9,open:0}],
 [1.7,{ry:0,rx:9,open:0},{ry:180,rx:9,open:0}],
 [1.6,{ry:180,rx:9,open:0},{ry:180,rx:9,open:0}],
 [1.7,{ry:180,rx:9,open:0},{ry:360,rx:9,open:0}]
];
const LOOP=SEG.reduce((s,x)=>s+x[0],0);
function pose(t){
 t=((t%LOOP)+LOOP)%LOOP;
 for(const [d,f,to] of SEG){
  if(t<=d){const k=sine(t/d);
   const p={ry:lerp(f.ry,to.ry,k),rx:lerp(f.rx,to.rx,k),open:lerp(f.open,to.open,k)};
   if(!film&&f.open===1&&to.open===1) p.ry+=Math.sin(t/d*Math.PI*2)*3; // ganz leichtes Atmen, wenn offen
   return p;}
  t-=d;
 }
 return {ry:0,rx:9,open:0};
}
const S={ry:0,rx:9,open:0};
let mode='loop', loopStart=performance.now(), tw=null, dragging=false, idleTimer=0, blend=null;
function apply(){
 scene.style.setProperty('--ry',S.ry.toFixed(2)+'deg');
 scene.style.setProperty('--rx',S.rx.toFixed(2)+'deg');
 scene.style.setProperty('--open',S.open.toFixed(4));
 scene.style.setProperty('--shade',Math.sin(Math.PI*Math.min(1,Math.max(0,S.open))).toFixed(3));
 const a=((S.ry%360)+540)%360-180;
 card.style.setProperty('--shine',(-120+Math.min(1,Math.abs(a)/80)*240).toFixed(1)+'%'); // Glanz nur beim Drehen
 $('#gs-open').textContent=(tw?tw.to.open:S.open)>.5?'Zuklappen':'Gutschein öffnen';
}
function tween(to,dur){mode='tween';tw={from:{...S},to:{...S,...to},t0:performance.now(),dur:dur*1000};pauseLoop();}
function pauseLoop(){clearTimeout(idleTimer);idleTimer=setTimeout(resumeLoop,9000);}
function resumeLoop(){ // weich zurück in die Schleife, beim Startbild
 S.ry=((S.ry%360)+360)%360; if(S.ry>180) S.ry-=360;
 blend={from:{...S},t0:performance.now()};mode='loop';loopStart=performance.now();
}
function frame(now){
 if(mode==='loop'){
  const p=pose((now-loopStart)/1000);
  if(blend){const k=ease(Math.min(1,(now-blend.t0)/1200));
   for(const key in p) p[key]=lerp(blend.from[key],p[key],k); if(k>=1) blend=null;}
  Object.assign(S,p);
 }else if(mode==='tween'){
  const k=ease(Math.min(1,(now-tw.t0)/tw.dur));
  for(const key of ['ry','rx','open']) S[key]=lerp(tw.from[key],tw.to[key],k);
  if(k>=1){tw=null;mode='hold';}
 }
 apply();
 requestAnimationFrame(frame);
}
const front=()=>Math.round(S.ry/360)*360;
function showOpen(){ if(mode==='loop'||S.open<.95||Math.abs(S.ry-front())>2) tween({open:1,rx:14,ry:front()},1.2); else pauseLoop(); }
function toggleOpen(){
 if(S.open>.5||(tw&&tw.to.open>.5)) tween({open:0,rx:9},1.4);
 else tween({open:1,rx:14,ry:front()},1.6);
}
$('#gs-open').addEventListener('click',toggleOpen);
$('#gs-turn').addEventListener('click',()=>{
 const base=Math.round(S.ry/180)*180;
 if(S.open>.05) tween({open:0,rx:9,ry:base+180},1.8); else tween({ry:base+180,rx:9},1.4);
});

// Ziehen mit Maus oder Finger (Wischen nach oben/unten scrollt die Seite weiter)
let sx=0,sy=0,ry0=0,rx0=0,moved=false,pid=null;
scene.addEventListener('pointerdown',e=>{
 pid=e.pointerId;sx=e.clientX;sy=e.clientY;moved=false;dragging=true;
});
scene.addEventListener('pointermove',e=>{
 if(!dragging||e.pointerId!==pid) return;
 const dx=e.clientX-sx, dy=e.clientY-sy;
 if(!moved&&Math.abs(dx)>8&&Math.abs(dx)>Math.abs(dy)){
  moved=true;try{scene.setPointerCapture(pid)}catch(_){}
  mode='drag';tw=null;blend=null;ry0=S.ry;rx0=S.rx;sx=e.clientX;sy=e.clientY;scene.classList.add('drag');pauseLoop();
  if(S.open>.05) tween({open:0},.6), mode='drag';
  return;
 }
 if(!moved) return;
 S.ry=ry0+(e.clientX-sx)*.5; S.rx=Math.max(-20,Math.min(30,rx0-(e.clientY-sy)*.15));
 if(tw){const k=ease(Math.min(1,(performance.now()-tw.t0)/tw.dur));S.open=lerp(tw.from.open,0,k);if(k>=1)tw=null;}
});
function end(e){
 if(!dragging||e.pointerId!==pid) return;
 dragging=false;scene.classList.remove('drag');
 if(!moved){toggleOpen();return;}
 tween({ry:Math.round(S.ry/180)*180,rx:9,open:0},.9);
}
scene.addEventListener('pointerup',end);
scene.addEventListener('pointercancel',e=>{if(e.pointerId===pid){dragging=false;scene.classList.remove('drag');if(moved)tween({ry:Math.round(S.ry/180)*180,rx:9,open:0},.9);}});
scene.addEventListener('contextmenu',e=>e.preventDefault());
scene.tabIndex=0;
scene.addEventListener('keydown',e=>{
 if(e.key==='Enter'||e.key===' '){e.preventDefault();toggleOpen();}
 if(e.key==='ArrowLeft') tween({open:0,ry:Math.round(S.ry/180)*180-180},1.4);
 if(e.key==='ArrowRight') tween({open:0,ry:Math.round(S.ry/180)*180+180},1.4);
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
  window.gsSet=(ry,rx,open)=>{S.ry=ry;S.rx=rx;S.open=open;apply();};
  window.gsAt=t=>{Object.assign(S,pose(t));apply();};
  window.gsLoop=LOOP;
  apply();
}else if(reduce){
  // ruhige Variante: aufgeklappt stehen lassen, nur auf Knopfdruck bewegen
  Object.assign(S,{ry:0,rx:9,open:data?1:0});mode='hold';apply();requestAnimationFrame(frame);
}else{
  // Beim Start erst kurz zeigen; mit Angaben gleich aufklappen
  loopStart=performance.now()-(data?1.2:0)*1000;
  requestAnimationFrame(frame);
}
})();
