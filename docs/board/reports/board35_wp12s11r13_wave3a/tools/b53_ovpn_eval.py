#!/usr/bin/env python3
"""Re-evaluate the completed ovpn matrix with the correct RouterOS output
formats (ping sent=/received=; interface print stats columns)."""
import json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b53_common as K
E = K.E; OUT = E + "/40_ovpn"
res = json.load(open(OUT + "/ovpn_result.json"))
def parse_stats(text, tag):
    for ln in (text or "").split("\n"):
        if re.match(r"^\s*0\s+R\s+%s\b" % re.escape(tag), ln):
            parts = re.split(r"\s{2,}", ln.strip())
            # first part: "0 R tag"; then RX-BYTE TX-BYTE RX-PACKET TX-PACKET
            nums = []
            for p in parts[1:]:
                try:
                    nums.append(int(p.replace(" ", "")))
                except ValueError:
                    break
            if len(nums) >= 4:
                return {"rx_byte": nums[0], "tx_byte": nums[1],
                        "rx_packet": nums[2], "tx_packet": nums[3]}
    return None
allok = True
for tag, r in res.get("rows", {}).items():
    ch = r["checks"]
    ping = r.get("ping_board_to_peer", "")
    m = re.search(r"sent=(\d+)\s+received=(\d+)", ping or "")
    ok_ping = bool(m and m.group(1) == "5" and m.group(2) == "5")
    ch["ping_board_to_peer_5_5"] = {
        "ok": ok_ping, "detail": m.groups() if m else ping[-200:]}
    st = parse_stats(r.get("stats"), tag)
    ok_st = bool(st and st["rx_packet"] > 0 and st["tx_packet"] > 0)
    ch["stats_rx_tx_growth"] = {"ok": ok_st, "detail": st}
    r["stats_parsed"] = st
    r["verdict"] = "PASS" if all(v["ok"] for v in ch.values()) else "FAIL"
    allok = allok and r["verdict"] == "PASS"
res["checks"]["OVPN_V1TCP_VERDICT"] = {
    "ok": allok, "detail": {k: v["verdict"] for k, v in res["rows"].items()}}
res["evaluation_note"] = (
    "Board ping uses 'sent=N received=N'; /interface print stats columns "
    "RX-PACKET/TX-PACKET parsed from the 0 R <tag> row.")
json.dump(res, open(OUT + "/ovpn_result_final.json", "w"), indent=2,
          ensure_ascii=False)
print("OVPN_FINAL", "PASS" if allok else "FAIL")
for tag, r in res["rows"].items():
    print(tag, r["verdict"], "stats", r.get("stats_parsed"),
          "opcodes", r["pcap"]["sniff"]["opcodes"],
          "fetch", "code: 200" in (r.get("fetch") or ""),
          "peer_errors", (r.get("peer_log_counts") or "").replace("\n", " "))
    for k, v in r["checks"].items():
        if not v["ok"]:
            print("   FAIL", k, str(v.get("detail"))[:300])
