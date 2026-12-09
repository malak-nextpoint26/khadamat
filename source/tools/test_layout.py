# Layout/accessibility check on every width x theme x engine:
#   no horizontal scroll and nothing outside the screen; every button/control >= 44px tall; form fields >= 16px font (no iOS zoom);
#   text contrast >= WCAG AA (4.5:1, or 3:1 for large text). Text under 12px is reported as info only.
# Usage: python test_layout.py <path-or-url>
import sys,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pageurl import page_url
from playwright.sync_api import sync_playwright
url=page_url(sys.argv[1])
WIDTHS=[320,360,390,414,768,1024,1440]
JS=r'''()=>{
const vw=document.documentElement.clientWidth, R=[];
const rgba=c=>{const m=c.match(/[\d.]+/g);if(!m)return null;const [r,g,b,a]=m.map(Number);return {r,g,b,a:a===undefined?1:a}};
const L=({r,g,b})=>{const f=x=>{x/=255;return x<=.03928?x/12.92:Math.pow((x+.055)/1.055,2.4)};return .2126*f(r)+.7152*f(g)+.0722*f(b)};
const mix=(t,u)=>({r:t.r*t.a+u.r*(1-t.a),g:t.g*t.a+u.g*(1-t.a),b:t.b*t.a+u.b*(1-t.a),a:1});
const bgOf=el=>{const layers=[];for(let e=el;e;e=e.parentElement){const s=getComputedStyle(e);
  if(s.backgroundImage&&s.backgroundImage!=='none'){const m=s.backgroundImage.match(/rgba?\([^)]*\)/g);if(m){/* gradient: use its lightest stop (worst case for white text) */let best=null,bl=-1;for(const x of m){const c=rgba(x);const l=L(c);if(l>bl){bl=l;best=c}}layers.push(best);break}}
  const c=rgba(s.backgroundColor);if(c&&c.a>0){layers.push(c);if(c.a>=0.99)break}}
  let bg={r:255,g:255,b:255,a:1};for(let i=layers.length-1;i>=0;i--)bg=mix(layers[i],bg);return bg};
const vis=e=>{const r=e.getBoundingClientRect();const s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!=='hidden'&&s.display!=='none'};
const name=e=>(e.id?'#'+e.id:'')+(e.className&&typeof e.className==='string'?'.'+e.className.trim().split(/\s+/).join('.'):'')+'<'+e.tagName.toLowerCase()+'> '+(e.textContent||e.value||'').trim().slice(0,30);
const sw=document.documentElement.scrollWidth;
if(sw>vw+1)R.push(['hscroll',sw,vw]);
for(const e of document.querySelectorAll('body *')){if(!vis(e))continue;const r=e.getBoundingClientRect();if(r.right>vw+1||r.left<-1){let p=e.parentElement,clipped=false;while(p){const s=getComputedStyle(p);if(/(auto|scroll|hidden)/.test(s.overflowX)){clipped=true;break}p=p.parentElement}if(!clipped)R.push(['out',name(e),Math.round(r.left),Math.round(r.right)])}}
for(const e of document.querySelectorAll('button,a.btn,.tab,summary,select,input:not([type=checkbox]):not([type=radio]),textarea,a.back,a.newsbtn,a.sec,a.secshare,a.nb-cta,a.shareico,a.shl,a.rd,label.chk')){if(!vis(e))continue;const r=e.getBoundingClientRect();if(r.height<43.5)R.push(['tap<44',name(e),Math.round(r.height)])}
for(const e of document.querySelectorAll('input,select,textarea')){if(!vis(e))continue;const f=parseFloat(getComputedStyle(e).fontSize);if(f<16)R.push(['font<16',name(e),f])}
const seen=new Set();const tw=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;
while(n=tw.nextNode()){if(!n.textContent.trim())continue;const e=n.parentElement;if(!e||seen.has(e)||!vis(e)||e.closest('#letter'))continue;seen.add(e);const s=getComputedStyle(e);const c=rgba(s.color);if(!c)continue;
 let op=1;for(let x=e;x;x=x.parentElement)op*=parseFloat(getComputedStyle(x).opacity);const bg=bgOf(e);const fg=mix({...c,a:c.a*op},bg);
 const cr=(Math.max(L(fg),L(bg))+.05)/(Math.min(L(fg),L(bg))+.05);const fs=parseFloat(s.fontSize),fw=parseInt(s.fontWeight);const big=fs>=24||(fs>=18.66&&fw>=700);
 if(cr<(big?3:4.5)-0.005)R.push(['contrast',name(e),cr.toFixed(2)])}
for(const e of seen){const f=parseFloat(getComputedStyle(e).fontSize);if(f<12)R.push(['info:font<12',name(e),f])}
for(const i of document.images){if(!vis(i))continue;const r=i.getBoundingClientRect();if(r.width>vw+1)R.push(['img-wide',Math.round(r.width)])}
return R}'''
bad=0; info=0
with sync_playwright() as p:
  for eng in ['chromium','webkit']:
    b=getattr(p,eng).launch()
    for scheme in ['light','dark']:
      for w in WIDTHS:
        c=b.new_context(viewport={'width':w,'height':900},color_scheme=scheme)
        pg=c.new_page(); pg.goto(url)
        for view in ['main','news','updates','gas','cases','share']:
          if view!='main': pg.goto(url.split('#')[0]+'#'+view); pg.wait_for_timeout(150)
          else:
            pg.evaluate("()=>{document.querySelectorAll('details').forEach(d=>d.open=true);const a=document.getElementById('logAdd');if(a)a.click();document.querySelectorAll('.sl').forEach(s=>s.classList.add('done'))}")
          seen=set()
          for r in pg.evaluate(JS):
            k=json.dumps(r[:2],ensure_ascii=False)
            if k in seen: continue
            seen.add(k)
            if r[0].startswith('info:'): info+=1; continue
            bad+=1; print(eng,scheme,w,view,'|',*r,'| FAIL')
        c.close()
      print(eng,scheme,'widths',WIDTHS,'done')
    b.close()
print('info (text under 12px):',info)
print('FAILS',bad); sys.exit(1 if bad else 0)
