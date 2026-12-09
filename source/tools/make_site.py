# Link (hosted) version: same page, wording adapted for a public URL; packaged as index.html in a zip.
import sys,os,zipfile
src,outdir=sys.argv[1],sys.argv[2]
s=open(src).read()
R=[
('<li>هذه الصفحة ملف مستقل يُفتح على جهازك، ولا ترتبط بأي موقع أو خادم.</li>','<li>الصفحة منشورة على رابط عام، لكنها لا تحتوي على أي نموذج يُرسَل إلى الموقع، ولا تستعمل ملفات تتبّع (كوكيز) ولا إحصاءات.</li>'),
('<li>لا تجمع أي بيانات ولا تحفظها. ما تكتبه يبقى على جهازك، ويُمحى عند إغلاق الصفحة.</li>','<li>لا تجمع أي بيانات ولا تحفظها. ما تكتبه يبقى في متصفحك على جهازك، ويُمحى عند إغلاق الصفحة.</li>'),
('<li>الملف صار ملكك على جهازك: احتفظ به، وعدّل في الكلام كما تحب قبل الإرسال أو الطباعة، وشاركه مع من تريد.</li>','<li>الكلام كله قابل للتعديل قبل الإرسال أو الطباعة، وشارك الرابط مع من تريد.</li>'),
('الصفحة لا تجمع بيانات ولا تتصل بأي خادم','الصفحة لا تجمع بيانات ولا ترسل ما تكتبه إلى أي موقع'),
('أخبرنا لنحدّث الملف.','أخبرنا لنحدّث الصفحة.'),
('<meta name="color-scheme" content="light dark">','<meta name="color-scheme" content="light dark">\n<meta name="description" content="خطوات وخطابات جاهزة لكل وحدة بخصوص المديونية الظاهرة على العدادات الكودية، مع الأخبار والقرارات وروابطها.">\n<meta property="og:title" content="طريقة التعامل مع مديونية عدادات الكهرباء">\n<meta property="og:description" content="خطوات وخطابات جاهزة لكل وحدة، مع الأخبار والقرارات وروابطها.">\n<meta name="robots" content="noindex">'),
]
for a,b in R:
  assert a in s,a[:40]; s=s.replace(a,b)
os.makedirs(outdir,exist_ok=True)
open(os.path.join(outdir,'index.html'),'w',encoding='utf-8',newline='\n').write(s)
print(os.path.join(outdir,'index.html'))
