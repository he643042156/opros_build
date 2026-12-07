# S-11r3 punt harness summary

- backend: `board`
- bridge MAC: `02:11:22:33:44:55`
- port: `lan2`/`eth2`, inject: `lan3`/`eth3`
- MIB supported: `True`; GSW debugfs: `False`

## arm `steady`
| metric | value |
|---|---:|
| iterations | 3 |
| frames | 12 |
| punt ok | 0 (0.00%) |
| Wilson 95% CI | [0.0, 0.2425] |
| iterations all-ok | 0 |
| first failure iteration | 1 |
| hop counts | `{"inject_tx": 12}` |
| by frame idx (ok/total) | `{"0": [0, 3], "1": [0, 3], "2": [0, 3], "3": [0, 3]}` |
| MIB drop deltas | `{"policy drop packet": 0, "custom drop packet": 0, "rx drop": 0, "rx filtering": 0}` |
| FDB source present frames | 0 |
| ATU snapshots | {"snapshots": 0, "br_absent": 0, "br_entries": 0, "br_on_gsw_port": 0, "br_on_cpu": 0, "src_on_gsw_port": 0, "mfc": {}, "unu_ffp": {}, "regs": {}} |
| elapsed sum (s) | 18.6 |

