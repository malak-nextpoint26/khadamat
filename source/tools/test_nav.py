# Navigation between the main page and every section (gas, cases, news, updates, share), with and without JavaScript,
# on Chromium (390x844) and WebKit (iPhone 13 profile at 390x844):
#   section bar (5 chips, in order, «قريباً» badge) opens each section (:target), the rest of the page is hidden, «رجوع» returns.
#   Also: compact header (section bar starts within ~45% of a 390x844 screen), «رسالتنا» closed by default,
#   no fixed/sticky element anywhere, «تحديثات قادمة» texts + build date, and no network request.
# Usage: python test_nav.py <path-or-url>
import sys,os,re
MONTHS='يناير|فبراير|مارس|أبريل|مايو|يونيو|يوليو|أغسطس|سبتمبر|أكتوبر|نوفمبر|ديسمبر'
DATE_RE=rf'آخر تحديث: ([1-9]|[12]\d|3[01]) ({MONTHS}) 20\d\d'
UPD=['هذه الصفحة تُحدَّث تباعاً بما يستجد من أخبار وقرارات وخطوات، على الرابط نفسه. احفظ الرابط وارجع إليه، فكل تحديث يظهر فيه تلقائياً.',
     'إن وصلك رد رسمي، أو رقم شكوى أفادك، أو خبر منشور برابطه، شاركه في جروب عمارتك ليستفيد غيرك.',
     'لا تشارك أسماء ولا أرقام هواتف ولا صور مستندات شخصية.']
BAR=['⚡ الكهرباء','🔥 الغاز الطبيعي','⚖️ متابعة القضايا قريباً','🔔 تحديثات','📤 انشر']
VIEWS=['gas','cases','news','updates','share']
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pageurl import page_url
from playwright.sync_api import sync_playwright
url=page_url(sys.argv[1]); base=url.split('#')[0]; bad=0
def check(tag,name,ok,extra=''):
  global bad; bad+=not ok; print(tag,'|',name,'|','OK' if ok else 'FAIL',extra)
with sync_playwright() as p:
  for name,eng,ctx in [('chromium',p.chromium,{'viewport':{'width':390,'height':844}}),('webkit/iPhone 13',p.webkit,{**p.devices['iPhone 13'],'viewport':{'width':390,'height':844}})]:
   b=eng.launch()
   for js in (True,False):
    tag=f"{name} {'js' if js else 'nojs'}"
    c=b.new_context(java_script_enabled=js,**ctx)
    pg=c.new_page(); errs=[]; ext=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.on('request',lambda r:ext.append(r.url) if not (r.url.startswith(('data:','blob:')) or r.url.split('#')[0]==base) else None)
    pg.goto(url); pg.wait_for_timeout(150)
    vis=lambda s:pg.locator(s).first.is_visible()
    check(tag,'no-JS notice only without JS',vis('#nojs')==(not js))
    bar=[re.sub(r'\s+',' ',x).strip() for x in pg.locator('nav.secbar a.sec').all_inner_texts()]
    check(tag,'section bar: 5 chips in order',bar==BAR,bar)
    check(tag,'«قريباً» badge on cases chip',pg.locator('nav.secbar a[href="#cases"] .soon').inner_text().strip()=='قريباً')
    if js:
      top=pg.evaluate("document.querySelector('nav.secbar').getBoundingClientRect().top")
      check(tag,'compact header: bar starts within 45% of 844px',top<=0.45*844,round(top))
      check(tag,'h1 = «ملاك نكست بوينت» (only h1)',pg.evaluate("[...document.querySelectorAll('h1')].map(h=>h.textContent.trim())")==['ملاك نكست بوينت'])
    check(tag,'«رسالتنا» closed by default',pg.evaluate("!document.getElementById('mission').open"))
    fixed=pg.evaluate("[...document.querySelectorAll('body *')].filter(e=>/fixed|sticky/.test(getComputedStyle(e).position)&&e.getClientRects().length).map(e=>e.tagName+'#'+e.id+'.'+e.className)")
    check(tag,'no fixed/sticky element',not fixed,fixed)
    for v in VIEWS:
      pg.click('.newsbtn' if v=='news' else f'nav.secbar a[href="#{v}"]'); pg.wait_for_timeout(200)   # news opens from its button in the electricity head
      others=[o for o in VIEWS if o!=v]
      st=dict(view=vis('#'+v),hero=vis('.hero'),bar=vis('nav.secbar'),form=vis('#out'),others=any(vis('#'+o) for o in others),top=round(pg.evaluate(f"document.getElementById('{v}').getBoundingClientRect().top")))
      check(tag,f'#{v} opens alone',st['view'] and not st['hero'] and not st['bar'] and not st['form'] and not st['others'] and abs(st['top'])<=2,st)
      check(tag,f'#{v} has a section title (h2)',bool(pg.locator(f'#{v} .vhead h2').inner_text().strip()))
      if v=='updates':
        check(tag,'updates texts',[x.strip() for x in pg.locator('#updates section p').all_inner_texts()[:3]]==UPD)
        check(tag,'updates build date',bool(re.fullmatch(DATE_RE,pg.locator('#upddate').inner_text().strip())))
      pg.click(f'#{v} .vhead a.back'); pg.wait_for_timeout(200)
      check(tag,f'#{v} «رجوع» returns',vis('.hero') and vis('nav.secbar') and vis('#out') and not (pg.evaluate("location.hash")=='#'+v))
    # other ways in: news button, the big news card, the «جديد» banner, the header share icon; and back from the bottom buttons
    for sel,v in [('.newsbtn','news'),('a.big[href="#news"]','news'),('#newbar .nb-main','gas'),('.shareico','share')]:
      pg.click(sel); pg.wait_for_timeout(200)
      check(tag,f'{sel} -> #{v}',vis('#'+v) and not vis('.hero'))
      pg.click(f'#{v} a.btn[href="#top"]'); pg.wait_for_timeout(200)
      check(tag,f'#{v} bottom «رجوع» returns',vis('.hero') and vis('#out'))
    pg.click('nav.secbar a[href="#kahraba"]'); pg.wait_for_timeout(200)
    check(tag,'«⚡ الكهرباء» stays on the main page',vis('.hero') and vis('#out') and pg.evaluate("document.getElementById('kahraba').getBoundingClientRect().top")<200)
    check(tag,'no page errors, no network request',not errs and not ext,(errs,ext))
    c.close()
   b.close()
print('FAILS',bad); sys.exit(1 if bad else 0)
