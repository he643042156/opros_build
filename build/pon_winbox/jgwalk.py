#!/usr/bin/env python3
import re, sys
BS = chr(92)
Q = chr(34) + chr(39)
def skip_string(t,i):
    q=t[i]; i+=1
    while i<len(t):
        if t[i]==BS: i+=2; continue
        if t[i]==q: return i+1
        i+=1
    raise ValueError('unterminated string')
def match(t,i,op,cl):
    d=0
    while i<len(t):
        c=t[i]
        if c in Q:
            i=skip_string(t,i); continue
        if c==op: d+=1
        elif c==cl:
            d-=1
            if d==0: return i+1
        i+=1
    raise ValueError('unterminated '+op)
def array_elements(t,a):
    '''a = index of [ ; yield (start,end) of depth-0 objects'''
    b=match(t,a,chr(91),chr(93))
    j=a+1
    while j<b-1:
        while j<b-1 and t[j] in ' '+chr(9)+chr(13)+chr(10)+',': j+=1
        if j>=b-1: break
        if t[j]==chr(123):
            e=match(t,j,chr(123),chr(125)); yield (j,e); j=e
        elif t[j]==chr(91):
            e=match(t,j,chr(91),chr(93)); yield (j,e); j=e
        else: j+=1
def own_children(t,a,b):
    '''inside object [a,b): yield depth-0 c:[ elements'''
    i=a+1; d=0
    while i<b:
        c=t[i]
        if c in Q:
            i=skip_string(t,i); continue
        if c==chr(123): d+=1
        elif c==chr(125): d-=1
        elif c=='c' and d==0 and t.startswith('c:[',i):
            for (j,e) in array_elements(t,i+2): yield (j,e)
            return
        i+=1
def name_of(seg):
    m=re.search(r'(?:name|title):\s*' + chr(39) + '([^' + chr(39) + ']*)' + chr(39),seg[:300])
    return m.group(1) if m else '?'
def walk(t,span,target,chain):
    a,b=span
    for (j,e) in own_children(t,a,b):
        if j<=target<e:
            seg=t[j:e]; nm=name_of(seg); chain.append((nm,j))
            walk(t,(j,e),target,chain); return
        if j>target: return
def main():
    p=sys.argv[1]; target=int(sys.argv[2],0)
    s=open(p,'rb').read().decode('utf-8')
    ra=s.find('[')
    chain=[]
    for (j,e) in array_elements(s,ra):
        if j<=target<e:
            chain.append((name_of(s[j:e]),j)); walk(s,(j,e),target,chain); break
    print('target',target)
    for nm,j in chain: print('  ',j,repr(nm))
    # children of deepest parent
    if chain:
        a,b=chain[-1][1],None
        # recompute end
        b=match(s,a,chr(123),chr(125)) if s[a]==chr(123) else match(s,a,chr(91),chr(93))
        print('--- children of deepest parent ---')
        for (j,e) in own_children(s,a,b):
            print(j, repr(name_of(s[j:e])), s[j:j+90].replace(chr(10),' '))
if __name__=='__main__': main()
