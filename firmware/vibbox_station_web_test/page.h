// The web page for the wireless test. Plain HTML + JavaScript, no internet needed.
#pragma once
const char PAGE[] PROGMEM = R"HTML(<!DOCTYPE html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>VibBox wireless test</title>
<style>
body{font-family:-apple-system,Segoe UI,Roboto,sans-serif;margin:0;background:#f4f5f7;color:#1d2330}
header{display:flex;align-items:center;justify-content:space-between;padding:12px 16px;background:#fff;border-bottom:1px solid #e3e6eb}
h1{font-size:18px;margin:0;font-weight:600}
.pill{padding:4px 10px;border-radius:12px;font-size:13px;font-weight:600}
.live{background:#e3f6ea;color:#17703b}.wait{background:#fff3dc;color:#8a5a00}.dead{background:#fde7e7;color:#a12626}
main{padding:12px;max-width:980px;margin:auto}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:10px}
.card{background:#fff;border:1px solid #e3e6eb;border-radius:10px;padding:12px}
.lab{font-size:12px;color:#667;margin-bottom:4px}.big{font-size:22px;font-weight:600}.sm{font-size:13px;color:#445}
.ok{color:#17703b}.bad{color:#a12626}.warn{color:#8a5a00}
table{width:100%;border-collapse:collapse;font-size:14px}td,th{padding:3px 4px;text-align:right}th:first-child,td:first-child{text-align:left}
canvas{width:100%;height:180px;display:block}
.bar{height:12px;background:#e9ecf1;border-radius:6px;overflow:hidden}.bar div{height:100%;background:#2f6fde;width:0}
.key span{display:inline-block;margin-right:12px;font-size:12px}.key i{display:inline-block;width:10px;height:3px;margin-right:4px;vertical-align:middle}
.tips{font-size:13px;color:#556;line-height:1.5}
</style></head><body>
<header><h1>VibBox wireless test</h1><span id="st" class="pill wait">waiting</span></header>
<main>
<div class="grid">
 <div class="card"><div class="lab">Last block</div><div class="big" id="blk">-</div><div class="sm" id="pk">-</div></div>
 <div class="card"><div class="lab">Signal</div><div class="big" id="sig">-</div><div class="sm" id="sigw">-</div></div>
 <div class="card"><div class="lab">Data check</div><div class="big" id="chk">-</div><div class="sm">probe and station numbers must be the same</div></div>
 <div class="card"><div class="lab">So far</div><div class="big" id="tot">-</div><div class="sm" id="tot2">-</div></div>
</div>
<div class="grid" style="margin-top:10px">
 <div class="card"><div class="lab">Vibration level (RMS, g)</div>
  <table><tr><th></th><th>x</th><th>y</th><th>z</th></tr>
  <tr><td>station</td><td id="hx">-</td><td id="hy">-</td><td id="hz">-</td></tr>
  <tr><td>probe</td><td id="px">-</td><td id="py">-</td><td id="pz">-</td></tr></table>
  <div style="margin-top:8px" class="bar"><div id="lvl"></div></div><div class="sm" id="lvlt" style="margin-top:4px">-</div></div>
 <div class="card"><div class="lab">Biggest peak</div><div class="big" id="peak">-</div><div class="sm" id="fs">-</div></div>
</div>
<div class="card" style="margin-top:10px"><div class="lab">Last 60 blocks: packets lost on the way (bars, before resend) and signal (line)</div>
 <canvas id="ch"></canvas><div class="key"><span><i style="background:#2fa463"></i>none lost</span><span><i style="background:#e0a019"></i>some lost, sent again</span><span><i style="background:#d33"></i>block failed</span><span><i style="background:#2f6fde"></i>signal dBm</span></div></div>
<div class="card" style="margin-top:10px"><div class="lab">Waveform, first 0.13 s of the last block (g against seconds)</div>
 <canvas id="cw"></canvas><div class="key"><span><i style="background:#d9480f"></i>x</span><span><i style="background:#2f9e44"></i>y</span><span><i style="background:#1c7ed6"></i>z</span></div></div>
<div class="card" style="margin-top:10px"><div class="lab">Spectrum of the last block (peak g against Hz)</div>
 <canvas id="cs"></canvas><div class="key"><span><i style="background:#d9480f"></i>x</span><span><i style="background:#2f9e44"></i>y</span><span><i style="background:#1c7ed6"></i>z</span></div></div>
<div class="card tips" style="margin-top:10px"><b>Try:</b> tap the sensor (the level jumps), hold it on a fan or a phone on vibrate (the peak shows its speed),
walk away with the probe on a power bank (watch the signal and the bars).<br>
<b>Good:</b> MATCH every block, red bars never, signal -40 to -70 dBm. About -80 is weak, below -90 it drops out.</div>
</main>
<script>
const C=['#d9480f','#2f9e44','#1c7ed6'];let lastBlock=-1;
function $(i){return document.getElementById(i)}
function fit(c){const r=window.devicePixelRatio||1,w=c.clientWidth,h=c.clientHeight;c.width=w*r;c.height=h*r;const g=c.getContext('2d');g.setTransform(r,0,0,r,0,0);return [g,w,h]}
function axes(g,w,h,x0,x1,y0,y1,xl,yl){g.clearRect(0,0,w,h);g.strokeStyle='#d5d9e0';g.fillStyle='#667';g.font='11px sans-serif';g.lineWidth=1;
 const L=44,R=8,T=8,B=20,W=w-L-R,H=h-T-B;
 for(let i=0;i<=4;i++){const y=T+H*i/4;g.beginPath();g.moveTo(L,y);g.lineTo(L+W,y);g.stroke();const v=y1-(y1-y0)*i/4;g.fillText(Math.abs(v)<10?v.toFixed(Math.abs(y1-y0)<0.1?3:2):v.toFixed(0),2,y+4)}
 for(let i=0;i<=5;i++){const x=L+W*i/5,v=x0+(x1-x0)*i/5;g.textAlign=i==0?'left':i==5?'right':'center';g.fillText((x1<10?v.toFixed(2):v.toFixed(0))+(i==5&&xl?' '+xl:''),x,h-5)}
 g.textAlign='left';return {X:v=>L+(v-x0)/(x1-x0)*W,Y:v=>T+(y1-v)/(y1-y0)*H,L,T,W,H}}
function line(g,a,xs,ys,col){g.strokeStyle=col;g.lineWidth=1.3;g.beginPath();for(let i=0;i<xs.length;i++){const x=a.X(xs[i]),y=a.Y(ys[i]);i?g.lineTo(x,y):g.moveTo(x,y)}g.stroke()}
function drawHist(d){const[g,w,h]=fit($('ch'));const H=d.hist;const n=60;const a=axes(g,w,h,0,n,0,Math.max(5,...H.map(e=>e.lost)),'blocks','');
 const bw=a.W/n;H.forEach((e,i)=>{g.fillStyle=e.ok?(e.lost?'#e0a019':'#2fa463'):'#d33';const v=e.ok?Math.max(e.lost,0.15):Math.max(5,...H.map(q=>q.lost));const y=a.Y(v);g.fillRect(a.X(i)+1,y,bw-2,a.T+a.H-y)});
 const R=H.filter(e=>e.rssi<0);if(R.length){g.strokeStyle='#2f6fde';g.lineWidth=1.5;g.beginPath();H.forEach((e,i)=>{if(e.rssi>=0)return;const y=a.T+a.H*(-e.rssi-30)/70;const x=a.X(i)+bw/2;g.lineTo(x,Math.min(a.T+a.H,Math.max(a.T,y)))});g.stroke();
 g.fillStyle='#2f6fde';g.fillText('-30 dBm',w-52,a.T+10);g.fillText('-100',w-34,a.T+a.H-2)}}
function drawPlot(p){let[g,w,h]=fit($('cw'));let mx=1e-4;p.wave.forEach(s=>s.forEach(v=>mx=Math.max(mx,Math.abs(v/p.lsb))));mx*=1.1;
 const n=p.wave[0].length,t=[...Array(n).keys()].map(i=>i/p.fs);let a=axes(g,w,h,0,t[n-1],-mx,mx,'s','');p.wave.forEach((s,k)=>line(g,a,t,s.map(v=>v/p.lsb),C[k]));
 [g,w,h]=fit($('cs'));let sm=1e-4;p.spec.forEach(s=>s.forEach(v=>sm=Math.max(sm,v)));sm*=1.1;const m=p.spec[0].length,f=[...Array(m).keys()].map(i=>i*p.df);
 a=axes(g,w,h,0,f[m-1],0,sm,'Hz','');p.spec.forEach((s,k)=>line(g,a,f,s,C[k]))}
function set(i,t,c){const e=$(i);e.textContent=t;if(c!==undefined)e.className='big '+c}
async function tick(){try{const d=await (await fetch('/data',{cache:'no-store'})).json();
 const st=$('st');if(!d.haveProbe){st.textContent='waiting for the probe';st.className='pill wait'}else if(d.ageMs>5000){st.textContent='no data for '+Math.round(d.ageMs/1000)+' s';st.className='pill dead'}else{st.textContent='live';st.className='pill live'}
 if(d.valid){set('blk','#'+d.block);$('pk').textContent=d.got+' / '+d.total+' packets'+(d.lostFirst>0?', '+d.lostFirst+' lost and sent again':', none lost');
  if(d.rssi<0){set('sig',d.rssi+' dBm',d.rssi>-70?'ok':d.rssi>-85?'warn':'bad');$('sigw').textContent=d.rssi>-70?'good':d.rssi>-85?'weak':'very weak'}else{set('sig','n/a');$('sigw').textContent='needs ESP32 board version 3.x'}
  set('chk',d.match?'MATCH':'DIFFERENT',d.match?'ok':'bad');
  set('tot',d.ok+' ok, '+d.failed+' failed',d.failed?'warn':'ok');$('tot2').textContent=d.lostPct.toFixed(2)+' % packets lost before resend, '+d.badChecks+' bad checks';
  ['x','y','z'].forEach((k,i)=>{$('h'+k).textContent=d.rmsHere[i].toFixed(4);$('p'+k).textContent=d.rmsProbe[i].toFixed(4)});
  const L=Math.hypot(...d.rmsHere);$('lvl').style.width=Math.min(100,L/0.5*100)+'%';$('lvlt').textContent='total '+L.toFixed(3)+' g (bar full = 0.5 g)';
  set('peak',d.peakF.toFixed(1)+' Hz');$('fs').textContent='on the '+'xyz'[d.peakAxis]+' axis, '+d.peakA.toFixed(4)+' g peak | '+d.fs.toFixed(0)+' readings/s';
  drawHist(d);if(d.block!==lastBlock){lastBlock=d.block;const p=await (await fetch('/plot',{cache:'no-store'})).json();if(p.wave)drawPlot(p)}}
 }catch(e){const st=$('st');st.textContent='page lost the station';st.className='pill dead'}}
setInterval(tick,1000);tick();
</script></body></html>)HTML";
