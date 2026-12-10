#!/usr/bin/env python3
import re, sys, collections
BS=chr(92); Q=chr(34)+chr(39)
def skip_string(t,i):
    q=t[i]; i+=1
    while i<len(t):
        if t[i]==BS: i+=2; continue
        if t[i]==q: return i+1
        i+=1
    raise ValueError
def match(t,i,op,cl):
    d=0
    while i<len(t):
        c=t[i]
        if c in Q: i=skip_string(t,i); continue
        if c==op: d+=1
        elif c==cl:
            d-=1
            if d==0: return i+1
        i+=1
    raise ValueError
def array_elements(t,a):
    b=match(t,a,chr(91),chr(93)); j=a+1
    while j<b-1:
        while j<b-1 and t[j] in ' '+chr(9)+chr(13)+chr(10)+',': j+=1
        if j>=b-1: break
        if t[j]==chr(123):
            e=match(t,j,chr(123),chr(125)); yield (j,e); j=e
        elif t[j]==chr(91):
            e=match(t,j,chr(91),chr(93)); yield (j,e); j=e
        else: j+=1
def own_children(t,a,b):
    i=a+1; d=0
    while i<b:
        c=t[i]
        if c in Q: i=skip_string(t,i); continue
        if c==chr(123): d+=1
        elif c==chr(125): d-=1
        elif c=='c' and d==0 and t.startswith('c:[',i):
            for (j,e) in array_elements(t,i+2): yield (j,e)
            return
        i+=1
def field(seg,key):
    m=re.search(r'(?:^|[{,])'+key+r':(?:'+chr(39)+'([^'+chr(39)+']*)'+chr(39)+r'|(-?[0-9]+))',seg)
    if not m: return None
    return m.group(1) if m.group(1) is not None else int(m.group(2))
def name_of(seg):
    m=re.search(r'(?:name|title):\s*'+chr(39)+'([^'+chr(39)+']*)'+chr(39),seg[:300])
    return m.group(1) if m else '?'
def kind_of(seg):
    m=re.search(r'(?:^|[{,])type:\s*'+chr(39)+'([^'+chr(39)+']*)'+chr(39),seg[:500])
    return m.group(1) if m else None
s=open(sys.argv[1],'rb').read().decode('utf-8')
top=[]; children=collections.defaultdict(list); cm=[]
def rec(a,b,node):
    for (j,e) in own_children(s,a,b):
        seg=s[j:e]; ty=kind_of(seg); nm=name_of(seg)
        children[node].append((nm,ty,j))
        if ty=='contextmenu': cm.append((j,nm,seg,node))
        rec(j,e,nm)
ra=s.find('[')
for (j,e) in array_elements(s,ra):
    seg=s[j:e]; ty=kind_of(seg); nm=name_of(seg)
    top.append((nm,ty,j)); rec(j,e,nm)
print('top-level nodes:', [t[0] for t in top])
print('--- contextmenu targets: open/tab resolved among children of open node ---')
unres=collections.Counter()
for j,nm,seg,node in cm:
    op=field(seg,'open'); tb=field(seg,'tab')
    if op is None and tb is None: continue
    cands=children.get(op,[])
    hit=[c for c in cands if c[0]==tb]
    if hit:
        print('OK  ',repr(nm),'open=',repr(op),'tab=',repr(tb),'-> type',hit[0][1],'off',hit[0][2],' (in node',repr(node)+')')
    else:
        unres[(op,tb)]+=1
print('--- unresolved (open,tab) pairs ---')
for k,v in sorted(unres.items(), key=lambda x:str(x[0])): print(v,k)
