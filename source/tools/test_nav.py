# News view + back, and «تحديثات قادمة» view + back, with and without JavaScript. Engines: Chromium (390px) and WebKit (iPhone 13 profile).
# Usage: python test_nav.py <path-or-url>
import sys,os,re
MONTHS='يناير|فبراير|مارس|أبريل|مايو|يونيو|يوليو|أغسطس|سبتمبر|أكتوبر|نوفمبر|ديسمبر'
DATE_RE=rf'آخر تحديث: ([1-9]|[12]\d|3[01]) ({MONTHS}) 20\d\d'
UPD=['هذه الصفحة تُحدَّث تباعاً بما يستجد من أخبار وقرارات وخطوات، على الرابط نفسه. احفظ الرابط وارجع إليه، فكل تحديث يظهر فيه تلقائياً.',
     'إن وصلك رد رسمي، أو رقم شكوى أفادك، أو خبر منشور برابطه، شاركه في جروب عمارتك ليستفيد غيرك.',
     'لا تشارك أسماء ولا أرقام هواتف ولا صور مستندات شخصية.']
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pageurl import page_url
from playwright.sync_api import sync_playwright
url=page_url(sys.argv[1]); bad=0
with sync_playwright() as p:
  for name,eng,ctx in [('chromium',p.chromium,{'viewport':{'width':390,'height':800}}),('webkit/iPhone 13',p.webkit,dict(p.devices['iPhone 13']))]:
   try: b=eng.launch()
   except Exception as e:
     print(name,'launch failed',str(e)[:120],'FAIL'); bad+=1; continue
   for js in (True,False):
    c=b.new_context(java_script_enabled=js,**ctx)
    pg=c.new_page(); errs=[]; ext=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    base=url.split('#')[0]
    pg.on('request',lambda r:ext.append(r.url) if not (r.url.startswith('data:') or r.url.split('#')[0]==base) else None)
    pg.goto(url)
    vis=lambda s:pg.locator(s).first.is_visible()
    r={'banner':vis('#nojs')}
    pg.click('.newsbtn'); pg.wait_for_timeout(250)
    r.update(news=vis('#news'),heroHidden=not vis('.hero'))
    pg.click('#news a.back'); pg.wait_for_timeout(250)
    r.update(backHero=vis('.hero'))
    pg.click('a.big[href="#news"]'); pg.wait_for_timeout(250)
    r.update(news2=vis('#news'),heroHidden2=not vis('.hero'))
    pg.click('#news a.btn[href="#top"]'); pg.wait_for_timeout(250)
    r.update(back2=vis('.hero'))
    # «تحديثات قادمة»: link right under the title -> section (:target) -> back
    r.update(updLinkUnderTitle=pg.evaluate("(()=>{const a=document.querySelector('.updlink');return !!a&&a.previousElementSibling&&a.previousElementSibling.tagName==='H1'&&!!a.closest('.hero')})()"))
    pg.click('.updlink'); pg.wait_for_timeout(250)
    r.update(upd=vis('#updates'),heroHidden3=not vis('.hero'),newsHidden3=not vis('#news'),
             updText=[x.strip() for x in pg.locator('#updates section p').all_inner_texts()[:3]]==UPD,
             updDate=bool(re.fullmatch(DATE_RE,pg.locator('#upddate').inner_text().strip())))
    pg.click('#updates a.back'); pg.wait_for_timeout(250)
    r.update(back3=vis('.hero'),formBack3=vis('#out'))
    ok=r['banner']==(not js) and all(v for k,v in r.items() if k!='banner') and not errs and not ext
    bad+=not ok
    print(name,'js' if js else 'nojs',r,'scrollY',pg.evaluate('scrollY') if js else '-','errs',errs,'ext',ext,'OK' if ok else 'FAIL')
    c.close()
   b.close()
print('FAILS',bad); sys.exit(1 if bad else 0)
