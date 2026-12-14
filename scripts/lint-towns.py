import glob,re,html,sys,os
bad_phr=['home base','agent who works here','most clients','many clients','clients prefer','treats them the same','most people ask about','\u2014','!']
tot=0
for f in sorted(glob.glob('dist/service-areas/*/index.html')):
    slug=os.path.basename(os.path.dirname(f))
    h=open(f,encoding='utf-8').read()
    m=re.search(r'<main[^>]*>(.*?)</main>',h,re.S)
    body=m.group(1) if m else h
    body=re.sub(r'<(script|style|iframe)[^>]*>.*?</\1>','',body,flags=re.S)
    body=re.sub(r'<h[1-6][^>]*>.*?</h[1-6]>','. ',body,flags=re.S)
    body=re.sub(r'<(li|p|td|th|div|br)[^>]*>','. ',body)
    t=html.unescape(re.sub(r'<[^>]+>',' ',body)); t=re.sub(r'\s+',' ',t)
    sents=[x.strip() for x in re.split(r'(?<=[.?])\s+(?=[A-Z0-9“"])',t) if x.strip()]
    longs=[x for x in sents if len(x.split())>20]
    words=len(t.split())
    flags=[p for p in bad_phr if p in t]
    print(f"{slug:24} words={words:5} long={len(longs):2} {flags}")
    if len(sys.argv)>1 and sys.argv[1]==slug:
        for x in longs: print('   -',len(x.split()),x[:200])
    tot+=len(longs)
print('total long',tot)
