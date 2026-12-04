"""Build the self-contained two-conductor line and TDR staircase activity.

Follows the transient series of 06_00_transmission_line: a unit step launched
into a uniform line of length L, reflected at the load with r_L and again at
the source with r_s, decaying by exp(-sqrt(mu/eps) sigma L) each round trip.
The bounce diagram and the staircase are two views of the same series.

Hand-written SVG and JS, no external scripts and no network requests.
"""
from pathlib import Path
import html

ROOT = Path(__file__).resolve().parents[1]

STYLE = r'''
*{box-sizing:border-box}body{margin:0;padding:14px;background:white;color:#253a46;font:15px system-ui,sans-serif;line-height:1.5}
h2{font-size:21px;margin:0 0 8px}h3{font-size:17px;margin:18px 0 6px}p{margin:8px 0}
.controls{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px 14px;margin:14px 0}
label{display:block;font-weight:600}output{display:block;font-weight:400;font-variant-numeric:tabular-nums}
input[type=range],select{width:100%;accent-color:#007fa8}
select,button{font:inherit;color:inherit;background:white;border:1px solid #78909b;border-radius:4px;padding:6px 10px}
.actions{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0}
.summary{background:#f2f7fa;padding:10px 12px;margin:12px 0;font-variant-numeric:tabular-nums}
.legend,.hint{font-size:14px;color:#435963}
.down{color:#007fa8}.up{color:#b65e22}
.key{display:inline-block;width:20px;border-top:3px solid;vertical-align:middle;margin-right:4px}
svg.plot{display:block;width:100%;max-width:760px;height:auto;margin:0 auto;overflow:visible}
table{width:100%;max-width:760px;margin:0 auto;border-collapse:collapse;font-variant-numeric:tabular-nums}
th,td{padding:5px 9px;text-align:right;border-bottom:1px solid #d8e2e8}th:first-child,td:first-child{text-align:left}
button:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid #007fa8;outline-offset:3px}
@media(max-width:680px){.controls{grid-template-columns:1fr 1fr}body{font-size:14px}}
'''

BODY = r'''
<h2>One step in, a staircase back</h2>
<p>A unit step is launched into a two-wire line of length <em>L</em> buried in soil. It reflects at the far
end with <span class="up">r<sub>L</sub></span>, returns, reflects again at the generator with
<span class="down">r<sub>s</sub></span>, and keeps going. Every round trip adds one tread to the voltage
measured at the input.</p>

<div class="controls">
<label>Soil permittivity &epsilon;<sub>r</sub><output id="er-out"></output>
  <input id="er" type="range" min="1" max="40" step="0.5" value="6" aria-label="Relative permittivity of the soil"></label>
<label>Soil conductivity &sigma; [S/m]<output id="sg-out"></output>
  <input id="sg" type="range" min="0" max="100" step="1" value="2" aria-label="Soil conductivity in siemens per metre"></label>
<label>Line length L [m]<output id="L-out"></output>
  <input id="L" type="range" min="0.05" max="1" step="0.01" value="0.3" aria-label="Length of the line in metres"></label>
<label>Source impedance Z<sub>s</sub> [&Omega;]<output id="zs-out"></output>
  <input id="zs" type="range" min="10" max="400" step="1" value="50" aria-label="Source impedance in ohms"></label>
<label>Load at z = L<select id="load">
  <option value="open">open circuit, r_L = +1</option>
  <option value="short">short circuit, r_L = &minus;1</option>
  <option value="match">matched, Z_L = Z_0, r_L = 0</option>
  <option value="100">resistor, Z_L = 100 &Omega;</option>
</select></label>
<label>Wire geometry<select id="geo">
  <option value="0.03,0.001">d = 30 mm, a = 1 mm</option>
  <option value="0.05,0.001">d = 50 mm, a = 1 mm</option>
  <option value="0.02,0.002">d = 20 mm, a = 2 mm</option>
</select></label>
</div>
<div class="actions">
  <button id="match-src" type="button">Match the generator to the line</button>
  <button id="evert" type="button">The chapter's example</button>
  <button id="reset" type="button">Reset</button>
</div>

<div class="summary" aria-live="polite"><div id="line1"></div><div id="line2"></div></div>

<h3>Where each tread comes from</h3>
<p class="legend"><span class="down"><span class="key"></span>travelling towards the load</span> &middot;
<span class="up"><span class="key"></span>travelling back to the generator</span>. Time runs downwards, and each
number is the wave amplitude in volts where that leg arrives.</p>
<svg id="bounce" class="plot" role="img" aria-label="Bounce diagram of the line, position across and time downwards, showing the wave zig-zagging between the generator and the load"></svg>

<h3>What the instrument records</h3>
<svg id="stair" class="plot" role="img" aria-label="Voltage measured at the input of the line against time, a staircase of treads one round trip wide"></svg>
<table aria-label="The first few treads"><thead><tr><th>after</th><th>riser [V]</th><th>level [V]</th></tr></thead><tbody id="rows"></tbody></table>
<p class="hint">Press <em>Match the generator to the line</em>: with r<sub>s</sub> = 0 nothing returns from the
generator, every multiple vanishes and the staircase collapses to a single step. That is the matched load of the
chapter, applied at the other end of the line.</p>
'''

JS = r'''
const $=s=>document.querySelector(s);
const EPS0=8.8541878128e-12, MU0=4*Math.PI*1e-7, C0=299792458;
const DOWN='#007fa8', UP='#b65e22', GREY='#5a6a72', INK='#253a46';
const NS='http://www.w3.org/2000/svg';
function el(p,n,a){const e=document.createElementNS(NS,n);for(const k in a)e.setAttribute(k,a[k]);p.appendChild(e);return e;}
function txt(p,x,y,s,a){const t=el(p,'text',Object.assign({x:x,y:y,fill:INK,'font-size':12},a||{}));t.textContent=s;return t;}
function clear(s){while(s.firstChild)s.removeChild(s.firstChild);}

function params(){
  const er=parseFloat($('#er').value), sg=parseFloat($('#sg').value)/1000,
        L=parseFloat($('#L').value),  Zs=parseFloat($('#zs').value);
  const [d,a]=$('#geo').value.split(',').map(Number);
  const G=Math.log(d/a)/Math.PI;
  const eta=Math.sqrt(MU0/(er*EPS0));
  const Z0=eta*G, cl=C0/Math.sqrt(er), T=2*L/cl;
  const rs=(Zs-Z0)/(Zs+Z0);
  const sel=$('#load').value;
  const rL = sel==='open' ? 1 : sel==='short' ? -1 : sel==='match' ? 0 : (100-Z0)/(100+Z0);
  const dec=Math.exp(-eta*sg*L);
  return {er,sg,L,Zs,G,Z0,cl,T,rs,rL,dec,V0:Z0/(Z0+Zs),eta};
}
function levels(p,n){
  const out=[p.V0]; let s=0;
  for(let m=0;m<n;m++){ s+=(1+p.rs)*p.rL*Math.pow(p.rs*p.rL,m)*Math.pow(p.dec,m+1); out.push(p.V0*(1+s)); }
  return out;
}

function drawBounce(p){
  const svg=$('#bounce'), W=760, H=400, Lm=112, R=112, T0=26, B=30;
  svg.setAttribute('viewBox',`0 0 ${W} ${H}`); clear(svg);
  const N=5, X=z=>Lm+(W-Lm-R)*z, Y=t=>T0+(H-T0-B)*t/N;
  el(svg,'line',{x1:X(0),y1:T0,x2:X(0),y2:H-B,stroke:INK,'stroke-width':1.8});
  el(svg,'line',{x1:X(1),y1:T0,x2:X(1),y2:H-B,stroke:INK,'stroke-width':1.8});
  txt(svg,X(0),T0-9,'generator  z = 0',{'text-anchor':'middle','font-size':12.5});
  txt(svg,X(1),T0-9,'load  z = L',{'text-anchor':'middle','font-size':12.5});
  for(let k=0;k<=N;k++){
    el(svg,'line',{x1:X(0),y1:Y(k),x2:X(1),y2:Y(k),stroke:'#e9f0f4','stroke-width':1});
    txt(svg,16,Y(k)+4,(k*p.T*1e9).toFixed(1),{fill:GREY,'font-size':11});
  }
  txt(svg,16,T0-9,'t [ns]',{fill:GREY,'font-size':11});
  const sq=Math.sqrt(p.dec);
  let amp=p.V0;
  for(let m=0;m<N;m++){
    if(Math.abs(amp)<2e-4){txt(svg,X(0.5),Y(m+0.3),'nothing left',{fill:GREY,'font-size':11.5,'text-anchor':'middle'});break;}
    const wdown=Math.max(1,2.8*Math.min(1,Math.abs(amp)/p.V0));
    el(svg,'line',{x1:X(0),y1:Y(m),x2:X(1),y2:Y(m+0.5),stroke:DOWN,'stroke-width':wdown});
    const atLoad=amp*sq;
    txt(svg,W-R+8,Y(m+0.5)+4,(atLoad>=0?'+':'')+atLoad.toFixed(3),{fill:DOWN,'font-size':11.5});
    if(Math.abs(p.rL)<1e-9){
      txt(svg,W-R+8,Y(m+0.5)+19,'absorbed, rₗ = 0',{fill:GREY,'font-size':11});break;}
    const back=atLoad*p.rL*sq;
    el(svg,'line',{x1:X(1),y1:Y(m+0.5),x2:X(0),y2:Y(m+1),stroke:UP,'stroke-width':
                   Math.max(1,2.8*Math.min(1,Math.abs(back)/p.V0))});
    txt(svg,Lm-8,Y(m+1)+4,(back>=0?'+':'')+back.toFixed(3),{fill:UP,'font-size':11.5,'text-anchor':'end'});
    if(m===0){
      txt(svg,W-R+8,Y(0.5)+19,'× rₗ',{fill:UP,'font-size':11});
      txt(svg,Lm-8,Y(1)+19,'× rₛ',{fill:DOWN,'font-size':11,'text-anchor':'end'});
    }
    amp=back*p.rs;
  }
}

function drawStair(p){
  const svg=$('#stair'), W=760, H=270, Lm=62, R=86, T0=16, B=40;
  svg.setAttribute('viewBox',`0 0 ${W} ${H}`); clear(svg);
  const N=8, lv=levels(p,N);
  let lo=Math.min(...lv), hi=Math.max(...lv);
  const pad=Math.max(0.04,(hi-lo)*0.18); lo-=pad; hi+=pad;
  const X=t=>Lm+(W-Lm-R)*t/N, Y=v=>T0+(H-T0-B)*(hi-v)/(hi-lo);
  el(svg,'line',{x1:Lm,y1:H-B,x2:W-R,y2:H-B,stroke:INK});
  el(svg,'line',{x1:Lm,y1:T0,x2:Lm,y2:H-B,stroke:INK});
  for(let k=0;k<=N;k++){
    el(svg,'line',{x1:X(k),y1:H-B,x2:X(k),y2:H-B+5,stroke:INK});
    txt(svg,X(k),H-B+18,(k*p.T*1e9).toFixed(1),{'text-anchor':'middle',fill:GREY,'font-size':11});
  }
  txt(svg,(Lm+W-R)/2,H-6,'time after the step [ns]',{'text-anchor':'middle',fill:GREY,'font-size':12.5});
  for(let i=0;i<=4;i++){
    const v=lo+(hi-lo)*i/4;
    el(svg,'line',{x1:Lm-5,y1:Y(v),x2:Lm,y2:Y(v),stroke:INK});
    txt(svg,Lm-9,Y(v)+4,v.toFixed(2),{'text-anchor':'end',fill:GREY,'font-size':11});
  }
  txt(svg,16,(T0+H-B)/2,'V(z = 0, t)  [V]',{'text-anchor':'middle',fill:GREY,'font-size':12.5,
      transform:`rotate(-90 16 ${(T0+H-B)/2})`});
  const vinf=p.V0*(1+(1+p.rs)*p.rL*p.dec/(1-p.rs*p.rL*p.dec));
  if(isFinite(vinf)&&vinf>lo&&vinf<hi){
    el(svg,'line',{x1:Lm,y1:Y(vinf),x2:W-R,y2:Y(vinf),stroke:'#EC6842','stroke-width':1,'stroke-dasharray':'2 3'});
    txt(svg,W-R+6,Y(vinf)+4,vinf.toFixed(3)+' V',{fill:'#EC6842','font-size':11});
  }
  let d='M'+X(0)+','+(H-B)+'L'+X(0)+','+Y(lv[0]);
  for(let k=1;k<=N;k++) d+='L'+X(k)+','+Y(lv[k-1])+'L'+X(k)+','+Y(lv[k]);
  d+='L'+X(N)+','+Y(lv[N]);
  el(svg,'path',{d:d,stroke:DOWN,'stroke-width':2.6,fill:'none','stroke-linejoin':'round'});
  const rows=$('#rows'); rows.innerHTML='';
  for(let k=1;k<=5;k++){
    const tr=document.createElement('tr');
    tr.innerHTML=`<th>${k} round trip${k>1?'s':''}, ${(k*p.T*1e9).toFixed(2)} ns</th>`+
      `<td>${(lv[k]-lv[k-1]>=0?'+':'')+(lv[k]-lv[k-1]).toFixed(4)}</td><td>${lv[k].toFixed(4)}</td>`;
    rows.appendChild(tr);
  }
}

function update(){
  const p=params();
  $('#er-out').textContent=p.er.toFixed(1);
  $('#sg-out').textContent=p.sg.toFixed(3);
  $('#L-out').textContent=p.L.toFixed(2);
  $('#zs-out').textContent=p.Zs.toFixed(0);
  drawBounce(p); drawStair(p);
  const ratio=p.rs*p.rL*p.dec;
  $('#line1').textContent=`Z₀ = ${p.Z0.toFixed(1)} Ω   (η = ${p.eta.toFixed(1)} Ω × geometry ${p.G.toFixed(3)})`
    +`   ·   2L/c = ${(p.T*1e9).toFixed(2)} ns   ·   first level Z₀/(Z₀+Zₛ) = ${p.V0.toFixed(3)} V`;
  $('#line2').textContent = Math.abs(p.rL)<1e-9
    ? `rₗ = 0: the load absorbs everything, so the line never answers and one step is all you see.`
    : Math.abs(p.rs)<2e-3
      ? `rₛ = ${p.rs.toFixed(3)}: the generator matches the line, so the first echo is also the last. One tread, one round trip, no multiples.`
      : `rₗ = ${p.rL.toFixed(3)}, rₛ = ${p.rs.toFixed(3)}, round-trip decay ${p.dec.toFixed(3)} → each riser is ${ratio.toFixed(3)} times the one before.`;
}
['er','sg','L','zs'].forEach(id=>$('#'+id).addEventListener('input',update));
['load','geo'].forEach(id=>$('#'+id).addEventListener('change',update));
$('#match-src').addEventListener('click',()=>{$('#zs').value=Math.round(params().Z0);update();});
$('#evert').addEventListener('click',()=>{$('#er').value=6;$('#sg').value=2;$('#L').value=0.3;
  $('#zs').value=50;$('#load').value='open';$('#geo').value='0.03,0.001';update();});
$('#reset').addEventListener('click',()=>{$('#er').value=6;$('#sg').value=2;$('#L').value=0.3;
  $('#zs').value=50;$('#load').value='open';$('#geo').value='0.03,0.001';update();});
window.addEventListener('resize',update); update();
function reportHeight(){parent.postMessage({type:'tdrline-height',height:Math.ceil(document.body.getBoundingClientRect().height)+4},'*');}
new ResizeObserver(reportHeight).observe(document.body); reportHeight();
'''


def build(root=ROOT):
    dest = root / 'interactives'
    dest.mkdir(exist_ok=True)
    title = 'The two-conductor line and its staircase'
    page = ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{title}</title><style>{STYLE}</style></head><body>'
            f'{BODY}<script>{JS}</script></body></html>')
    (dest / 'tdr_line.html').write_text(page)
    iframe = ('<iframe id="tdrline-activity" title="' + title
              + '" style="width:100%;height:1500px;border:0" sandbox="allow-scripts"'
              + ' loading="lazy" srcdoc="' + html.escape(page, quote=True) + '"></iframe>\n')
    # The sandbox gives srcdoc an opaque origin; validate the sending window.
    resize = ('''<script>(function(){const f=document.getElementById('tdrline-activity');'''
              '''window.addEventListener('message',function(e){if(e.source===f.contentWindow&&e.data'''
              '''&&e.data.type==='tdrline-height'&&Number.isFinite(e.data.height)){'''
              '''f.style.height=Math.max(600,Math.min(4000,e.data.height))+'px';}});})();</script>\n''')
    (dest / 'tdr_line_embed.html').write_text(iframe + resize)


if __name__ == '__main__':
    build()
    print('wrote interactives/tdr_line.html and tdr_line_embed.html')
