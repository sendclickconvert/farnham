import glob,re,json,os,sys,collections
base='https://jimfarnhaminsurance.com'
probs=[];types_by_page={}
for f in sorted(glob.glob('dist/**/index.html',recursive=True)):
    p='/'+os.path.relpath(os.path.dirname(f),'dist').replace('\\','/'); p='/' if p=='/.' else p
    h=open(f,encoding='utf-8').read()
    blocks=re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>',h,re.S)
    if not blocks: probs.append((p,'no JSON-LD')); continue
    nodes=[]
    for b in blocks:
        try: j=json.loads(b)
        except Exception as e: probs.append((p,'invalid JSON '+str(e)[:60])); continue
        items=j['@graph'] if isinstance(j,dict) and '@graph' in j else (j if isinstance(j,list) else [j])
        def flat(x):
            for y in x:
                if isinstance(y,list): yield from flat(y)
                elif isinstance(y,dict) and '@graph' in y: yield from flat(y['@graph'])
                else: yield y
        nodes+=list(flat(items))
    ids=collections.Counter(n.get('@id') for n in nodes if n.get('@id'))
    for i,c in ids.items():
        if c>1: probs.append((p,'duplicate @id '+i))
    tp=collections.Counter()
    for n in nodes:
        t=n.get('@type'); t=t if isinstance(t,list) else [t]
        for x in t: tp[x]+=1
        s=json.dumps(n)
        if 'AggregateRating' in s or 'aggregateRating' in s or '"Review"' in s: probs.append((p,'rating/review markup'))
        if 'streetAddress' in s or 'postalCode' in s or 'PostalAddress' in s and p!='/': probs.append((p,'address markup'))
        if 'farnhamseniorhealth.com' in s: probs.append((p,'old placeholder domain'))
        if any(x in ('LocalBusiness','InsuranceAgency','FinancialService') for x in t) and p!='/': probs.append((p,'LocalBusiness-type outside home: '+str(t)))
        if 'WebPage' in t:
            for k in ('url','author','dateModified'):
                if k not in n: probs.append((p,'WebPage missing '+k))
            u=n.get('url','')
            if u and not u.startswith(base): probs.append((p,'WebPage url off-domain '+u))
        if 'FAQPage' in t:
            for q in n.get('mainEntity',[]):
                if not q.get('name') or not q.get('acceptedAnswer',{}).get('text'): probs.append((p,'FAQ item empty'))
    can=re.search(r'<link rel="canonical" href="([^"]+)"',h)
    if not can: probs.append((p,'no canonical'))
    elif not can.group(1).startswith(base): probs.append((p,'canonical off-domain '+can.group(1)))
    elif p!='/' and can.group(1).rstrip('/')!=base+p.rstrip('/'): probs.append((p,'canonical mismatch '+can.group(1)))
    # visible FAQ vs schema FAQ count
    types_by_page[p]=dict(tp)
    if 'FAQPage' in tp:
        n=[x for x in nodes if x.get('@type')=='FAQPage'][0]
        qs=len(n.get('mainEntity',[]))
        if qs<2: probs.append((p,'FAQPage with <2 questions'))
print('pages',len(types_by_page))
c=collections.Counter(tuple(sorted(map(str,v))) for v in types_by_page.values())
for k,v in c.most_common(): print(v,k)
print('PROBLEMS',len(probs))
for x in probs[:60]: print(x)
