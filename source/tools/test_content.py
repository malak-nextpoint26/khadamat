# Second update (CONTENT.md): texts copied verbatim and the behaviour around them, on Chromium (Pixel 7) and WebKit (iPhone 13):
#   header (wordmark, lines, «رسالتنا»), «جديد» banner, electricity title + thanks line, gas section (registration card, link,
#   6-item timeline newest first, embedded post screenshot as-is + enlarge on tap), cases (3 empty tables), section share buttons,
#   letter wording changes, and privacy (no names from the announcements channel).
# Usage: python test_content.py <path-or-url>
import sys,os,re,base64,urllib.parse
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pageurl import page_url
from site_config import SECTIONS,section_url,section_title
from playwright.sync_api import sync_playwright
url=page_url(sys.argv[1]); base=url.split('#')[0]; bad=0
SRC=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','src')
REG='https://natgas-survey-giza-cairo.com/natgas_form_final.html'
N=lambda s:re.sub(r'\s+',' ',s).strip()
def check(tag,name,ok,extra=''):
  global bad; bad+=not ok; print(tag,'|',name,'|','OK' if ok else 'FAIL',extra)
HEADER=['ملاك نكست بوينت','بوابة معلومات لملاك كمبوند نكست بوينت — الهضبة الوسطى، المقطم','معاً لرفاهية كمبوند نكست بوينت',
 'مبادرة تطوعية من عدد محدود من الملاك، للمصلحة العامة: معلومة موثّقة بمصدرها، وخطوات واضحة، ورسائل جاهزة.']
MISSION=['هذه الصفحة اجتهاد شخصي من عدد محدود من ملاك الكمبوند. ليست صادرة عن الشركة المطوّرة، ولا تتحدث باسمها، ولا باسم الملاك جميعاً.',
 'نؤمن أن نجاح الكمبوند مسؤولية مشتركة، وأن الشركة شريك أساسي في استمراره ومكانته. لذلك نطلب دائماً تعاملاً يحفظ كرامة المالك وهيبة الشركة معاً: تبقى للشركة كلمتها ودورها القيادي في إدارة المكان، ويبقى للمالك حقه في أن يعرف ويسأل بالمستند.',
 'لا ننسب لأنفسنا جهد أحد. ننقل ما يُعلن بمصدره وتاريخه، ونضع الرابط ليتحقق كل قارئ بنفسه.']
BANNER='🔥 جديد — الغاز الطبيعي: معاينة للكمبوند الأسبوع القادم، ثم لصق استيكر على الشقق للتعاقد، بحسب ما أُعلن في مجتمع الكمبوند يوم 9 ديسمبر 2026. لم تسجّل بعد؟ سجّل الآن ←'
THANKS='شكراً للأستاذ حسن عواد، مدير الشؤون القانونية بالشركة، على التوضيح الذي نُشر في قناة الإعلانات بمجتمع الكمبوند.'
CAPTION='نُشر في قناة الإعلانات بمجتمع الكمبوند (Next Point Community) يوم الاثنين 26 أكتوبر 2026، نقلاً عن الأستاذ حسن عواد بعد مكالمة معه، والمنشور ما زال موجوداً في القناة. حُجب اسم الناشر.'
GAS=['لم تسجّل بعد؟','سجّل وحدتك في الحصر المبدئي لشركة ناتجاس. كلما زاد عدد المسجلين، زادت فرصة توصيل الغاز للكمبوند.','سجّل الآن ↗',
 'هذا تسجيل مبدئي، وليس تعاقداً. هو حصر تجريه ناتجاس لعدد الوحدات الراغبة في الاشتراك، لتقدير جدوى مدّ الشبكة إلى الكمبوند. لذلك كل تسجيل يفرق. أدخل بياناتك بدقة.',
 'الرابط منقول كما نُشر في قناة الإعلانات، ويفتح نموذج ناتجاس «حصر العملاء الذين لم تصلهم خدمة الغاز الطبيعي».',
 'سجّلت قبل 7 أكتوبر 2026؟ بحسب الرد المنشور في القناة، سجّل مرة أخرى على الرابط الجديد.',
 'نقلاً عن قناة الإعلانات بمجتمع الكمبوند','النصوص بين علامتَي « » منقولة كما نُشرت، مع تصحيح إملائي يسير، ودون أسماء.',
 'ننقل ما يُعلن فقط، بتاريخه ومصدره. للتأكد من موعد المعاينة أو التعاقد، تواصل مع شركة الغاز مباشرة.',
 'لقطة المنشور','لقطة من قناة الإعلانات بمجتمع الكمبوند، 9 ديسمبر 2026. حُجب اسم الناشر.','ومعه رابط التسجيل للجيران اللي ما سجّلتش.']
TL=[('2026-12-09','9 ديسمبر 2026','«مساء الخير، أهلاً وسهلاً بحضراتكم جميعاً. تواصلت اليوم مع شركة الغاز لمتابعة توصيل الغاز الطبيعي للكمبوند، وأبلغوني أن الأسبوع القادم هينزل معاينة للكمبوند، وسيتم لزق استيكر عالشقق للتعاقد إن شاء الله قريباً.»'),
 ('2026-10-19','19 أكتوبر 2026','«من فضلكم اللي مسجّلش في الغاز يسجّل لو محتاجه، لازم نوصل لرقم معيّن ولسه عليه شوية. ياريت نبلّغ جميع الجيران ونساعد بعض.»'),
 ('2026-10-17','17 أكتوبر 2026','نُشرت في القناة أرقام التواصل الخاصة بتغيير أنابيب الغاز (بطاقات اتصال، راجعها في القناة).'),
 ('2026-10-09','9 أكتوبر 2026','تعليق منشور جديد في العمارات بعد تعديل نموذج التسجيل الجديد لشركة الغاز، مع رمز QR للتسجيل، ودعوة للمحافظة على المنشورات في المصاعد.'),
 ('2026-10-08','8 أكتوبر 2026','«عدد اللي سجّلوا في الغاز إلى الآن 400. ممكن نساعد بعض ونكثّف جهودنا، وكلنا ننشر لينك التسجيل الجديد للغاز في كل الجروبات، ونبلّغ جيراننا اللي مسجّلوش يسجّلوا.»'),
 ('2026-10-07','7 أكتوبر 2026','نشر «اللينك الجديد للتسجيل في الغاز». ورداً على سؤال في القناة: من سجّل قبل ذلك يسجّل مرة أخرى على الرابط الجديد.')]
CASES=['الوديعة','الحساب','قضايا عامة أخرى']; COLS=['رقم القضية','الجهة','الموضوع','آخر جلسة / إجراء','الحالة']
PRIV=['eslam','elgzar','elgzar705','إسلام','الجزار']
SHARE_STUB="Object.defineProperty(Navigator.prototype,'share',{configurable:true,value:function(d){window.__shared=d;return Promise.resolve()}})"
with sync_playwright() as p:
  for eng,dev in [('chromium','Pixel 7'),('webkit','iPhone 13')]:
    b=getattr(p,eng).launch()
    for js in (True,False):
      tag=f"{eng}/{dev} {'js' if js else 'nojs'}"
      c=b.new_context(**p.devices[dev],java_script_enabled=js); c.add_init_script(SHARE_STUB)
      c.route('https://natgas-survey-giza-cairo.com/**',lambda r:r.fulfill(status=200,body='ok',content_type='text/html'))
      pg=c.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.goto(base); pg.wait_for_timeout(150)
      t=lambda s:N(pg.locator(s).first.text_content())
      # header
      got=[t('h1.wm'),t('.wm-sub'),t('.tagline'),t('.intro')]
      check(tag,'header texts verbatim',got==HEADER,[g for g,h in zip(got,HEADER) if g!=h])
      check(tag,'«رسالتنا»: summary + 3 paragraphs verbatim',t('#mission>summary')=='رسالتنا' and [N(x) for x in pg.locator('#mission p').all_text_contents()]==MISSION)
      # banner
      check(tag,'«جديد» banner text verbatim',t('#newbar')==BANNER,t('#newbar'))
      check(tag,'banner above the logo, links to #gas',pg.evaluate("document.getElementById('newbar').compareDocumentPosition(document.querySelector('h1.wm'))&4")>0 and pg.get_attribute('#newbar .nb-main','href')=='#gas')
      check(tag,'banner «سجّل الآن» = registration link, new tab, noopener',pg.get_attribute('#newbar .nb-cta','href')==REG and pg.get_attribute('#newbar .nb-cta','target')=='_blank' and 'noopener' in pg.get_attribute('#newbar .nb-cta','rel'))
      anim=pg.evaluate("getComputedStyle(document.querySelector('#newbar .dot'),'::after').animationName")
      check(tag,'banner dot pulses (not fixed/sticky)',anim=='pulse' and pg.evaluate("getComputedStyle(document.getElementById('newbar')).position")=='static',anim)
      # electricity head + clarification section
      check(tag,'electricity title + thanks + fill line',t('.khead h2')=='الكهرباء — مديونية العدادات الكودية' and N(pg.locator('.khead p').nth(0).text_content())==THANKS and N(pg.locator('.khead p').nth(1).text_content())=='املأ بياناتك مرة واحدة، فتمتلئ كل الرسائل والطلبات تلقائياً.')
      check(tag,'long thanks paragraph replaced by the short line; caption replaced',t('#thanks .lead')==THANKS and t('#thanks .shot + p')==CAPTION and pg.locator('text=شكر للأستاذ حسن عواد على الشفافية').count()==0)
      # gas
      gtxt=N(pg.locator('#gas').text_content())
      check(tag,'gas texts verbatim',all(N(x) in gtxt for x in GAS) and t('#gas .vhead h2')=='الغاز الطبيعي — التسجيل وآخر الأخبار',[x[:30] for x in GAS if N(x) not in gtxt])
      check(tag,'«سجّل الآن»: link, _blank, noopener',pg.get_attribute('#gasReg','href')==REG and pg.get_attribute('#gasReg','target')=='_blank' and 'noopener' in pg.get_attribute('#gasReg','rel'))
      items=pg.evaluate("[...document.querySelectorAll('#gasTl>li')].map(li=>({d:li.querySelector('time').getAttribute('datetime'),dt:li.querySelector('time').textContent.trim(),q:li.querySelector('.post').textContent.replace(/\\s+/g,' ').trim(),tag:li.querySelector('.lbl').textContent.trim()}))")
      dates=[i['d'] for i in items]
      check(tag,'timeline: 6 items, newest first',len(items)==6 and dates==sorted(dates,reverse=True),dates)
      check(tag,'timeline: date, quote card, tag «قناة الإعلانات», verbatim',[(i['d'],i['dt'],i['q']) for i in items]==TL and all(i['tag']=='قناة الإعلانات' for i in items))
      gimg=pg.get_attribute('#gasImg','src'); want='data:image/jpeg;base64,'+base64.b64encode(open(os.path.join(SRC,'gas_post_9-12.jpg'),'rb').read()).decode()
      check(tag,'post screenshot embedded as-is (byte-identical)',gimg==want)
      pg.goto(base+'#gas'); pg.wait_for_timeout(150)
      w=pg.evaluate("document.getElementById('gasImg').getBoundingClientRect().width")
      check(tag,'screenshot shown at most 420px wide',0<w<=420,w)
      if js:
        pg.click('#gasZoom'); pg.wait_for_timeout(200)
        big=pg.evaluate("(()=>{const d=document.getElementById('zoomDlg');return {open:d.open,w:document.getElementById('zoomImg').getBoundingClientRect().width}})()")
        check(tag,'tap enlarges the screenshot',big['open'] and big['w']>w,big)
        pg.click('#zoomImg'); pg.wait_for_timeout(150)
        check(tag,'tap again closes it',not pg.evaluate("document.getElementById('zoomDlg').open"))
        with c.expect_page() as np: pg.click('#gasReg')
        check(tag,'tap «سجّل الآن» opens the form',np.value.url==REG); np.value.close()
      # cases
      pg.goto(base+'#cases'); pg.wait_for_timeout(150)
      cards=pg.evaluate("[...document.querySelectorAll('#cases section.case')].map(s=>({h:s.querySelector('h3').textContent.trim(),th:[...s.querySelectorAll('th')].map(x=>x.textContent.trim()),rows:[...s.querySelectorAll('tbody tr')].map(r=>[...r.cells].map(x=>x.textContent.trim())),note:s.querySelector('p.meta').textContent.trim()}))")
      check(tag,'cases: 3 cards, 5 columns, one «—» row, note',[x['h'] for x in cards]==CASES and all(x['th']==COLS and x['rows']==[['—']*5] and x['note']=='لا توجد بيانات منشورة بعد.' for x in cards))
      check(tag,'cases: title, «قريباً», line, public-only footer',t('#cases .vhead h2')=='متابعة القضايا' and t('#cases .vhead .soon')=='قريباً'
            and N(pg.locator('#cases .lead').text_content())=='متابعة للقضايا العامة التي تخص الكمبوند، بأرقامها وجهاتها ومواعيدها، من مصادر موثّقة.'
            and t('#casesNote')=='قضايا عامة فقط. لا تُنشر هنا أي قضية شخصية، ولا أسماء، ولا بيانات خاصة.')
      # section share buttons: wa.me with the section's own address; with JS + share sheet, navigator.share gets that address
      for k,(anchor,*_ ) in SECTIONS.items():
        h=pg.get_attribute(f'#ss-{k}','href'); u=section_url(k)
        ok=h=='https://wa.me/?text='+urllib.parse.quote(u,safe='') and pg.inner_text(f'#ss-{k}').strip()=='مشاركة هذا القسم'
        if js:
          pg.goto(base+'#'+anchor); pg.wait_for_timeout(120); pg.evaluate('window.__shared=null'); pg.click(f'#ss-{k}')
          sh=pg.evaluate('window.__shared'); ok=ok and bool(sh) and sh['url']==u and sh['title']==section_title(k)
        check(tag,f'«مشاركة هذا القسم» ({k}) uses {u}',ok,h)
      # letters: new wording, nothing else
      if js:
        pg.goto(base); pg.wait_for_timeout(100)
        letters=pg.evaluate("T.map(x=>x.f()).join('\\n')+TO.map(o=>o.x()).join('\\n')")
        check(tag,'letters/messages: «قناة الإعلانات بمجتمع الكمبوند», no «المجموعة العامة…», no «الساعة 3:00 م»',
              'قناة الإعلانات بمجتمع الكمبوند' in letters and 'المجموعة العامة لملاك الكمبوند' not in letters and 'الساعة 3:00 م' not in letters and 'التوكيل رقم 1251 لسنة 2022' in letters and 'c2e37a8233c62c115b4514bc613c1ee9b7babc64e910b68b9c0d203d8abf3490' in letters)
      # privacy: no name from the announcements channel anywhere in the page text or attributes (images excluded)
      html=re.sub(r'data:[a-z/+]+;base64,[A-Za-z0-9+/=]+','',pg.content()).lower()
      found=[n for n in PRIV if n in html]
      check(tag,'privacy: no channel names',not found,found)
      check(tag,'no page errors',not errs,errs)
      c.close()
    b.close()
print('FAILS',bad); sys.exit(1 if bad else 0)
