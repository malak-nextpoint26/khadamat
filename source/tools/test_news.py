# Third update (NEWS2.md): the expanded «الأخبار» view, on Chromium (Pixel 7) and WebKit (iPhone 13):
#   «قبل أن تتصرف» card verbatim; 20 item cards, each with a date (or «مبدأ مستقر»), one type tag, the text verbatim
#   (h3 = first sentence, p = the rest), its source and «اقرأ المصدر ↗» (https, _blank, noopener); newest first inside each topic;
#   electricity news kept under «الكهرباء والمرافق»; topic filter shows/hides correctly without changing the hash;
#   without JavaScript every topic shows under its heading; privacy (no person names, no developer/resort names in the new items).
# Usage: python test_news.py <path-or-url>
import sys,os,re,datetime,urllib.parse
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pageurl import page_url
from playwright.sync_api import sync_playwright
url=page_url(sys.argv[1]); base=url.split('#')[0]; bad=0
N=lambda s:re.sub(r'\s+',' ',s).strip()
def check(tag,name,ok,extra=''):
  global bad; bad+=not ok; print(tag,'|',name,'|','OK' if ok else 'FAIL',extra)
MONTHS=['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر']
TOPICS=[('wadia','الوديعة والصيانة','الوديعة والصيانة'),('taslim','التسليم','التسليم والتأخير'),('uqud','العقود','العقود (الحجز، الإذعان، الشرط الجزائي، الفسخ)'),
 ('masaha','المساحة','المساحة (عجز أو زيادة الأمتار)'),('kahraba','الكهرباء والمرافق','الكهرباء والمرافق'),('idara','الإدارة والرسوم','الإدارة والرسوم'),('qawanin','القوانين','القوانين والجهات')]
TAGS={'نقض','استئناف','أول درجة','قانون / قرار','دراسة / تقرير','نزاع قائم'}
BEFORE=['لا توقف سداد الأقساط من تلقاء نفسك. حق «حبس الثمن» يحتاج سبباً جدياً ثابتاً، والأفضل أن يُقرّه حكم، وإلا فقد تتعرض للفسخ وخصم الشرط الجزائي.',
 'وثّق كل إخلال كتابةً: خطاب أو إنذار على يد محضر، وصور، ومحضر معاينة.',
 'الإيصالات والعقد وملحقاته وجداول السداد هي سلاحك الأول؛ احفظ نسخاً منها.',
 'اسأل كتابةً عن وديعة الصيانة: أين أُودعت، وهل في حساب مستقل، وما عائدها.',
 'الشكوى لجهاز حماية المستهلك ممكنة في نزاعات الوحدات العقارية، لأن القضاء اعتبر المشتري «مستهلكاً».']
# (topic, date or None = «مبدأ مستقر», tag, text as in NEWS2.md, source, link host/path start)
ITEMS=[
 ('wadia','2026-12-07','نقض','المشتري يحق له حبس وديعة الصيانة إذا أخلّ المطور بالتسليم أو سلّم وحدة غير جاهزة. والقول بأن السداد يسبق التسليم دائماً لا يتفق مع الواقع.','برلماني','https://www.parlmany.com/News/2/622556/'),
 ('wadia','2026-09-19','دراسة / تقرير','دراسة قانونية حللت أكثر من 40 عقداً: ودائع صيانة تصل إلى 10% من الثمن، وأحياناً بلا حساب مستقل ولا عائد ولا كشوف دورية. واقترحت حساباً مصرفياً مستقلاً وجدولاً ملزماً لنقل الإدارة لاتحاد الشاغلين.','مصراوي','https://www.masrawy.com/news/realestate-news/details/2026/9/19/3050271'),
 ('wadia','2026-09-19','دراسة / تقرير','نفس الدراسة رصدت رسوم تنازل عند إعادة البيع بين 1% و5%، وتعويضات تأخير تسليم ضئيلة مقارنة بخسارة المشتري.','مصراوي','https://www.masrawy.com/news/realestate-news/details/2026/9/19/3050278'),
 ('wadia','2022-06-16','قانون / قرار','قرار رئيس مجلس الوزراء 2184 لسنة 2022 بضوابط بيع وحدات التطوير العقاري، ومنها حساب مستقل لكل مرحلة وضوابط مبالغ الصيانة.','نص القرار (موقع قانوني)','https://lawyeregypt.net/?p=22893'),
 ('taslim','2026-11-24','أول درجة','محكمة جنح بجنوب الجيزة تحبس مطوراً عقارياً سنة لتأخره في التسليم، ولمطالبته المشتري بمبالغ خارج الثمن المتفق عليه.','برلماني','https://www.parlmany.com/News/2/621277/'),
 ('taslim','2026-08-27','نقض','تأخير تسليم الوحدة يوجب تعويض المشتري عن الحرمان من الانتفاع، حتى لو كان العقد يجمع البيع مع الإدارة أو الإيجار («العقد المركب»).','برلماني','https://www.parlmany.com/News/2/613823/'),
 ('taslim','2026-08-04','نقض','تأخر استخراج تراخيص البناء ليس «قوة قاهرة» تعفي المطور من التسليم إذا باع وقبض الثمن قبل التراخيص؛ وأيدت النقض فسخ العقد ورد الثمن مع التعويض.','الوطن','https://www.elwatannews.com/news/details/8332886'),
 ('taslim','2026-04-06','نقض','عقد البيع الابتدائي، حتى غير المسجل، يعطي المشتري حق استلام الوحدة والحصول على ريعها من تاريخ التعاقد، ولا يحتج البائع بعدم التسجيل.','برلماني','https://www.parlmany.com/News/2/602197/'),
 ('uqud','2026-11-20','استئناف','مشترٍ عرض الأقساط بإنذارات عرض رسمية، فألزمت المحكمة الشركة بتحرير العقد النهائي رغم تمسكها بأقساط غير مسددة.','برلماني','https://www.parlmany.com/News/2/620776/'),
 ('uqud','2026-08-26','نقض','الشرط الجزائي المستقل في العقد (مثل خصم 10% عند الفسخ) لا يسقط تلقائياً بفسخ العقد. لذلك لا تتوقف عن السداد دون سند.','برلماني','https://www.parlmany.com/News/2/613739/'),
 ('uqud','2026-03-28','نقض','«استمارة حجز الوحدة» مع جدولها عقد بيع تام إذا حددت الوحدة والثمن، وليست مجرد وعد بالبيع.','برلماني','https://www.parlmany.com/News/2/601424/'),
 ('uqud','2026-02-18','دراسة / تقرير','تحقيق صحفي عن «عقود الإذعان» في عقود المطورين: شروط يصفها قانونيون بالتعسفية، وحظر التنازل، وأحكام اعتبرت تقاضي نسبة عند إعادة البيع غير قانوني.','أخبار اليوم','https://m.akhbarelyom.com/news/NewDetails/4775251/'),
 ('uqud','2026-02-02','نقض','يجوز للمشتري حبس الثمن حتى مع وجود شرط فاسخ في العقد، إذا قام سبب جدي يُخشى معه نزع الوحدة من يده (المادة 457 مدني).','برلماني','https://www.parlmany.com/News/2/595736/'),
 ('uqud','2025-08-06','دراسة / تقرير','وزارة الإسكان تقول إنها لا تتدخل في النزاعات التعاقدية وإن العقد هو المرجع، ومحامٍ يحذّر من وقف السداد فردياً دون حكم.','أموال الغد','https://amwalalghad.com/j7nd'),
 ('masaha','2026-10-18','نقض','عجز مساحة الوحدة يعطي المشتري حق حبس الثمن، وقبول البائع للسداد المتأخر يُسقط الشرط الفاسخ الصريح.','برلماني','https://www.parlmany.com/News/2/617766/'),
 ('masaha','2023-06-10','دراسة / تقرير','هل يجوز للمطور مطالبة المشتري بمبلغ يزيد على سعر الوحدة بعد البيع؟ الأصل لا، لأن العقد شريعة المتعاقدين، مع حالات استثنائية يقدّرها القاضي.','برلماني','https://www.parlmany.com/News/2/518410/'),
 ('masaha',None,'نقض','إذا ظهرت زيادة في مساحة المبيع، فالعبرة بما إذا كان الثمن حُدد جملة واحدة أم بسعر المتر (المادة 433 مدني). وفي نفس الحكم: لا يصح الاستناد لارتفاع تكاليف البناء وحدها لزيادة الثمن.','نص المبدأ (موقع قانوني)','https://lawyeregypt.net/'),
 ('idara','2026-07-25','نزاع قائم','شكاوى ملاك في منتجع بالساحل الشمالي من لوائح الدخول ورسوم الشواطئ والخدمات، وردود من الإدارة وملاك آخرين.','مصراوي','https://www.masrawy.com/news/realestate-news/details/2026/7/25/3023081/'),
 ('idara','2020-08-24','استئناف','تغريم مدير شركة تطوير سياحي 200 ألف جنيه ونشر الحكم في جريدتين، لأنها طالبت عميلاً بـ30 ألف جنيه رسوماً لنقل ملكية الوحدة ولم تنفذ قرار جهاز حماية المستهلك.','أموال الغد','https://amwalalghad.com/25ws'),
 ('qawanin','2025-04-07','نقض','بيع الوحدات العقارية يخضع لقانون حماية المستهلك: الوحدة «سلعة»، والمطور «مورد»، والمشتري «مستهلك».','نص الحكم (موقع قانوني)','https://lawyeregypt.net/?p=33038'),
]
EXTRA={'2026-08-26':'(تنبيه)','2020-08-24':'(جنح مستأنف اقتصادية)'}
CLOSING='مصادر هذه الصفحة صحف مصرية ومواقع قانونية منشورة، ورابط كل خبر بجانبه. هذه معلومات عامة للتوعية، وليست استشارة قانونية؛ قبل أي إجراء استشر محامياً بعقدك ومستنداتك.'
# electricity news kept as it was (NEWS2.md: «تبقى كما هي هنا»)
KAHRABA_KEEP=['اليوم السابع — 17 مايو 2026','11 نوفمبر 2024 · اليوم السابع','الطعن 160 لسنة 90 ق','الطعن رقم 16786 لسنة 87 ق','خصم 30%','دليل الجهات','القواعد والأرقام','تعليمات مختصرة']
PERSON=re.compile(r'(?<![\u0621-\u064A])(?:وال|بال|ال|لل|و|ب|ل)?(?:مستشار|محامي|محامى|محامية|أستاذ|قاضي|قاضى|سيد|دكتور)ة?\s+(?!(?:المختص|نفسه|في|فى|من|إلى|على|عن)\b)[ء-ي]{2,}')
COMPANIES=['مراسي','إعمار','اعمار','مارينا','سدر','نكست هوم','بالم هيلز','سوديك','ماونتن فيو','طلعت مصطفى','مدينتي','هايد بارك','تطوير مصر','أورا','لافيستا','الأهلي صبور','Emaar','Marassi','SODIC']
JS_CARDS='''()=>[...document.querySelectorAll('#news .topic')].map(t=>({t:t.dataset.t,h:t.querySelector('h2.th').innerText,vis:!!t.offsetParent,
  cards:[...t.querySelectorAll('article.nc')].map(a=>({dt:(a.querySelector('time')||{}).getAttribute?a.querySelector('time').getAttribute('datetime'):null,
   dtxt:(a.querySelector('time,.when')||{}).innerText||'',tags:[...a.querySelectorAll('.tg')].map(x=>x.innerText),tgx:(a.querySelector('.tgx')||{}).innerText||'',
   h3:a.querySelector('h3').innerText,p:[...a.querySelectorAll(':scope>p')].map(x=>x.innerText).join(' '),src:(a.querySelector('.nsrc')||{}).innerText||'',
   links:[...a.querySelectorAll('a')].map(x=>({href:x.href,t:x.innerText,tg:x.target,rel:x.rel})),vis:!!a.offsetParent}))}))'''
with sync_playwright() as p:
  for eng,dev in [('chromium','Pixel 7'),('webkit','iPhone 13')]:
    b=getattr(p,eng).launch(); tag=f'{eng}/{dev}'
    for js in (True,False):
      c=b.new_context(**p.devices[dev],java_script_enabled=js); pg=c.new_page(); pg.goto(base+'#news'); pg.wait_for_timeout(300)
      T=f'{tag} {"JS" if js else "no-JS"}'
      topics=pg.evaluate(JS_CARDS)
      check(T,'#news view open, topics in order with their headings',pg.locator('#news').is_visible() and [(t['t'],N(t['h'])) for t in topics]==[(k,h) for k,_,h in TOPICS],[t['t'] for t in topics])
      check(T,'every topic and every card visible' if not js else 'all topics visible before filtering',all(t['vis'] for t in topics) and all(c_['vis'] for t in topics for c_ in t['cards']))
      cards=[(t['t'],c_) for t in topics for c_ in t['cards']]
      check(T,f'{len(ITEMS)} item cards',len(cards)==len(ITEMS),len(cards))
      if not js:
        check(T,'filter chips hidden without JS (they need JS); all items shown under topic headings',not pg.locator('#nfilter').is_visible()); c.close(); continue
      # card content, order and links
      for (tk,c_),(et,ed,etag,etext,esrc,ehref) in zip(cards,ITEMS):
        lab=ed or 'مبدأ مستقر'
        dtok=(c_['dt']==ed and N(c_['dtxt'])==(f'{int(ed[8:])} {MONTHS[int(ed[5:7])-1]} {ed[:4]}' if ed else '')) if ed else (c_['dt'] is None and N(c_['dtxt'])=='مبدأ مستقر')
        lk=c_['links']
        ok=(tk==et and dtok and c_['tags']==[etag] and etag in TAGS and N(c_['tgx'])==EXTRA.get(ed,'') and N(c_['h3']+' '+c_['p'])==N(etext)
            and N(c_['src'])=='المصدر: '+esrc and len(lk)==1 and urllib.parse.unquote(lk[0]['href']).startswith(urllib.parse.unquote(ehref))
            and lk[0]['href'].startswith('https://') and N(lk[0]['t'])=='اقرأ المصدر ↗' and lk[0]['tg']=='_blank' and 'noopener' in lk[0]['rel'])
        check(T,f'card {tk} {lab} {etag}: date, tag, text verbatim, source, «اقرأ المصدر ↗» https _blank noopener',ok,'' if ok else c_)
      for t in topics:
        ds=[c_['dt'] for c_ in t['cards']]; dated=[d for d in ds if d]
        okord=dated==sorted(dated,reverse=True) and ds[:len(dated)]==dated and all(datetime.date.fromisoformat(d) for d in dated)
        if t['cards']: check(T,f'{t["t"]}: newest first, «مبدأ مستقر» last',okord,ds)
      kt=N(pg.locator('#news .topic[data-t="kahraba"]').inner_text())
      check(T,'electricity news kept under «الكهرباء والمرافق»',all(k in kt for k in KAHRABA_KEEP) and pg.locator('#news .topic[data-t="kahraba"] .item').count()==13,[k for k in KAHRABA_KEEP if k not in kt])
      bt=[N(x) for x in pg.locator('#news section.before li').all_inner_texts()]
      check(T,'«قبل أن تتصرف» card: 5 rules verbatim, above the filter',bt==BEFORE and pg.evaluate("document.querySelector('#news section.before').compareDocumentPosition(document.getElementById('nfilter'))&4")>0,bt)
      check(T,'closing text verbatim',CLOSING in N(pg.locator('#news').inner_text()))
      # filter
      chips=[(x.get_attribute('data-f'),N(x.inner_text())) for x in pg.locator('#nfilter button').all()]
      check(T,'filter chips: الكل | الوديعة والصيانة | التسليم | العقود | المساحة | الكهرباء والمرافق | الإدارة والرسوم | القوانين',chips==[('all','الكل')]+[(k,l) for k,l,_ in TOPICS],chips)
      for k,l,_ in TOPICS+[('all','الكل','')]:
        pg.locator(f'#nfilter button[data-f="{k}"]').click(); pg.wait_for_timeout(80)
        vis=[t['t'] for t in pg.evaluate(JS_CARDS) if t['vis']]
        exp=[t for t,_,_ in TOPICS] if k=='all' else [k]
        pressed=pg.locator('#nfilter button[aria-pressed="true"]').get_attribute('data-f')
        check(T,f'filter «{l}» shows {"all" if k=="all" else "only its topic"}, hash stays #news',vis==exp and pressed==k and pg.evaluate('location.hash')=='#news' and pg.locator('#news').is_visible(),(vis,pg.url))
      pg.locator('#nfilter button[data-f="qawanin"]').click(); pg.locator('#xref2184').click(); pg.wait_for_timeout(300)
      top,vh=pg.evaluate("[document.getElementById('n-2184').getBoundingClientRect().top,innerHeight]")
      check(T,'«اعرض البطاقة» (القوانين → قرار 2184) opens its card in «الوديعة والصيانة»',pg.locator('#n-2184').is_visible() and -2<=top<vh-80 and pg.evaluate('location.hash')=='#news',top)
      pg.locator('#nfilter button[data-f="all"]').click()
      # privacy
      newtext=N(' '.join(pg.locator(f'#news .topic[data-t="{k}"]').inner_text() for k,_,_ in TOPICS if k!='kahraba')+' '+pg.locator('#news section.before').inner_text())
      alltext=N(pg.locator('#news').inner_text())
      check(T,'no person names (المستشار/المحامي/الأستاذ… + name) in the news',not PERSON.search(alltext),PERSON.findall(alltext))
      check(T,'no developer / resort names in the new items',not [x for x in COMPANIES if x in newtext],[x for x in COMPANIES if x in newtext])
      # header + section bar entry points
      pg.goto(base); pg.wait_for_timeout(150)
      for sel in ['nav.secbar a.sec[href="#news"]','.hero a.hnews[href="#news"]']:
        el=pg.locator(sel); ok=el.count()==1 and N(el.inner_text())=='📰 الأخبار' and el.is_visible()
        if ok: el.click(); pg.wait_for_timeout(200); ok=pg.url.endswith('#news') and pg.locator('#news').is_visible() and not pg.locator('.hero').is_visible()
        check(T,f'«📰 الأخبار» {sel.split()[0]} opens the news',ok); pg.goto(base); pg.wait_for_timeout(100)
      c.close()
    b.close()
print('FAILS',bad); sys.exit(1 if bad else 0)
