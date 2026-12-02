import re,sys,json,os,shutil
SRC='.'
preview = len(sys.argv)>1 and sys.argv[1]=='preview'
s=open(f'{SRC}/_source/index.original.html',encoding='utf-8').read()
# ---- extract existing blocks
def grab(sid):
    m=re.search(r'<section id="%s"[^>]*>.*?</section>'%sid,s,re.S); return m.group(0)
blocks={k:grab(k) for k in ['school-news','english-dept','portals-hub','curriculum','games-hub','video-hub','feed-posts']}
m0=re.search(r'<section class="relative py-12.*?</section>',s,re.S); about=m0.group(0)
about=about.replace('<section class="relative','<section id="about" class="relative',1)
# the news block in source is preceded by comment; keep everything else (modals) outside main
head=s[:s.index('<!-- الشريط الإداري العلوي -->')]
tail_start=s.index('</main>')
tail=s[tail_start:]
# modals between </main> and <footer> kept; replace footer
ftr_start=tail.index('<footer'); ftr_end=tail.index('</footer>')+9
modals=tail[len('</main>'):ftr_start]
rest=tail[ftr_end:]

# ---- head: palette
head=head.replace("gold: { 400: '#e0b85c', 500: '#c59b3f', 600: '#a37d2c' }",
 "gold: { 400: '#e0b85c', 500: '#c59b3f', 600: '#a37d2c' },\n            khareef: { 950:'#04201a', 900:'#07342a', 800:'#0b4a3b', 700:'#0f6a53', 500:'#1fa37a', 400:'#4cc9a0', 300:'#a6e8cf' },\n            sea: { 500:'#0e86a3', 400:'#38b6d3' }")
head=head.replace("video { outline: none; }","""video { outline: none; }
    html { scroll-behavior: smooth; scroll-padding-top: 110px; }
    .khareef-card { background: linear-gradient(160deg, rgba(11,74,59,.88), rgba(7,22,44,.9)); border:1px solid rgba(76,201,160,.35); }
    .hero-photo { background-image: linear-gradient(180deg, rgba(3,10,20,.55) 0%, rgba(4,32,26,.78) 70%, #030a14 100%), url('dhofar/dhofar2.jpg'); background-size: cover; background-position: center; }
    .nav-link { position:relative; padding:.35rem 0; }
    .nav-link::after { content:''; position:absolute; bottom:-2px; right:0; width:0; height:2px; background:#4cc9a0; transition:width .25s; }
    .nav-link:hover::after { width:100%; }
    .gal-item img { transition: transform .5s; } .gal-item:hover img { transform: scale(1.06); }""")

# ---- header
def nav(href,key,ar): return f'<a href="{href}" class="nav-link hover:text-khareef-300 transition" data-key="{key}">{ar}</a>'
NAV=[('#school-news','n_news','الأخبار'),('#about','n_about','عن المدرسة'),('#curriculum','n_academics','الأكاديمي'),('#english-dept','n_english','قسم الإنجليزي'),('#excellence','n_excellence','التميّز'),('#dhofar','n_dhofar','ظفار وصلالة'),('#games-hub','n_life','الحياة الطلابية'),('#portals-hub','n_resources','المصادر')]
topbar='''<aside class="bg-khareef-950 border-b border-khareef-500/30 px-4 py-2 text-xs"><div class="max-w-7xl mx-auto flex flex-wrap justify-between items-center gap-2">
<div class="flex items-center gap-3 text-slate-300"><span class="px-2.5 py-0.5 rounded-full bg-khareef-500/15 text-khareef-300 font-bold border border-khareef-500/40 flex items-center gap-1.5"><i class="fa-solid fa-graduation-cap"></i> <span data-key="top_country">سلطنة عُمان</span> • <span data-key="top_ministry">وزارة التعليم</span></span><span class="hidden sm:inline" data-key="top_location">المديرية العامة للتعليم بمحافظة ظفار • ولاية صلالة</span></div>
<div class="flex items-center gap-4"><a href="https://x.com/EduGovDhf8101" target="_blank" rel="noopener noreferrer" class="text-gold-400 hover:text-white transition flex items-center gap-1.5 font-bold"><i class="fa-brands fa-x-twitter"></i> <span>@EduGovDhf8101</span></a><span class="text-slate-600">|</span>
<button id="langToggle" class="px-3.5 py-1 rounded-md bg-royal-800 text-gold-400 hover:bg-gold-500 hover:text-royal-950 font-black transition border border-gold-500/30 text-xs shadow-sm">English</button></div></div></aside>'''
# reuse platforms dropdown from original header
dd=re.search(r'<div class="relative">\s*<button id="platformsDropdownBtn".*?</div>\s*</div>\s*</div>\s*</header>',s,re.S).group(0)
dd=dd[:dd.rindex('</div>')]  # strip closing of flex container
dd=dd[:dd.rindex('</header>')] if '</header>' in dd else dd
header=f'''<header class="sticky top-0 z-40 bg-royal-950/95 backdrop-blur-md border-b border-khareef-500/30 shadow-lg shadow-black/40">
<div class="max-w-7xl mx-auto px-4 py-3 flex items-center justify-between gap-4">
<a href="#top" class="flex items-center gap-3 min-w-0"><div class="w-14 h-16 md:w-16 md:h-[4.75rem] rounded-xl bg-white border-2 border-gold-500/70 p-1 flex items-center justify-center overflow-hidden flex-shrink-0 shadow-lg"><img src="logo-moe.png" alt="شعار وزارة التعليم" class="w-full h-full object-contain"></div>
<div class="min-w-0"><h1 class="text-lg md:text-2xl font-black text-white tracking-tight truncate" data-key="brand_title">مدرسة ظفار للبنين (11-12)</h1><p class="text-[10px] md:text-xs text-khareef-300 font-bold tracking-wider uppercase truncate" data-key="brand_sub">Dhofar Post-Basic School for Boys (11-12)</p></div></a>
<nav class="hidden xl:flex items-center gap-5 text-sm font-bold text-slate-200">{"".join(nav(*n) for n in NAV)}</nav>
{dd}
</div>
<nav class="xl:hidden border-t border-slate-800 overflow-x-auto"><div class="flex gap-5 px-4 py-2 text-xs font-bold text-slate-200 whitespace-nowrap">{"".join(nav(*n) for n in NAV)}</div></nav>
</header>'''

# ---- hero
stats=[('١١–١٢','الصفان الدراسيان','st1'),('169','مدرسة حكومية في محافظة ظفار*','st2'),('+72 ألف','طالب وطالبة في ظفار*','st3'),('100%','علامة كاملة من ظفار في دبلوم 2026','st4')]
hero=f'''<section id="top" class="hero-photo relative px-4 pt-20 pb-10 md:pt-32 md:pb-14 overflow-hidden"><div class="relative max-w-7xl mx-auto">
<div class="max-w-3xl space-y-5">
<span class="inline-flex items-center gap-2 text-xs font-black text-khareef-300 bg-khareef-900/70 px-3 py-1.5 rounded-full border border-khareef-500/40"><i class="fa-solid fa-location-dot"></i> <span data-key="hero_location">صلالة - محافظة ظفار</span></span>
<h2 class="text-4xl md:text-6xl font-black text-white leading-tight" data-key="hero2_title">من أرض اللبان والخريف.. نصنع متعلّمين متميزين</h2>
<p class="text-slate-200 text-base md:text-lg leading-relaxed max-w-2xl" data-key="hero2_desc">مدرسة ظفار للبنين (11-12) في قلب صلالة: تحصيل علمي متميز، وأنشطة طلابية، وهوية عُمانية أصيلة بين جبال ظفار الخضراء وسواحلها.</p>
<div class="flex flex-wrap gap-3 pt-2"><a href="#about" class="px-6 py-3 rounded-xl bg-khareef-500 hover:bg-khareef-400 text-royal-950 font-black text-sm transition shadow-lg shadow-khareef-500/30"><span data-key="hero2_btn1">تعرّف على مدرستنا</span></a><a href="#dhofar" class="px-6 py-3 rounded-xl bg-white/10 hover:bg-white/20 text-white font-bold text-sm transition border border-white/30 backdrop-blur"><span data-key="hero2_btn2">اكتشف ظفار وصلالة</span></a></div></div>
<div class="grid grid-cols-2 md:grid-cols-4 gap-3 md:gap-4 mt-12">{"".join(f'<div class="rounded-2xl bg-royal-950/80 backdrop-blur border border-khareef-500/30 p-4 text-center"><div class="text-2xl md:text-3xl font-black text-gold-400">{a}</div><div class="text-[11px] md:text-xs text-slate-300 mt-1" data-key="{k}">{b}</div></div>' for a,b,k in stats)}</div>
<p class="text-[10px] text-slate-400 mt-2"><span data-key="stats_note">* المصدر: صحيفة الوطن، 29 نوفمبر 2026</span></p>
</div></section>'''

# ---- quick links
ql=[('fa-book-open','للطلبة','Students','#curriculum','khareef-400'),('fa-chalkboard-user','للمعلمين','Teachers','#portals-hub','gold-400'),('fa-newspaper','آخر الأخبار','Latest news','#school-news','sea-400'),('fa-gamepad','ألعاب تعليمية','Learning games','#games-hub','khareef-300')]
quick='<section class="bg-khareef-900/50 border-y border-khareef-500/20 px-4 py-5"><div class="max-w-7xl mx-auto grid grid-cols-2 md:grid-cols-4 gap-3">'+"".join(f'<a href="{h}" class="flex items-center justify-center gap-3 py-3 rounded-xl bg-royal-900/70 hover:bg-khareef-800 border border-slate-700/70 hover:border-khareef-400 transition font-black text-sm text-white"><i class="fa-solid {i} text-{c} text-lg"></i><span data-key="ql{n}">{a}</span></a>' for n,(i,a,e,h,c) in enumerate(ql))+'</div></section>'

# ---- excellence
S='https://www.omandaily.om/%D8%B9%D9%85%D8%A7%D9%86-%D8%A7%D9%84%D9%8A%D9%88%D9%85/na/%D8%B9%D9%84%D9%8A-%D8%A7%D9%84%D9%83%D8%AB%D9%8A%D8%B1%D9%8A-%D9%84%D8%B9%D9%85%D8%A7%D9%86-100-%D9%81%D9%8A-%D8%A7%D9%84%D8%AF%D8%A8%D9%84%D9%88%D9%85-%D8%A7%D9%84%D8%B9%D8%A7%D9%85-%D8%AB%D9%85%D8%B1%D8%A9-%D8%B9%D8%A7%D9%85-%D9%85%D9%86-%D8%A7%D9%84%D8%A7%D9%86%D8%B6%D8%A8%D8%A7%D8%B7-%D9%88%D8%B7%D9%85%D9%88%D8%AD%D9%8A-%D8%A3%D9%86-%D8%A3%D8%AE%D8%AF%D9%85-%D8%A7%D9%84%D9%88%D8%B7%D9%86-%D8%B7%D8%A8%D9%8A%D8%A8%D8%A7'
qa=[('كيف كان الشعور عند إعلان النتيجة؟','فرحة تفوق الوصف، لأنه رأى السعادة في وجوه والديه وأسرته. كان يتمنى معدلاً مرتفعاً لكنه لم يجزم بالعلامة الكاملة.'),
('ما سرّ التفوق؟','خطة واضحة من أول العام: تنظيم الوقت، والتركيز على أهداف كل وحدة، ثم تدريب مكثف على الأسئلة، ثم مرحلة مراجعة نهائية مستقلة.'),
('ما دور المدرسة والأسرة؟','أشاد بمعلميه وبالتغذية الراجعة المستمرة التي كشفت له نقاط ضعفه، وبأسرته التي وفّرت الهدوء والبيئة المناسبة للمذاكرة.'),
('رسالته لطلبة الدبلوم','استثمروا الوقت من بداية العام، ولا تؤجلوا المذاكرة، ولا تستسلموا للإحباط. الاجتهاد والتنظيم والثقة بالله مفاتيح النجاح.')]
excellence=f'''<section id="excellence" class="py-16 px-4 bg-gradient-to-b from-royal-950 to-khareef-950 border-t border-slate-800"><div class="max-w-5xl mx-auto space-y-8">
<div class="text-center space-y-2"><span class="text-xs font-bold text-gold-400 uppercase tracking-widest flex items-center justify-center gap-2"><i class="fa-solid fa-trophy"></i> <span data-key="ex_tag">التميّز • Excellence</span></span><h3 class="text-2xl md:text-4xl font-black text-white" data-key="ex_title">لقاء مع طالب من ظفار حقق 100%</h3><p class="text-xs md:text-sm text-slate-300 max-w-2xl mx-auto" data-key="ex_sub">علي بن مسعود الكثيري، دبلوم التعليم العام 2025/2026، محافظة ظفار</p></div>
<div class="khareef-card rounded-3xl p-5 md:p-8 shadow-2xl grid md:grid-cols-2 gap-8 items-center">
<div class="space-y-4"><div class="flex items-center gap-3"><div class="w-14 h-14 rounded-2xl bg-gold-500/15 border border-gold-500/40 flex items-center justify-center flex-shrink-0"><span dir="ltr" class="text-gold-400 font-black text-lg">100%</span></div><p class="text-white font-black text-lg" data-key="ex_name">علي بن مسعود الكثيري</p></div>
<p class="text-slate-100 text-sm md:text-base leading-relaxed" data-key="ex_intro">لقاء إذاعة سلطنة عُمان، برنامج «أثير الخريف»، مع المتفوق علي الكثيري الذي حقق العلامة الكاملة في دبلوم التعليم العام.</p>
<a href="https://x.com/GeneralRadio/status/2078174022567903384" target="_blank" rel="noopener noreferrer" class="inline-flex px-5 py-2.5 rounded-xl bg-khareef-500 hover:bg-khareef-400 text-royal-950 font-black text-xs transition items-center gap-2"><i class="fa-brands fa-x-twitter"></i> <span data-key="ex_btn1">شاهد على منصة X</span></a>
<p class="text-[10px] text-slate-400" data-key="ex_note">المصدر: حساب إذاعة سلطنة عُمان @GeneralRadio على X، 17 يوليو 2026. الحقوق محفوظة لأصحابها.</p></div>
<div class="flex justify-center" dir="ltr"><blockquote class="twitter-tweet" data-lang="ar" data-theme="dark" data-dnt="true"><a href="https://twitter.com/GeneralRadio/status/2078174022567903384">إذاعة سلطنة عُمان على X</a></blockquote><script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script></div>
</div></div></section>'''

# ---- dhofar
cr=json.load(open('_source/credits.json'))
bytitle={c['file']:c for c in cr}
gal=[('dhofar1.jpg','شلالات وادي دربات','Wadi Darbat waterfalls'),('dhofar2.jpg','طريق صلالة وسط ضباب الخريف','Salalah road in the khareef mist'),('dhofar4.jpg','الإبل على طريق جبلي في الخريف','Camels on a khareef mountain road'),('dhofar5.jpg','شاطئ المغسيل','Mughsail beach'),('dhofar6.jpg','عين رزات','Ain Razat'),('dhofar7.jpg','بحيرة وادي دربات','Wadi Darbat lake'),('dhofar8.jpg','عين حمران في بداية الخريف','Ain Hamran at the start of khareef'),('dhofar9.jpg','شجرة اللبان في جبال صلالة','A frankincense tree in the Salalah mountains')]
EN={}
def T(key,en): EN[key]=en
gal_html=''
for n,(f,ar,en) in enumerate(gal):
    c=bytes_c=bytitle[f]; a=c['author'] if not c['author'].startswith('http') else 'Flickr'
    a=a.replace('No machine-readable author provided. ','')
    span=''
    T(f'gal{n}',en)
    gal_html+=f'<figure class="gal-item relative overflow-hidden rounded-2xl border border-khareef-500/30 {span} min-h-[180px]"><img src="dhofar/{f}" alt="{ar}" loading="lazy" class="absolute inset-0 w-full h-full object-cover"><figcaption class="absolute bottom-0 inset-x-0 p-3 bg-gradient-to-t from-black/85 to-transparent text-white text-xs font-bold" data-key="gal{n}">{ar}</figcaption></figure>'
credits=' • '.join(f'<a class="underline hover:text-khareef-300" href="{c["page"]}" target="_blank" rel="noopener noreferrer">{c["file"].replace("dhofar","Photo ").replace(".jpg","")}: {(c["author"].replace("No machine-readable author provided. ","") if not c["author"].startswith("http") else "Flickr")[:28]} ({c["license"]})</a>' for c in cr if c['file'] in [g[0] for g in gal])
facts=[('fa-mountain-sun','أكبر محافظات السلطنة','Oman\'s largest governorate','تقع في جنوب عُمان وعاصمتها ولاية صلالة، وتمتد من البحر العربي إلى حدود الربع الخالي.','In southern Oman, with Salalah as its capital, stretching from the Arabian Sea to the edge of the Empty Quarter.','d1'),
('fa-cloud-rain','الخريف في صلالة','Khareef in Salalah','موسم الأمطار الموسمية من أواخر يونيو إلى سبتمبر تقريباً: رذاذ وضباب وجبال خضراء، ويقصدها الزوار من الخليج والعالم.','The monsoon season from roughly late June to September: drizzle, mist and green mountains that draw visitors from the Gulf and beyond.','d2'),
('fa-tree','أرض اللبان','Land of Frankincense','يُنتج اللبان العُماني في جبال ظفار، ومواقع «أرض اللبان» (خور روري والبليد وغيرهما) مدرجة على قائمة اليونسكو للتراث العالمي.','Omani frankincense grows in the Dhofar mountains, and the "Land of Frankincense" sites (Khor Rori, Al Baleed and others) are UNESCO World Heritage.','d3'),
('fa-water','عيون وشواطئ وشلالات','Springs, beaches and waterfalls','وادي دربات، عين رزات، عين حمران، وشاطئ المغسيل بنوافيره الطبيعية.','Wadi Darbat, Ain Razat, Ain Hamran, and Mughsail beach with its natural blowholes.','d4')]
for a,b,e,x,y,k in facts: T(k+'t',e); T(k+'d',y)
fact_html=''.join(f'<div class="rounded-2xl bg-royal-950/60 border border-khareef-500/30 p-5 space-y-2"><i class="fa-solid {i} text-khareef-400 text-2xl"></i><h4 class="font-black text-white text-sm" data-key="{k}t">{t}</h4><p class="text-slate-300 text-xs leading-relaxed" data-key="{k}d">{d}</p></div>' for i,t,_,d,_,k in facts)
dhofar=f'''<section id="dhofar" class="py-16 px-4 bg-gradient-to-b from-khareef-950 via-khareef-900 to-royal-950 border-t border-khareef-500/30"><div class="max-w-7xl mx-auto space-y-10">
<div class="text-center space-y-2"><span class="text-xs font-bold text-khareef-300 uppercase tracking-widest flex items-center justify-center gap-2"><i class="fa-solid fa-leaf"></i> <span data-key="dh_tag">ظفار • صلالة • الخريف</span></span><h3 class="text-2xl md:text-4xl font-black text-white" data-key="dh_title">بيئتنا: ظفار وصلالة وخريفها</h3><p class="text-xs md:text-sm text-slate-300 max-w-2xl mx-auto" data-key="dh_sub">مدرستنا في صلالة، المدينة التي تتحول كل صيف إلى لوحة خضراء.</p></div>
<div class="grid md:grid-cols-4 gap-4 md:auto-rows-[210px]">{gal_html}</div>
<div class="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">{fact_html}</div>
<p dir="ltr" class="text-[10px] text-slate-400 leading-relaxed"><span data-key="dh_credit">الصور من ويكيميديا كومنز بتراخيص حرة، مع نسب كل صورة لصاحبها:</span> {credits}</p></div></section>'''
for k,(a,b,e,x,y,_) in zip(['d1','d2','d3','d4'],facts): pass
# translations for facts titles
for a,b,e,x,y,k in facts: pass
# ---- footer
footer=f'''<footer class="bg-khareef-950 border-t-4 border-khareef-500 text-slate-300"><div class="max-w-7xl mx-auto px-4 py-10 grid sm:grid-cols-2 lg:grid-cols-4 gap-8 text-xs">
<div class="space-y-3"><h5 class="text-white font-black text-sm" data-key="f_school">مدرسة ظفار للبنين (11-12)</h5><p class="leading-relaxed" data-key="f_addr">صلالة، محافظة ظفار، سلطنة عُمان</p><p class="leading-relaxed text-slate-400" data-key="f_desc">موقع تعريفي بالمدرسة وقسم اللغة الإنجليزية وأخبار المدرسة.</p></div>
<div class="space-y-2"><h5 class="text-khareef-300 font-black text-sm" data-key="f_explore">استكشف</h5>{"".join(f'<a href="{h}" class="block hover:text-white" data-key="{k}">{a}</a>' for h,k,a in NAV[:4])}</div>
<div class="space-y-2"><h5 class="text-khareef-300 font-black text-sm" data-key="f_more">المزيد</h5>{"".join(f'<a href="{h}" class="block hover:text-white" data-key="{k}">{a}</a>' for h,k,a in NAV[4:])}</div>
<div class="space-y-2"><h5 class="text-khareef-300 font-black text-sm" data-key="f_follow">تابعنا</h5><a href="https://x.com/EduGovDhf8101" target="_blank" rel="noopener noreferrer" class="block hover:text-white"><i class="fa-brands fa-x-twitter ml-1.5"></i>@EduGovDhf8101</a><a href="https://home.moe.gov.om/index.moe" target="_blank" rel="noopener noreferrer" class="block hover:text-white"><i class="fa-solid fa-graduation-cap ml-1.5"></i><span data-key="portal_moe">البوابة التعليمية لسلطنة عُمان</span></a></div></div>
<div class="border-t border-khareef-500/20 py-4 text-center text-[11px] text-slate-500"><p data-key="footer_rights">جميع الحقوق محفوظة © 2026 مدرسة ظفار للبنين (11-12) • صلالة، محافظة ظفار، سلطنة عُمان</p></div></footer>'''

# ---- assemble
main='<main class="flex-grow">'+'\n'.join([hero,blocks['school-news'],quick,about,blocks['curriculum'],blocks['english-dept'],excellence,dhofar,blocks['games-hub'],blocks['video-hub'],blocks['portals-hub'],blocks['feed-posts']])+'</main>'
out=head+topbar+header+main+modals+footer+rest
# translations
en_new={'n_about':'About','n_academics':'Academics','n_english':'English Dept.','n_news':'News','n_excellence':'Excellence','n_dhofar':'Dhofar & Salalah','n_life':'Student Life','n_resources':'Resources',
'hero2_title':'From the land of frankincense and khareef, we shape outstanding learners','hero2_desc':'Dhofar School for Boys (11-12) in the heart of Salalah: strong academic results, student activities and a proud Omani identity between Dhofar\'s green mountains and its coast.','hero2_btn1':'Get to know our school','hero2_btn2':'Discover Dhofar & Salalah',
'st1':'Grades','st2':'government schools in Dhofar*','st3':'students in Dhofar*','st4':'perfect score from Dhofar, 2026 diploma','stats_note':'* Source: Al Watan newspaper, 29 Nov 2026',
'ql0':'Students','ql1':'Teachers','ql2':'Latest news','ql3':'Learning games',
'ex_tag':'Excellence','ex_title':'Interview with a Dhofar student who scored 100%','ex_sub':'Ali bin Masoud Al-Kathiri, General Education Diploma 2025/2026, Dhofar Governorate','ex_name':'Ali bin Masoud Al-Kathiri','ex_intro':'Oman Radio, program "Athir Al-Khareef": a talk with Ali Al-Kathiri, who earned a perfect score in the General Education Diploma.','ex_btn1':'Watch on X','ex_note':'Source: Oman Radio account @GeneralRadio on X, 17 July 2026. All rights belong to their owners.',
'dh_tag':'Dhofar • Salalah • Khareef','dh_title':'Our home: Dhofar, Salalah and the khareef','dh_sub':'Our school is in Salalah, the city that turns into a green canvas every summer.','dh_credit':'Photos from Wikimedia Commons under free licenses, each credited to its author:',
'f_school':'Dhofar School for Boys (11-12)','f_addr':'Salalah, Dhofar Governorate, Sultanate of Oman','f_desc':'A website about the school, the English department and school news.','f_explore':'Explore','f_more':'More','f_follow':'Follow us'}
en_new.update(EN)
# facts titles en
for a,b,e,x,y,k in facts: en_new[k+'t']=e; en_new[k+'d']=y
ex_ar_missing=[]
js=json.dumps(en_new,ensure_ascii=False)
out=out.replace('      en: {\n','      en: {\n        ...'+js+',\n',1)
# arabic dict needs keys too so toggling back works: add ar defaults captured from html
ar_new={}
import html as _h
for k in en_new:
    m=re.search(r'data-key="%s"[^>]*>(.*?)</'%re.escape(k),out,re.S)
    if m: ar_new[k]=re.sub('<[^>]+>','',m.group(1)).strip()
ar_new['top_country']='سلطنة عُمان'
out=re.sub(r'(      ar: \{\n)',lambda m:m.group(1)+'        ...'+json.dumps(ar_new,ensure_ascii=False)+',\n',out,1)
# preview build
if preview:
    out=out.replace('<head>','<head>\n  <base href="../">\n  <meta name="robots" content="noindex">',1)
    out=out.replace('</body>','<script>document.querySelectorAll(\'a[href^="#"]\').forEach(a=>{a.href=location.pathname+a.getAttribute("href")});</script>\n</body>')
    out=out.replace('<title>','<title>[معاينة] ',1)
os.makedirs('out',exist_ok=True)

# ---- pin the self-evaluation meeting card first + bigger photo (page JS, survives weekly news.json updates)
_a='}).then(function(list){\n box.innerHTML=list.map(function(p,k){'
_b='}).then(function(list){\n var rk=function(p){var t=(p.title||"")+" "+(p.text||"").slice(0,220);if(/المشيخي/.test(t)||(/مدير المدرسة/.test(t)&&!/بحضور\\s+(الفاضل\\s+)?(الأستاذ\\s+)?مدير المدرسة/.test(t)))return 0;if(/الوزيرة|الوزير|معالي/.test(t))return 1;if(/المديرة العامة|المدير العام|مدير عام|مديرة عامة/.test(t))return 2;return 3;};\n list.forEach(function(p,i){p._r=rk(p);p._i=i;});\n list.sort(function(a,b){if(a._r!==b._r)return a._r-b._r;if(a._r<3){return a.id<b.id?1:(a.id>b.id?-1:a._i-b._i);}return a._i-b._i;});\n if(list.length&&list[0]._r===0)list[0]._pin=true;\n box.innerHTML=list.map(function(p,k){'
assert out.count(_a)==1
out=out.replace(_a,_b)
_c='class="news-th w-full h-56 object-cover cursor-pointer">\''
assert out.count(_c)==1
out=out.replace(_c,'class="news-th w-full \'+(p._pin?"h-80 md:h-[26rem]":"h-56")+\' object-cover cursor-pointer">\'')
# ---- faces: top-weighted crop for photos of people (works for any new news photo)
_css='<style id="face-crop">img.object-cover:not([src^="dhofar/"]){object-position:50% 12%}.news-th{object-position:50% 12%}img.news-th.w-full{height:auto!important;max-height:30rem;object-fit:contain!important;background:#071426}</style>'
assert out.count('</head>')==1
out=out.replace('</head>',_css+'</head>')
open('out/index.html','w',encoding='utf-8').write(out)
print(len(out))
