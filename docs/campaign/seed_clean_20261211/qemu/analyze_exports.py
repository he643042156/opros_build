#!/usr/bin/env python3
"""Normalized /export diffs for seed_clean_20261211.
old seed  = identity_opros_20261211/transcripts/identity_boot2.json (/export;
            seed pair sha 8672787e... = the exact input pair of this wave)
design    = seed_clean_20261211/transcripts/bootA.json (/export, post-CLI)
final     = seed_clean_20261211/transcripts/bootB.json (/export, fresh boot)"""
import hashlib, json, re, difflib
D="/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign"
W=D+"/seed_clean_20261211"
old=json.load(open(D+"/identity_opros_20261211/transcripts/identity_boot2.json"))["/export"]
design=json.load(open(W+"/transcripts/bootA.json"))["/export"]
final=json.load(open(W+"/transcripts/bootB.json"))["/export"]

TS=re.compile(r"^# \d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} by RouterOS")
def norm(s):
    out=[]
    for ln in s.splitlines():
        if TS.match(ln): ln="# <TIMESTAMP> by RouterOS 7.26beta7"
        out.append(ln)
    while out and out[-1]=="": out.pop()
    return "\n".join(out)+"\n"
def save(name,text):
    open(W+"/evidence/"+name,"w").write(text)
    return hashlib.sha256(text.encode()).hexdigest()
for name,text in [("export_oldseed_ref.rsc",old),("export_design_bootA.rsc",design),("export_newseed_final.rsc",final)]:
    print("saved",name,len(text),"B sha256",save(name,text))
for name,text in [("export_oldseed_ref.norm.rsc",norm(old)),("export_design_bootA.norm.rsc",norm(design)),("export_newseed_final.norm.rsc",norm(final))]:
    print("saved",name,len(text),"B sha256",save(name,text))
def ud(a,b,fa,fb):
    d=list(difflib.unified_diff(a.splitlines(), b.splitlines(), fromfile=fa, tofile=fb, lineterm=""))
    return "\n".join(d)+("\n" if d else "")
d1=ud(norm(design), norm(final), "design_bootA", "final_bootB")
d2=ud(norm(old), norm(final), "oldseed", "newseed")
save("diff_design_vs_final.norm.diff",d1)
save("diff_oldseed_vs_newseed.norm.diff",d2)
print("=== design vs final ===")
print(d1 if d1 else "(0-diff)")
print("=== old seed vs new seed ===")
print(d2)
