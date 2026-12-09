# Generates the no-JS (iPhone preview) section from the built page's own message templates.
import sys,json,html,urllib.parse,re,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pageurl import page_url
from playwright.sync_api import sync_playwright
src,out=sys.argv[1],sys.argv[2]
with sync_playwright() as p:
  b=p.chromium.launch(); pg=b.new_page(); pg.goto(page_url(src))
  for k,vv in {'name':'[اسمك]','phone':'[هاتفك]','meter':'[رقم العداد]','d1':'[قيمة المديونية]'}.items(): pg.evaluate('([k,v])=>{document.getElementById(k).value=v}',[k,vv])
  data=pg.evaluate("TO.map(o=>({g:o.g,t:o.t,k:o.k,n:o.n,note:o.note,em:!!o.em,x:o.x()}))")
  pg.evaluate("()=>{for(const [k,v] of [['namt','[مبلغ الشحنة]'],['nded','[المبلغ المخصوم]']])document.getElementById(k).value=v}")
  emx=pg.evaluate("TO.map(o=>o.em?o.x():null)")
  for d,e in zip(data,emx):
    if e: d['x']=e
  today=pg.evaluate("TODAY"); b.close()
def fix(t):
  t=t.replace(today,'[التاريخ]')
  t=t.replace('الشحن بتاريخ …… بمبلغ','الشحن بتاريخ [اليوم والساعة] بمبلغ')
  t=t.replace('الكائنة في ……','الكائنة في [البرج، الدور، الشقة]')
  t=t.replace('……','[…]')
  return t
def link(o,t):
  if o['k']=='wa': return 'https://wa.me/'+o['n']+'?text='+urllib.parse.quote(t,safe='')
  if o['k']=='mail': return 'mailto:'+o['n']+'?subject='+urllib.parse.quote('شکوى — مديونية عداد كودي'.replace('ک','ك'),safe='')+'&body='+urllib.parse.quote(t,safe='')
  return o['n']
rows={1:[],2:[]}
for o in data:
  t=fix(o['x']); lab={'wa':'افتح في واتساب','mail':'افتح في البريد','link':'افتح الموقع'}[o['k']]
  rows[o['g']].append(f'''<div class="sitem{' semr' if o['em'] else ''}"><b>{html.escape(o['t'])}</b><a class="btn" href="{html.escape(link(o,t))}">{lab} ↗</a><details><summary class="meta">النص كاملاً (للنسخ أو المراجعة)</summary><pre>{html.escape(t)}</pre></details></div>''')
sec=f'''<section class="nojs-only" id="static"><h2>📱 رسائل جاهزة تعمل من المعاينة (iPhone)</h2>
<p class="meta">اضغط الزر فيفتح واتساب والرسالة مكتوبة. <b>قبل الإرسال</b> استبدل كل ما بين القوسين [ ] ببياناتك، واحذف ما لا يخصك. وإن لم تكن مالك الوحدة فعدّل الصفة.</p>
<h3>المرحلة الأولى (اليوم)</h3>{''.join(rows[1])}
<h3>المرحلة الثانية (بعد عدم الحل)</h3>{''.join(rows[2])}
<p class="meta">الخطابات المطبوعة (إيرادات المقطم والتظلم) لا تُملأ في المعاينة. افتح الملف على كمبيوتر أو جوال أندرويد لطباعتها.</p></section>'''
open(out,'w',encoding='utf-8',newline='\n').write(sec)
print('items',len(data),'max url',max(len(link(o,fix(o['x']))) for o in data))
