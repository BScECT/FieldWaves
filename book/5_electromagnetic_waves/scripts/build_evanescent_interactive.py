"""Build the self-contained critical-angle and evanescent-wave activity for Lab 4.

Peak electric amplitudes, the book's e^{+j omega t} convention, and the same
positive tangential V basis as 05_04. SVG plots resize with the iframe; no
external scripts and no network requests.
"""
from pathlib import Path
import html

ROOT = Path(__file__).resolve().parents[1]

STYLE = r'''
*{box-sizing:border-box}body{margin:0;padding:14px;background:white;color:#253a46;font:15px system-ui,sans-serif;line-height:1.5}
h2{font-size:21px;margin:0 0 8px}h3{font-size:17px;margin:16px 0 6px}p{margin:8px 0}
.controls{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin:14px 0}
label{display:block;font-weight:600}output{display:block;font-weight:400;font-variant-numeric:tabular-nums}
input[type=range],select{width:100%;accent-color:#007fa8}select,button{font:inherit;color:inherit;background:white;border:1px solid #78909b;border-radius:4px;padding:6px 10px}
.actions{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0}
.summary{background:#f2f7fa;padding:10px 12px;margin:12px 0;font-variant-numeric:tabular-nums}
.legend,.hint{font-size:14px;color:#435963}.h{color:#007fa8}.v{color:#b65e22}
.key{display:inline-block;width:20px;border-top:3px solid;vertical-align:middle;margin-right:4px}.v .key{border-top-style:dashed}
svg.plot{display:block;width:100%;max-width:780px;height:auto;margin:0 auto;overflow:visible}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}
th,td{padding:5px 9px;text-align:right;border-bottom:1px solid #d8e2e8}th:first-child,td:first-child{text-align:left}
button:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid #007fa8;outline-offset:3px}
@media(max-width:620px){.controls{grid-template-columns:1fr}body{font-size:14px}}
'''

BODY = r'''
<h2>When does the boundary stop transmitting?</h2>
<p>A wave arrives from the <strong>slow</strong> medium. Move the angle and watch the vertical wavenumber
in medium 2. While it is real the wave crosses; once it is imaginary the field there only decays.</p>
<div class="controls">
<label>Incidence angle &theta;<sub>i</sub><output id="a-out"></output>
  <input id="a" type="range" min="0" max="89" step="any" value="20" aria-label="Incidence angle in degrees from the normal"></label>
<label>Pair of media<select id="preset">
  <option value="9,3">wet clay into dry sand: 9 into 3</option>
  <option value="25,9">wet clay into moist loam: 25 into 9</option>
  <option value="80,1">fresh water into air: 80 into 1</option>
  <option value="3,9">dry sand into wet clay: 3 into 9 (fast into slow)</option>
</select></label>
</div>
<div class="actions"><button id="to-c" type="button">Go to the critical angle</button><button id="reset" type="button">Reset</button></div>
<svg id="geo" class="plot" role="img" aria-label="Side view of the boundary with the incident and reflected rays and the field in medium two"></svg>
<div class="summary" aria-live="polite"><div id="line1"></div><div id="line2"></div></div>
<h3>Reflection against angle</h3>
<p class="legend"><span class="h"><span class="key"></span>|r| for H polarization</span> &middot;
<span class="v"><span class="key"></span>|r| for V polarization</span>. The dotted line is your angle, the dashed one the critical angle.</p>
<svg id="curves" class="plot" role="img" aria-label="Magnitude of the reflection coefficient against incidence angle for both polarizations"></svg>
<table aria-label="What the boundary does at the chosen angle"><thead><tr><th>Quantity</th><th>H</th><th>V</th></tr></thead>
<tbody><tr><th>|r|</th><td id="rh"></td><td id="rv"></td></tr>
<tr><th>phase of r [deg]</th><td id="ph"></td><td id="pv"></td></tr>
<tr><th>transmitted power</th><td id="th"></td><td id="tv"></td></tr></tbody></table>
<p class="hint">Past the critical angle both polarizations reflect everything, and they differ only in phase.
The field in medium 2 is largest exactly there, and it carries no time-averaged power across the boundary.</p>
'''

JS = r'''
const $=s=>document.querySelector(s);
let n1=3, n2=Math.sqrt(3);
const C=(re,im)=>({re,im});
const cmul=(a,b)=>C(a.re*b.re-a.im*b.im, a.re*b.im+a.im*b.re);
const cadd=(a,b)=>C(a.re+b.re,a.im+b.im), csub=(a,b)=>C(a.re-b.re,a.im-b.im);
const cdiv=(a,b)=>{const d=b.re*b.re+b.im*b.im;return C((a.re*b.re+a.im*b.im)/d,(a.im*b.re-a.re*b.im)/d);};
const cabs=a=>Math.hypot(a.re,a.im), carg=a=>Math.atan2(a.im,a.re)*180/Math.PI;
const rmul=(s,a)=>C(s*a.re,s*a.im);

function coefs(thDeg){
  const th=thDeg*Math.PI/180, c1=Math.cos(th), s=n1*Math.sin(th)/n2;
  // cos(theta_t); beyond the critical angle the root that decays is -i*sqrt(s^2-1)
  const c2 = (s<=1) ? C(Math.sqrt(1-s*s),0) : C(0,-Math.sqrt(s*s-1));
  const rH = cdiv(csub(rmul(n1*c1,C(1,0)), rmul(n2,c2)), cadd(rmul(n1*c1,C(1,0)), rmul(n2,c2)));
  const rV = cdiv(csub(rmul(n1,c2), C(n2*c1,0)), cadd(rmul(n1,c2), C(n2*c1,0)));
  const kappa = (s<=1)?0:2*Math.PI*n2*Math.sqrt(s*s-1);     // per free-space wavelength
  return {rH,rV,c2,s,kappa,c1};
}
const thetaC=()=> n2<n1 ? Math.asin(n2/n1)*180/Math.PI : NaN;
// transmitted power fraction, from Re(kz2)/Re(kz1) and |1+r|^2 in the H case
function powerT(thDeg,r,pol){
  const k=coefs(thDeg); if(k.s>1) return 0;
  const t=cabs(cadd(C(1,0),r));
  return pol==='H' ? (n2*k.c2.re)/(n1*k.c1)*t*t : 1-cabs(r)*cabs(r);
}

const NS='http://www.w3.org/2000/svg';
function el(p,t,at){const e=document.createElementNS(NS,t);for(const k in at)e.setAttribute(k,at[k]);p.appendChild(e);return e;}
function clear(s){while(s.firstChild)s.removeChild(s.firstChild);}

function drawGeo(thDeg){
  const svg=$('#geo'), W=720,H=330; clear(svg);
  svg.setAttribute('viewBox',`0 0 ${W} ${H}`);
  const yI=150;                                   // the boundary
  el(svg,'rect',{x:0,y:0,width:W,height:yI,fill:'#c9b79c'});
  el(svg,'rect',{x:0,y:yI,width:W,height:H-yI,fill:'#ead9b7'});
  el(svg,'line',{x1:0,y1:yI,x2:W,y2:yI,stroke:'#253a46','stroke-width':2});
  const x0=300;
  el(svg,'line',{x1:x0,y1:10,x2:x0,y2:H-6,stroke:'#8aa0ab','stroke-dasharray':'5 4'});
  const th=thDeg*Math.PI/180, Lr=135;
  const xi=x0-Lr*Math.sin(th), yi=yI-Lr*Math.cos(th);
  el(svg,'line',{x1:xi,y1:yi,x2:x0,y2:yI,stroke:'#007fa8','stroke-width':3,'marker-end':'url(#ar)'});
  el(svg,'line',{x1:x0,y1:yI,x2:x0+Lr*Math.sin(th),y2:yI-Lr*Math.cos(th),stroke:'#007fa8','stroke-width':3,'marker-end':'url(#ar)'});
  const k=coefs(thDeg);
  if(k.s<=1){                                     // a real transmitted ray
    const tht=Math.asin(Math.min(1,k.s));
    el(svg,'line',{x1:x0,y1:yI,x2:x0+150*Math.sin(tht),y2:yI+150*Math.cos(tht),
                   stroke:'#b65e22','stroke-width':3,'marker-end':'url(#ar2)'});
    el(svg,'text',{x:x0+150*Math.sin(tht)+8,y:yI+150*Math.cos(tht),fill:'#b65e22','font-size':13}).textContent
      =`transmitted, θₜ = ${(tht*180/Math.PI).toFixed(1)}°`;
  }else{                      // a graph of amplitude against depth, not a ray
    const perLam=110;                             // pixels per free-space wavelength
    const zmax=1.4;                               // how deep the graph reaches, in wavelengths
    const d=k.kappa>0?1/k.kappa:9;                // 1/e depth in wavelengths
    const xb=x0+60, yb=yI+zmax*perLam;            // the zero of the graph, and its foot
    let p=''; for(let i=0;i<=80;i++){const z=i/80*zmax; p+=(i?'L':'M')+(xb+95*Math.exp(-k.kappa*z))+','+(yI+z*perLam);}
    el(svg,'line',{x1:xb,y1:yI,x2:xb,y2:yb,stroke:'#b65e22','stroke-width':1.2});
    el(svg,'path',{d:p,stroke:'#b65e22','stroke-width':3,fill:'none'});
    el(svg,'line',{x1:xb,y1:yI-12,x2:xb+92,y2:yI-12,stroke:'#b65e22','stroke-width':1.2,
                   'marker-start':'url(#ar2)','marker-end':'url(#ar2)'});
    el(svg,'text',{x:xb+100,y:yI-8,fill:'#b65e22','font-size':13}).textContent='amplitude';
    el(svg,'text',{x:xb-8,y:yb-4,fill:'#b65e22','font-size':13,'text-anchor':'end'}).textContent='depth z';
    el(svg,'text',{x:xb,y:yb+16,fill:'#b65e22','font-size':13,'text-anchor':'middle'}).textContent='0';
    el(svg,'text',{x:xb+22,y:yb+16,fill:'#b65e22','font-size':13}).textContent='no net power crosses';
    if(d<=zmax){
      el(svg,'line',{x1:x0-10,y1:yI+d*perLam,x2:xb+95*Math.exp(-1),y2:yI+d*perLam,
                     stroke:'#b65e22','stroke-dasharray':'4 3'});
      el(svg,'text',{x:x0-16,y:yI+d*perLam+4,fill:'#b65e22','font-size':13,'text-anchor':'end'}).textContent
        =`1/e at ${d.toFixed(3)} free-space wavelengths`;
    }
  }
  el(svg,'text',{x:10,y:22,'font-size':14}).textContent=`medium 1, εᵣ = ${(n1*n1).toFixed(3).replace(/\.?0+$/,'')}`;
  el(svg,'text',{x:10,y:H-10,'font-size':14}).textContent=`medium 2, εᵣ = ${(n2*n2).toFixed(3).replace(/\.?0+$/,'')}`;
  el(svg,'text',{x:xi-4,y:yi-8,fill:'#007fa8','font-size':13,'text-anchor':'end'}).textContent='incident';
  const defs=el(svg,'defs',{});
  for(const [id,col] of [['ar','#007fa8'],['ar2','#b65e22']]){
    const m=el(defs,'marker',{id,viewBox:'0 0 10 10',refX:9,refY:5,markerWidth:6,markerHeight:6,orient:'auto-start-reverse'});
    el(m,'path',{d:'M0,0 L10,5 L0,10 z',fill:col});
  }
}

function drawCurves(thDeg){
  const svg=$('#curves'), W=720,H=260,L=56,B=36,T=12,R=14; clear(svg);
  svg.setAttribute('viewBox',`0 0 ${W} ${H}`);
  const X=a=>L+(a/90)*(W-L-R), Y=v=>H-B-v*(H-B-T);
  el(svg,'line',{x1:L,y1:H-B,x2:W-R,y2:H-B,stroke:'#253a46'});
  el(svg,'line',{x1:L,y1:T,x2:L,y2:H-B,stroke:'#253a46'});
  for(let v=0;v<=1.0001;v+=0.25){
    el(svg,'line',{x1:L,y1:Y(v),x2:W-R,y2:Y(v),stroke:'#e3eaee'});
    el(svg,'text',{x:L-8,y:Y(v)+4,'text-anchor':'end','font-size':12}).textContent=v.toFixed(2);
  }
  for(let a=0;a<=90;a+=15){
    el(svg,'text',{x:X(a),y:H-B+18,'text-anchor':'middle','font-size':12}).textContent=a;
  }
  el(svg,'text',{x:(L+W)/2,y:H-4,'text-anchor':'middle','font-size':13}).textContent='incidence angle [degrees]';
  let ph='',pv='';
  for(let i=0;i<=360;i++){const a=i/4, k=coefs(a);
    ph+=(i?'L':'M')+X(a)+','+Y(cabs(k.rH)); pv+=(i?'L':'M')+X(a)+','+Y(cabs(k.rV));}
  el(svg,'path',{d:ph,stroke:'#007fa8','stroke-width':2.5,fill:'none'});
  el(svg,'path',{d:pv,stroke:'#b65e22','stroke-width':2.5,fill:'none','stroke-dasharray':'7 4'});
  const tc=thetaC();
  if(!isNaN(tc)) el(svg,'line',{x1:X(tc),y1:T,x2:X(tc),y2:H-B,stroke:'#253a46','stroke-dasharray':'6 4'});
  el(svg,'line',{x1:X(thDeg),y1:T,x2:X(thDeg),y2:H-B,stroke:'#5a6a72','stroke-dasharray':'2 3'});
}

function update(){
  const a=parseFloat($('#a').value);
  $('#a-out').textContent=a.toFixed(1)+'°';
  const k=coefs(a), tc=thetaC();
  drawGeo(a); drawCurves(a);
  $('#rh').textContent=cabs(k.rH).toFixed(4); $('#rv').textContent=cabs(k.rV).toFixed(4);
  $('#ph').textContent=carg(k.rH).toFixed(1);  $('#pv').textContent=carg(k.rV).toFixed(1);
  $('#th').textContent=powerT(a,k.rH,'H').toFixed(4); $('#tv').textContent=(1-cabs(k.rV)**2).toFixed(4);
  $('#line1').textContent = isNaN(tc)
    ? 'Medium 2 is the faster one here, so there is no critical angle: every angle transmits.'
    : `Critical angle ${tc.toFixed(2)}°. ` + (a>tc
        ? `k₂ cannot match kₓ, so k_z₂ = −j·${(k.kappa/(2*Math.PI)).toFixed(3)}·(2π/λ₀): the field decays.`
        : `k_z₂ is real, cosθₜ = ${k.c2.re.toFixed(4)}: the wave crosses.`);
  $('#line2').textContent = (!isNaN(tc)&&a>tc)
    ? `Field at the boundary |1 + r| = ${cabs(cadd(C(1,0),k.rH)).toFixed(3)} times the incident amplitude, and the transmitted power is exactly zero.`
    : `Field at the boundary |1 + r| = ${cabs(cadd(C(1,0),k.rH)).toFixed(3)} times the incident amplitude.`;
}
$('#a').addEventListener('input',update);
$('#preset').addEventListener('change',e=>{const [a,b]=e.target.value.split(',').map(Number);
  n1=Math.sqrt(a); n2=Math.sqrt(b); update();});
$('#to-c').addEventListener('click',()=>{const tc=thetaC(); if(!isNaN(tc)){$('#a').value=Math.min(89,tc+0.4); update();}});
$('#reset').addEventListener('click',()=>{$('#preset').value='9,3';n1=3;n2=Math.sqrt(3);$('#a').value=20;update();});
window.addEventListener('resize',update); update();
function reportHeight(){parent.postMessage({type:'evanescent-height',height:Math.ceil(document.body.getBoundingClientRect().height)+4},'*');}
new ResizeObserver(reportHeight).observe(document.body); reportHeight();
'''


def build(root=ROOT):
    dest = root / 'interactives'
    dest.mkdir(exist_ok=True)
    title = 'Critical angle and the evanescent field'
    page = ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{title}</title><style>{STYLE}</style></head><body>'
            f'{BODY}<script>{JS}</script></body></html>')
    (dest / 'evanescent.html').write_text(page)
    iframe = ('<iframe id="evanescent-activity" title="' + title
              + '" style="width:100%;height:1250px;border:0" sandbox="allow-scripts"'
              + ' loading="lazy" srcdoc="' + html.escape(page, quote=True) + '"></iframe>\n')
    # The sandbox gives srcdoc an opaque origin; validate the sending window.
    resize = ('''<script>(function(){const f=document.getElementById('evanescent-activity');'''
              '''window.addEventListener('message',function(e){if(e.source===f.contentWindow&&e.data'''
              '''&&e.data.type==='evanescent-height'&&Number.isFinite(e.data.height)){'''
              '''f.style.height=Math.max(500,Math.min(4000,e.data.height))+'px';}});})();</script>\n''')
    (dest / 'evanescent_embed.html').write_text(iframe + resize)


if __name__ == '__main__':
    build()
    print('wrote interactives/evanescent.html and evanescent_embed.html')
