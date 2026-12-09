# Link (hosted) version: same page, wording adapted for a public URL; packaged as index.html in a zip.
import sys,os,zipfile
src,outdir=sys.argv[1],sys.argv[2]
s=open(src).read()
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from site_config import SITE_URL
TITLE='بوابة ملاك نيكست بوينت — دليل طلبات الكهرباء'
# link preview (WhatsApp / Facebook / X). The image is served next to index.html; the page itself never loads it.
OG='\n'.join([
 '<meta property="og:type" content="website">',
 '<meta property="og:locale" content="ar_AR">',
 '<meta property="og:site_name" content="بوابة ملاك نيكست بوينت">',
 f'<meta property="og:title" content="{TITLE}">',
 '<meta property="og:description" content="خطوات واضحة ورسائل جاهزة لكل وحدة، وآخر الأخبار بروابطها. مبادرة مستقلة من الملاك، ولا تجمع أي بيانات.">',
 f'<meta property="og:url" content="{SITE_URL}">',
 f'<meta property="og:image" content="{SITE_URL}og.png">',
 '<meta property="og:image:type" content="image/png">',
 '<meta property="og:image:width" content="1200">',
 '<meta property="og:image:height" content="630">',
 '<meta property="og:image:alt" content="بوابة ملاك نيكست بوينت — دليل طلبات الكهرباء والعدادات الكودية">',
 '<meta name="twitter:card" content="summary_large_image">',
 f'<meta name="twitter:title" content="{TITLE}">',
 '<meta name="twitter:description" content="خطوات واضحة ورسائل جاهزة لكل وحدة، وآخر الأخبار بروابطها. مبادرة مستقلة من الملاك، ولا تجمع أي بيانات.">',
 f'<meta name="twitter:image" content="{SITE_URL}og.png">'])
R=[
('<li>هذه الصفحة ملف مستقل يُفتح على جهازك، ولا ترتبط بأي موقع أو خادم.</li>','<li>الصفحة منشورة على رابط عام، لكنها لا تحتوي على أي نموذج يُرسَل إلى الموقع، ولا تستعمل ملفات تتبّع (كوكيز) ولا إحصاءات.</li>'),
('<li>لا تجمع أي بيانات ولا تحفظها. ما تكتبه يبقى على جهازك، ويُمحى عند إغلاق الصفحة.</li>','<li>لا تجمع أي بيانات ولا تحفظها. ما تكتبه يبقى في متصفحك على جهازك، ويُمحى عند إغلاق الصفحة.</li>'),
('<li>الملف صار ملكك على جهازك: احتفظ به، وعدّل في الكلام كما تحب قبل الإرسال أو الطباعة، وشاركه مع من تريد.</li>','<li>الكلام كله قابل للتعديل قبل الإرسال أو الطباعة، وشارك الرابط مع من تريد.</li>'),
('الصفحة لا تجمع بيانات ولا تتصل بأي خادم','الصفحة لا تجمع بيانات ولا ترسل ما تكتبه إلى أي موقع'),
('أخبرنا لنحدّث الملف.','أخبرنا لنحدّث الصفحة.'),
('<meta name="color-scheme" content="light dark">','<meta name="color-scheme" content="light dark">\n<meta name="description" content="خطوات وخطابات جاهزة لكل وحدة بخصوص المديونية الظاهرة على العدادات الكودية، مع الأخبار والقرارات وروابطها.">\n'+OG+'\n<meta name="robots" content="noindex">'),
]
for a,b in R:
  assert a in s,a[:40]; s=s.replace(a,b)
os.makedirs(outdir,exist_ok=True)
open(os.path.join(outdir,'index.html'),'w',encoding='utf-8',newline='\n').write(s)
import shutil
shutil.copyfile(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','src','og.png'),os.path.join(outdir,'og.png'))
print(os.path.join(outdir,'index.html'))
