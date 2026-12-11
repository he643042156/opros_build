#!/usr/bin/env python3
"""Extract ether3 attributes from the RouterOS API getall capture."""
import json
import sys

cap = json.load(open(sys.argv[1]))
out = open(sys.argv[2], "w")
for ex in cap.get("exchanges", []):
    req = ex.get("request")
    if req and any("getall" in str(x) for x in req):
        out.write("REQUEST %r\n" % (req,))
        for sent in ex.get("reply", []):
            if sent and sent[0] == "!re":
                attrs = {}
                for w in sent[1:]:
                    if "=" in w:
                        k, v = w.lstrip("=").split("=", 1)
                        attrs[k] = v
                if attrs.get("name") == "ether3":
                    for k in sorted(attrs):
                        out.write("%s=%s\n" % (k, attrs[k]))
        out.write("---\n")
out.close()
print("wrote", sys.argv[2])
