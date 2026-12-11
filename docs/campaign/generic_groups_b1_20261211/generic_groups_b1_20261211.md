# XG-040G-MD 通用功能组 batch-1 业务闭环（QEMU 先行）

- 文档 ID：`XG040G-GENERIC-GROUPS-B1`
- 日期：2026-12-11（CST）
- 角色：batch-1 业务闭环子代理（QEMU-only；**未上板、未改代码仓、未 commit**）
- 上游：`generic_completeness_20261211.md`（sha256 `665d7e711f56ce6eea9b6544dc5706fb6dce7bc51219e0d2fe802c157f7e330a`）§5.2/§5.3 的 13 个通用桶（IPsec、Hotspot、Proxy/SOCKS/UPnP、Cloud/back-to-home、Backup-cloud、RADIUS、Keymat、ACME/SCEP、RPKI、BGP-session-dump、NTP-peers、Internet-tools、CALEA）
- 规则：R-01（官方二进制/官方 CLI 为准）、R-10（诚实负结果）、S-10（未知先 REA）、S-13、S-2（中文）
- 判定口径：**官方 RouterOS CLI 在 QEMU 实例内驱动 + 业务级可观察结果**；外部服务不可达时以“本地侧 PASS + 外部 ENV-BLOCKED”记录，不伪造外部服务。

---

## 0. 结论（先给判定）

**批次判定：PARTIAL**。13 个审计桶中，5 桶到 PASS，4 桶 PARTIAL（其中 3 桶受外部/客户端条件限制），6 桶 ENV-BLOCKED（本地侧已验、外部服务缺失），1 桶为官方 parity 负结果（CALEA）。

| # | 组（审计桶） | 官方 CLI 驱动操作（摘） | 判定 | 一句话证据 |
|---:|---|---|---|---|
| 1 | Internet-tools | `/ping`、`/tool traceroute`、`:resolve`、`/tool fetch`、`/tool e-mail send`、`/tool speed-test` | **PASS** | ping 3/3、traceroute 1 跳、DNS 解析外网 A 记录、HTTP fetch 200+内容 `GG_B1_HTTP_OK`、本地 SMTP 收到完整报文；speed-test 需外部服务（ENV 子项） |
| 2 | NTP-peers | 单实例 server(use-local-clock)+client 回环；双实例 A→B 服务器 | **PASS** | 双实例 `monitor-peers`：peer `192.168.99.2` refid=LOCL stratum=6 offset=13.512ms delay=3.11ms；主机侧 NTP 查询得 mode=4 stratum=6 |
| 3 | Proxy | `/ip proxy set enabled=yes port=8080`；主机 curl 经 guest 代理取 `10.0.2.2:39180/gg.txt` | **PASS** | HTTP 200 + 内容；`/ip proxy monitor` requests=1、status=running |
| 4 | SOCKS | `/ip socks set enabled=yes port=1080 version=5`；主机 curl `--socks5` | **PASS** | `SOCKS5 request granted` + HTTP/1.0 200 + 内容 |
| 5 | UPnP | `/ip upnp set enabled=yes`；`/ip upnp interfaces add interface=ether1 type=internal` | **PASS** | CLI 全接受并打印；`/nova/bin/upnp` 进程在跑（无外部 IGD 客户端，配置级闭环） |
| 6 | Hotspot | ether1/ether2/br-hot/vlan10 四种接口 + pool/profile/DHCP 全套配置；enable；主机 curl 到 `10.0.3.15:80` | **PARTIAL** | 配置全部 rc=0、hotspot 进程（pid 1149）运行、`hotspot/iface` 配置已写入；但 server 标志 **INVALID**，返回 WebFig 登录页而非 captive portal；`reset-html` copy failed；需真机客户端复核 |
| 7 | IPsec | 单实例 peer/identity/policy 配置；双实例 IKE2 PSK + ICMP 策略 | **PARTIAL** | IKE `state=established`（responder/NAT-T 4500）、双方各 2 条 ESP SA mature（AES-CBC-256/SHA1）；A→B 方向 SA 168B/3 包在两端计数；反向 SA 未使用；双向 ping 100% loss；内核 `netlink: 104 bytes leftover ... process 'ipsec'` |
| 8 | BGP-session-dump | 双实例 eBGP 会话（`local.role=ebgp`）；`output.keep-sent-attributes=yes`；`dump-saved-advertisements` | **PARTIAL** | 双方 session **ESTABLISHED**（flags E，capabilities mp,rr,enhe,gr,as4）；dump 先因缺 keep-sent 失败（真实前置条件），置 yes 后 rc=0；但实验未产生已发送前缀（prefix-count=0，lo 网络未广告），`/file` 未见 dump 文件 → 文件产物未证实 |
| 9 | Cloud/back-to-home | `/ip cloud set ddns-enabled=yes`、`force-update`、`advanced print` | **PARTIAL（ENV）** | CLI 接受；status `updating...` → 恢复 auto 后 `failed to connect`；back-to-home-vpn=revoked-and-disabled；外部 RouterOS cloud 端点不可达 |
| 10 | Backup-cloud | `/system backup save password=...`；`cloud upload-file action=upload`；`download-file action=download` | **ENV-BLOCKED** | 未加密 src 被本地拒绝（`src file must be AES encrypted`）；加密后 `working...` → `Connection error`；download 同样 `Connection error`；菜单/参数/本地校验 PASS，外部账号/云缺失 |
| 11 | RADIUS | `/radius add`；`/radius monitor 0`；`/radius incoming set accept=yes` | **ENV-BLOCKED** | 配置接受；monitor `accepts:0`；无 RADIUS server |
| 12 | Keymat | `keymat-provider print`；add qkd（`No certificate provided`）；add hkdf 64-hex secret；`qkd-get-key numbers=0` | **ENV-BLOCKED** | hkdf provider 本地创建成功（type=hkdf key-size=128 hkdf-hash=sha256）；qkd-get-key → `not enough permissions (9)`；QKD/KME 服务与证书缺失 |
| 13 | ACME/SCEP | ACME：`/certificate add-acme` 指向本地假 directory；SCEP：本地 CA 生成/自签 + `scep-server`/`add-scep` | **ENV-BLOCKED（本地侧 PASS/部分）** | ACME：ACME-managed 证书创建（`acme-status=generating private key`），假服务器收到 `GET /directory`、`GET /new-nonce`、`POST /new-account`（JWS/JWK）；SCEP：本地 CA `ggca` KLAT trusted=yes，但 `scep-server` ca-cert 值域与 `add-scep` template 值域被本地拒绝；真实 CA 缺失 |
| 14 | RPKI | `/routing rpki add group=ggrp address=10.0.2.2 port=3323`；`session print`；`rpki-check` | **ENV-BLOCKED** | 配置接受；`rpki-check` → `rpki group not ready`；无 RTR validator |
| 15 | CALEA | `/tool calea print/add` | **N（官方 parity）** | 官方 7.26beta7 Features 含 `!calea`；CLI `bad command name calea` → 官方二进制本无该命令，非我方缺口 |
| 16 | CALEA 之外的带宽测试子项 | `/tool bandwidth-test`（回环与 A→B） | PARTIAL 子项（并入 #1/#2 记录） | 认证/会话生命周期 PASS，rx 0bps；QEMU 内未产生数据吞吐，留板级复测 |

**计数：PASS 5；PARTIAL 4（hotspot、IPsec、BGP-dump、cloud）；ENV-BLOCKED 6（backup-cloud、RADIUS、keymat、ACME、SCEP、RPKI）；N 1（CALEA）。**
另有 Internet-tools 的 bandwidth-test 子项为 PARTIAL、speed-test/dns-update 子项为 ENV（不改变组判定，见 §2.1）。

**与审计的差异（本轮新增证据）**：
1. **CALEA 被证实为官方二进制缺失（`!calea` + `bad command name calea`）**，与审计“大概率官方 parity”一致，可从“未执行”升级为“parity 负结果已证”。
2. **IPsec 从未执行升级为“IKE/ESP 控制面 PASS、数据面单向”**：IKE2 建立、ESP SA 安装、出方向计数；但回方向 SA 未使用、ping 全丢，并捕获内核 XFRM netlink 属性残余告警。新候选 `XG040G-IPSEC-XFRM-ATTR`（见 §6）。
3. **NTP peers、BGP 会话、ACME 客户端、e-mail、UPnP、proxy、SOCKS 均为首次真实驱动**；其中 NTP/Proxy/SOCKS/UPnP/Internet-tools 到 PASS。
4. **Hotspot 在 QEMU 内 server 恒 INVALID**（四种接口），captive portal 不可达；属 QEMU 环境/实例差异，需真机客户端复测（配方见 §4）。
5. **BGP-session-dump 的真实前置条件被 REA 之外的运行时证据发现**：必须 `output.keep-sent-attributes=yes`，否则命令报 `output.keep-sent-attributes not enabled`。

---

## 1. 环境与方法（诚实标注）

### 1.1 内核与 userspace
- 内核：`work/kernel149/build151/arch/arm64/boot/Image.gz`，sha256 `c6f9ccf71ade765cbedec982f59c21faec9722d2916fa8cbf63bcf3d0e970f1f`；guest `uname` = `Linux 6.18.60 #152 SMP Fri Dec 11 13:23:41 CST 2026`。
  - 任务书允许 #151/#152；原 #151 构建目录在 2026-12-11 13:23 被 mfc-compat 波重建为 #152（`mfc_scrate_20261211/kernel/Image.gz.152-mfccompat` 同 sha），故实际使用 #152。
- initrd：`initrd-boot74-gapfix.cpio`，sha256 `3f422bfbf375d037281ca29f2ae1e51d47b133ec7296f1a6c7cf7b7ee0ae30d4`（官方 7.26beta7 全量 userspace + 我方 64 模块；模块按 #150 构建，vermagic `6.18.60 SMP mod_unload aarch64` 相同，在 #152 上全部加载，guest `/proc/modules`=**64**）。
- DTB：`/home/free/xg-ros/qemu-xg/virt-qemu-2g2c.dtb`，sha256 `7c1859f68ea7ea73b70d207f0d8b630ec03554ceec5218d3190d0fdc2e049d14`。
- QEMU：`qemu-system-aarch64 8.2.2`，`-M virt -cpu cortex-a53`，A 实例 2048MB/2cpu、B 实例 1536MB/2cpu。

### 1.2 实例与通道
- **A**：mgmt slirp `10.0.2.0/24`；SSH `127.0.0.1:37284`、dbgsh `37292`、telnet `37283`、http `37280`、winbox `37281`；hot 网卡 slirp `10.0.3.0/24`（hostfwd 37286→10.0.3.15:80）；peer 网卡 MAC `…:58`；console socket `/tmp/gb1a/gb1a-console.sock`。
- **B**：独立 mgmt slirp `10.0.2.0/24`（与 A 隔离）；SSH `37384`、dbgsh `37392`；peer 网卡 MAC `…:68`；console `/tmp/gb1b/gb1b-console.sock`。
- **A↔B 二层互连**：`-netdev socket,udp=127.0.0.1:47402,localaddr=127.0.0.1:47401`（A）↔ `udp=127.0.0.1:47401,localaddr=127.0.0.1:47402`（B）。A `ether3` ↔ B `ether2`；`192.168.99.1/24 ↔ .2/24` ping 3/3 通。
- **CLI 通道**：官方 RouterOS SSH（`sshpass -p 1 ssh -p 37284/37384 admin@127.0.0.1`）+ SSH ControlMaster 复用（RouterOS 对短时间大量新登录会临时限流，单连接多路复用后稳定）；串口 console 亦验证可用（`admin/1`，vt102 CPR 应答后进入 CLI）。QEMU 专域凭据 `admin/1`，**未落盘**。

### 1.3 驱动与清理纪律
- 每组：`/export terse` 快照 → 配置/执行 → 业务观察 → 清理 → `/export terse` 复核；快照 diff=0 判定（忽略首两行时间戳与已知 `/tool traffic-generator` export 超时行）。
- 组内临时对象全部 remove；final A/B export 与基线逐行一致（见 §5 证据）。
- 主机侧辅助服务（仅用于本 QEMU 实验，事后清理）：HTTP `127.0.0.1:39180`（guest 经 10.0.2.2 访问）、SMTP `127.0.0.1:39225`、NTP UDP hostfwd `37293→guest:123`、ACME 假 directory `127.0.0.1:39181`。
- 两实例均在实验结束后自行完成 loader 关停（QEMU 进程退出、pidfile 被清理）；确认无本波残留进程/端口，`/tmp` 辅助物已清理；未触碰实验室其它在跑 QEMU 实例。

### 1.4 方法边界（诚实的 S-13 声明）
- 本波是**业务级驱动**，不是全量契约审计；REA 仅在需要解释“为何 INVALID/为何 dump 不出文件”时作为既有语料参考，未新做二进制修改。
- QEMU 内无真实 WAN、无第二独立 IPsec 实现、无 RADIUS/CA/RPKI/QKD 服务；这些组只到“官方 CLI 本地侧接受 + 服务启动/等待”的证据级别，外部行为明确记为 ENV-BLOCKED，不冒充 PASS。
- `admin/1` 为 QEMU 专域测试口令；所有 transcript 已脱敏/不包含口令。

---

## 2. 单实例组详情

### 2.1 Internet-tools（PASS）
主机侧目标：`10.0.2.2`（QEMU slirp 网关=宿主机回环）、`10.0.2.3`（slirp DNS 代理）。命令与结果：
- `/ping 10.0.2.2 count=3`：sent=3 received=3，loss 0%。
- `/tool traceroute 10.0.2.2 count=1`：1 跳，4.5ms。
- `:put [:resolve "example.com"]`：`172.66.147.243`（真实 DNS 解析）。
- `/tool fetch url="http://10.0.2.2:39180/gg.txt" dst-path=gg_http_test.txt`：`status: finished / code: 200 / downloaded: 1KiB`；`/file print detail` contents=`GG_B1_HTTP_OK`（内容回读一致）。
- `/tool e-mail send server=10.0.2.2 port=39225 tls=no from=router@example.com to=ops@example.com user=gg password=gg subject=GG_B1 body=hello`：本地 SMTP sink 捕获完整报文（`Date/From/Subject/To/Message-id` + body `hello`）；SSH 会话因 sink 未回 QUIT 而超时（harness 侧），不影响“报文已投递”的事实。
- 子项 PARTIAL：`/tool bandwidth-test` 回环与 A→B 均完成认证/会话（status connecting→running→disconnected），rx **0bps**；吞吐未产生。
- 子项 ENV：`/tool speed-test` 需要 `address`（外部 speed-test 服务）→ `missing value(s) of argument(s) address`；`/tool dns-update` 无 RFC2136 server。
- 证据：`evidence/internet-tools.txt`。

### 2.2 NTP-peers（PASS）
- 单实例：`/system ntp server set enabled=yes use-local-clock=yes local-clock-stratum=5`；主机 NTP 查询经 hostfwd 37293 得 **48B mode=4 stratum=6**（服务器真实应答）。
- 单实例回环：client `servers=127.0.0.1` 时 `monitor-peers` 显示 peer 127.0.0.1 但 stratum=16；client 状态 `using-local-clock / synced-server=127.127.1.0`（RouterOS 本地时钟优先行为，不是失败）。
- 双实例：B `ntp server enabled use-local-clock=yes`；A `ntp client enabled servers=192.168.99.2`；`/system ntp monitor-peers` 得 `address=192.168.99.2 refid="LOCL" stratum=6 offset=13.512ms delay=3.11ms disp=62.696ms` → **远程 peer 同步**。
- 证据：`evidence/ntp.txt`、`evidence/phase2_two_instance.txt`。

### 2.3 Proxy（PASS）
- `/ip proxy set enabled=yes port=8080`；`/ip proxy print` enabled=yes。
- 主机 `curl -x http://127.0.0.1:37285 http://10.0.2.2:39180/gg.txt`（hostfwd 37285→guest:8080）：HTTP/1.1 200，`GG_B1_HTTP_OK`。
- `/ip proxy monitor`：status running、requests=1；`/ip proxy connections print` 为空（连接瞬时）。
- 清理：enabled=no + clear-cache；export diff 0。

### 2.4 SOCKS（PASS）
- `/ip socks set enabled=yes port=1080 version=5`。
- 主机 `curl --socks5 127.0.0.1:37288 http://10.0.2.2:39180/gg.txt`：`SOCKS5 request granted`，HTTP/1.0 200 + 内容。
- 清理：enabled=no，version 恢复 4；export diff 0。

### 2.5 UPnP（PASS，配置级）
- `/ip upnp set enabled=yes`；`/ip upnp interfaces add interface=ether1 type=internal`；print 显示 enabled=yes、interface=ether1 type=internal。
- guest `ps`：`/nova/bin/upnp` 进程在跑（pid 1136）。
- 无外部 IGD 控制点（SSDP 客户端）参与，按“配置+服务运行”闭环；板级可用真实 IGD 客户端复测（§4）。

### 2.6 Hotspot（PARTIAL）
- 配置链（全部官方 CLI rc=0）：`/ip address add 10.0.3.15/24`；`/ip pool add ggpool`；`/ip dhcp-server add/network add`；`/ip hotspot profile add ggprof hotspot-address=10.0.3.15 dns-name=hs.gg`；`/ip hotspot add hs1 interface=ether2 address-pool=ggpool profile=ggprof`；`/ip hotspot enable hs1`。
- 观察：hotspot server 置 `INVALID`（flags I）；热点服务进程 `/pckg/hotspot/nova/bin/hotspot` **pid 1149 在跑**，loader 日志有 `hotspot/iface:1 wr 212`、`hotspot/srvprof:1 wr 168/174`。把接口换到 ether1 / br-hot（bridge）/ vlan10 均 INVALID；`reset-html 0` → `failure: copy failed`；手动复制 html 到 flash 后仍 INVALID；关闭 www/reverse-proxy 端口冲突后仍 INVALID。
- 主机 curl 到 10.0.3.15:80（37286 hostfwd）返回 **WebFig 登录页**（HTTP 200，1325B，`<title>RouterOS</title>`），而不是 hotspot 登录页 → captive redirect 未生效。
- 判定：**官方 CLI 配置面 + 服务启动 PASS，server 激活/重定向未达成（PARTIAL）**；QEMU initrd/环境因素候选（需真机客户端复核；见 §4 配方）。

### 2.7 Cloud / back-to-home（PARTIAL / ENV）
- 基线 `/ip cloud print`：ddns-enabled=auto、back-to-home-vpn=revoked-and-disabled。
- `/ip cloud set ddns-enabled=yes` 接受；status `updating...`（>48s）；`/ip cloud force-update` 接受；advanced use-local-address=no。
- 恢复 auto 后 status = `failed to connect` → 外部 RouterOS cloud 端点在实验室网络不可达（本地侧 PASS + 外部 ENV）。
- 证据：`evidence/cloud.txt`。

### 2.8 Backup-cloud（ENV-BLOCKED）
- `/system backup save name=ggb1 password=ggpass1` 成功；未加密时 upload 被本地拒绝：`failure: src file must be AES encrypted`；加密后 `upload-file action=upload`：`status: working...` ×多 → `failure: Connection error`；`download-file action=download` 同样 `Connection error`。
- 缺 `action=` 时命令报 `missing value(s) of argument(s) action`（参数模型已确认）。
- 判定：本地侧菜单/参数/AES 前置校验 PASS；外部 MikroTik 云账号/服务 ENV-BLOCKED。

### 2.9 RADIUS（ENV-BLOCKED）
- `/radius add service=hotspot address=10.0.2.2 secret=ggsecret authentication-port=1812 accounting-port=1813` 接受并打印。
- `/radius monitor 0`：accepts:0（无 server 流量）；`/radius incoming set accept=yes` + print/monitor 接受。
- 判定：本地侧配置 PASS；无 RADIUS server，ENV-BLOCKED。

### 2.10 Keymat（ENV-BLOCKED，本地侧 PASS）
- `/system keymat-provider print` 菜单存在（空）。
- `add type=qkd qkd-address=10.0.2.2` → `failure: No certificate provided`（QKD 需证书，真实本地校验）。
- `add type=hkdf hkdf-secret=<64 hex> hkdf-hash=sha256` → 接受；print detail：`type=hkdf key-size=128 hkdf-hash=sha256`（本地 provider 可配置）。
- `qkd-get-key numbers=0` → `not enough permissions (9)`；`qkd-get-status numbers=0` → `no such item`（需 QKD 服务/provider 与相应权限组）。
- 判定：本地侧 PASS；QKD/KME 服务 ENV-BLOCKED。

### 2.11 ACME（ENV-BLOCKED，本地侧 PASS）
- 本地假 ACME directory（127.0.0.1:39181，经 slirp 10.0.2.2 访问）：
  - `/certificate add-acme name=ggacme domain-names=gg.example directory-url="http://10.0.2.2:39181/directory"` → rc=0，创建 `a`（ACME-MANAGED）证书，`acme-status="generating private key"`。
  - 假服务器收到：`GET /directory`、`GET /new-nonce`、`POST /new-account`（带 JWS protected/JWK）。
  - 假服务器返回 problem 后，证书 error 显示 `gg fake (urn:ietf:params:acme:error:serverInternal, status:-1)`；更新结束后 `remove` 成功。
- 判定：**官方 ACME 客户端目录/账号流程 PASS（本地 CA 端点）**；真实 CA/域名验证 ENV-BLOCKED。

### 2.12 SCEP（ENV-BLOCKED，本地侧部分）
- 本地 CA：`/certificate add name=ggca common-name=GG-B1-CA days=365 key-usage=key-cert-sign,crl-sign` + `/certificate sign ggca ca-crl-host=10.0.2.15 name=ggca` → 证书 flags `KLAT`、trusted=yes。
- `/certificate scep-server add ca-cert=ggca path=scep` → `failure: Path must start with /scep/`；改 `path=/scep/gg` → `input does not match any value of ca-cert`（该值域不接受自签 CA）。
- `/certificate add-scep ... template=ggtemplate` → `input does not match any value of template`（template 必须是 CA 提供的模板值）。
- 判定：本地 CA/证书链与命令值域校验 PASS（真实负结果），SCEP CA 与模板外部依赖 → ENV-BLOCKED；板级可按 §4 复测。

### 2.13 RPKI（ENV-BLOCKED）
- `/routing rpki add group=ggrp address=10.0.2.2 port=3323 preference=1` 接受并打印。
- `/routing rpki session print detail` 空；`/routing rpki rpki-check prefix=1.0.0.0/24 group=ggrp origin-as=13335` → `rpki group not ready`。
- 判定：配置接受（本地侧 PASS）；无 RPKI-RTR validator（端口 3323）→ ENV-BLOCKED。

### 2.14 CALEA（N，官方 parity）
- 官方 Features 行明确含 `!calea`；`/tool calea print` 与 `add` 均 `bad command name calea`（rc=1）。
- 判定：**官方 7.26beta7 二进制不提供该命令**；不是我们的内核/后端缺口；审计“大概率 parity”升级为已证负结果。

---

## 3. 双实例组（A↔B）

### 3.1 链路
- A `ether3`（MAC `52:54:00:12:34:58`，`192.168.99.1/24`）↔ B `ether2`（MAC `…:68`，`192.168.99.2/24`）；A→B ping 3/3（2.2–11.6ms）。QEMU socket UDP L2 段可用。

### 3.2 NTP peers → PASS（见 §2.2）

### 3.3 bandwidth-test（PARTIAL 子项）
- B `/tool bandwidth-server set enabled=yes`；A `/tool bandwidth-test address=192.168.99.2 duration=4s user=admin password=1`：connecting→running→disconnected，认证明细可见，rx-current 恒 0bps。
- 判定：控制/认证/生命周期 PASS，数据吞吐未产生（QEMU 环境）；板级用真实 btest 对端复测。

### 3.4 IPsec IKE/ESP（PARTIAL）
- 配置（双方对称）：`/ip ipsec peer add name=ggp address=<peer>/32 exchange-mode=ike2`；`identity ... auth-method=pre-shared-key secret=GGb1secret`；`policy add peer=ggp src-address=192.168.99.1/32 dst-address=192.168.99.2/32 protocol=icmp tunnel=yes action=encrypt`（B 反向）。
- 结果：
  - `/ip ipsec active-peers print detail`：`id=192.168.99.2 … state=established side=responder uptime=11s ph2-total=1`（IKE2/PSK，端口 4500 NAT-T）。
  - `/ip ipsec installed-sa print detail`：双方各 2 条 ESP SA（`state=mature auth=sha1 enc=aes-cbc key-size=256`）；`spi=0x225B7C42`（.1→.2）在**两端**均 `current-bytes=168 current-packets=3`（出方向 3 个 ICMP 请求被加密且对端收到）。
  - 反向 SA `spi=0xC79D2334`（.2→.1）无 SE 标志、无字节 → **回方向未加密**；A→B、B→A 的 `/ping` 均 100% loss。
  - 双方 `/ip ipsec statistics print` 全 0（无 in/out errors）。
  - 内核日志：`netlink: 104 bytes leftover after parsing attributes in process 'ipsec'`（XFRM 编程时出现）。
- 判定：**IKE2/ESP 控制面 PASS、出方向 ESP 数据 PASS，端到端双向数据 FAIL → PARTIAL**；候选缺口见 §6。板级/REA 配方见 §4。

### 3.5 BGP session + dump-saved-advertisements（PARTIAL）
- 配置（双方）：`/routing bgp instance add as=65001/65002 router-id=...`；`/routing bgp connection add ... remote.as=... local.role=ebgp connect=yes listen=yes [output.keep-sent-attributes=yes] [output.network=10.99.1.0/24]`。
- 会话：双方 `/routing bgp session print` flags **E - ESTABLISHED**，ebgp，capabilities `mp,rr,enhe,gr,as4`。
- dump：未开 keep-sent 时 `dump-saved-advertisements` → `failure: output.keep-sent-attributes not enabled`（真实前置条件）；开启后 `dump-saved-advertisements numbers=0 save-to=ggbgp.txt` → rc=0，但 prefix-count=0、`/routing bgp advertisements print` 空、`/file` 无 dump 文件（实验未产生已发送前缀，lo 上 10.99.1.1/24 未成为可广告网络）。
- 判定：**会话 PASS + 命令前置/执行 PASS；dump 文件产物未证实 → PARTIAL**。板级用真实 LAN 前缀复测（§4）。

---

## 4. 板级窗口复测配方（可直接执行）

> 前提：RAM-only 上板（S-6 授权），官方 CLI 凭据用板级现有方式；以下命令均为官方 RouterOS 7.26 语法。QEMU 未闭环项优先在板上复测；外部依赖项需用户提供 WAN/server。

### 4.1 Hotspot（真机客户端 + captive portal）
```
# 在 br-lan 或物理 LAN 口上（示例 ether2）：
/ip address add address=10.5.50.1/24 interface=ether2
/ip pool add name=hs-pool ranges=10.5.50.100-10.5.50.200
/ip dhcp-server add name=hs-dhcp interface=ether2 address-pool=hs-pool
/ip dhcp-server network add address=10.5.50.0/24 gateway=10.5.50.1 dns-server=10.5.50.1
/ip hotspot profile add name=hs-prof hotspot-address=10.5.50.1 dns-name=hotspot.test login-by=http-chap,cookie
/ip hotspot add name=hs1 interface=ether2 address-pool=hs-pool profile=hs-prof
/ip hotspot enable hs1
/ip hotspot print detail        # 期望无 I 标志
# 真机客户端连 ether2，浏览器访问任意 http URL，期望 302 到 http://hotspot.test/login
/ip hotspot host print
/ip hotspot active print
```
判读：若板上仍 INVALID，记录 `/log print where topics~"hotspot"` + `ps`（hotspot 进程）+ `/ip service print`（动态端口），作为新证据。

### 4.2 IPsec 双向数据（板级对端或双板）
```
# A（本板）
/ip ipsec peer add name=p address=<peer-ip>/32 exchange-mode=ike2
/ip ipsec identity add peer=p auth-method=pre-shared-key secret=<secret>
/ip ipsec policy add peer=p src-address=<本地Lan>/24 dst-address=<对端Lan>/24 tunnel=yes action=encrypt
/ip ipsec active-peers print detail
/ip ipsec installed-sa print detail
/ip ipsec statistics print
# 从本地 Lan 主机 ping 对端 Lan；期望双向通，SA current-bytes 双向增长
# 同时抓 dmesg | grep -i 'netlink.*leftover' 验证 XG040G-IPSEC-XFRM-ATTR 是否复现
```
判读：若板级双向通，则 QEMU 单向为 QEMU/对端配置因素；若同样单向 + 104B 告警复现，按 S-10 对官方内核 XFRM netlink 属性做 REA。

### 4.3 BGP session dump（真实前缀）
```
/routing bgp instance add name=b as=65001 router-id=<router-id>
/routing bgp connection add name=peer instance=b remote.address=<peer> remote.as=65002 local.role=ebgp \
    output.keep-sent-attributes=yes output.network=<本地Lan>/24 connect=yes listen=yes
# 会话建立后：
/routing bgp session print detail
/routing bgp advertisements print
/routing bgp session dump-saved-advertisements numbers=0 save-to=bgpdump.txt
/file print detail where name~"bgpdump"
```
判读：必须 `output.keep-sent-attributes=yes`（本波已证）；有真实前缀后 dump 文件应出现。

### 4.4 Cloud / Backup-cloud（需 WAN + MikroTik 账号）
```
/ip cloud print
/ip cloud set ddns-enabled=yes
/ip cloud force-update
/ip cloud print            # 期望 status=updated、public-address/dns-name
/system backup save name=b1 password=<pw>
/system backup cloud upload-file src-file=b1.backup action=upload
/system backup cloud download-file secret-download-key=<key> dst-file=b1-dl.backup action=download
```
判读：QEMU 内两者 `failed to connect`/`Connection error`；板上 WAN 通时应到 `updated`/上传成功。

### 4.5 RADIUS（真实 server）
```
/radius add service=hotspot,login address=<radius-ip> secret=<s> authentication-port=1812 accounting-port=1813
/radius monitor 0
/radius incoming set accept=yes
# 用 hotspot 用户登录或 PPP 认证触发，观察 accept/accounting 计数
```

### 4.6 Keymat（QKD/KME）
```
/system keymat-provider print
/system keymat-provider add name=k1 type=qkd qkd-address=<kme-ip> qkd-certificate=<cert> qkd-kme-id=<id> qkd-peer-sae-id=<sae>
/system keymat-provider qkd-get-status numbers=0
/system keymat-provider qkd-get-key numbers=0 additional-sae-ids=<sae>
```
判读：无 KME/QKD 时 qkd 配置会因证书/服务失败；hkdf 类型可本地建 provider（本波 QEMU 已证），QKD 取键需服务与权限组。

### 4.7 ACME / SCEP（真实 CA）
```
# ACME（Let's Encrypt/企业 CA 均可，EAB 按 CA 要求）
/certificate add-acme name=acme1 domain-names=<real-domain> directory-url=https://<ca>/directory eab-kid=<kid> eab-key-b64=<key>
/certificate print detail where name=acme1
# SCEP（有真实 SCEP CA 时）
/certificate add-scep name=scep1 ca-identity=<ca> template=<template> scep-url=http://<ca>/scep challenge-password=<pw>
/certificate print detail where name=scep1
```

### 4.8 RPKI（真实 validator）
```
/routing rpki add group=r1 address=<validator-ip> port=3323 preference=1
/routing rpki session print detail
/routing rpki rpki-check prefix=<prefix>/24 group=r1 origin-as=<asn>
```

### 4.9 NTP / Internet-tools / bandwidth-test（真实上游/对端）
```
/system ntp client set enabled=yes servers=<ntp-ip>
/system ntp monitor-peers
/tool bandwidth-server set enabled=yes
/tool bandwidth-test address=<peer-ip> duration=5s user=<u> password=<p>
/tool speed-test address=<speedtest-server-ip>
```

### 4.10 CALEA
官方 7.26beta7 二进制无 `/tool calea`（`!calea`）→ **无需板级动作**，按官方 parity 记录。

---

## 5. 证据与哈希

- 本报告：`generic_groups_b1_20261211.md`（本目录）
- 逐组 transcript：`evidence/*.txt`（`internet-tools/ntp/proxy/socks/upnp/hotspot/cloud/backup-cloud/radius/keymat/acme/scep/rpki/calea/ipsec-config/bgp-config`）
- 双实例：`evidence/phase2_two_instance.txt`、`phase2_verdicts.json`、`phase2b.txt`、`phase2b_verdicts.json`、`bgp_dump*.txt/json`
- 补充：`evidence/followups1.txt`（BGP local.role/备份 action/keymat hkdf/SCEP 值域）、`followups2.txt`（加密备份上传、keymat 32B）、`acme_fake_requests.txt`
- QEMU：`evidence/qemu/gb1a-console.log`（sha256 `887f22ae820d6964e46f6121f7b96e311d2209501b2b6a6d7c46801976c4a04c`）、`gb1b-console.log`（sha256 `c204aeaa30ca768923b36eae0230da42f3540ba1dec8ed8973c431e70526cb9c`）、`qemu_version.txt`
- 运行脚本（可复现）：`qemu/run_gb1a.sh`、`qemu/run_gb1b.sh`、`qemu/ros_console.py`、`qemu/gg_phase1.py`、`qemu/gg_phase2.py`、`qemu/gg_phase2b.py`、`qemu/gg_followups1.py`、`qemu/gg_followups2.py`、`qemu/acme_fake.py` 等
- 全目录哈希：`SHA256SUMS`（同目录）
- 台账行：`XG040G-GENERIC-GROUPS-B1`（CAMPAIGN 台账，flock 追加；见 §7）
- 关键环境哈希：内核 `c6f9ccf7…`、initrd `3f422bfb…`、DTB `7c1859f6…`；guest uname `6.18.60 #152`；`/proc/modules`=64

---

## 6. 新发现与残余（诚实清单）

1. **`XG040G-IPSEC-XFRM-ATTR`（候选缺口，N 级待裁定）**：IKE2/PSK 建立、ESP SA 安装、出方向 ESP 加密计数均成功；但反向 SA 未使用、双向 ping 全丢；双方 XFRM stats 全 0；内核在 ipsec 进程编程时打印 `netlink: 104 bytes leftover after parsing attributes in process 'ipsec'`。候选解释：官方内核 XFRM netlink 属性集（vendor 扩展）在我方 6.18.60 上被部分忽略，可能导致回方向策略/SA 语义不完整。需 S-10：REA 官方 7.26 内核 `xfrm_user` 属性白名单/长度 + 板级双向复测。**未确认成立，不预设缺口。**
2. **Hotspot QEMU INVALID（环境/实例差异）**：四接口全 INVALID，服务进程运行且 iface 配置已写入，captive redirect 未生效（返回 WebFig 页）。候选因素：QEMU initrd 的 flash/bundle 覆盖缺 hotspot html 集成（`reset-html` copy failed）、loader/unicl 时序；**需真机客户端复测**。
3. **bandwidth-test 0bps**：回环与 A→B 均认证/会话成功但无吞吐；不影响 Internet-tools 主项判定，板级用真实 btest 对端复测。
4. **Cloud/Backup-cloud 外部不可达**：`failed to connect` / `Connection error`；本地侧校验与菜单 PASS。
5. **BGP dump 文件未证实**：会话与命令前置已证（`keep-sent-attributes`），实验未产生已发送前缀；板级用真实 LAN 前缀复测。
6. **CALEA**：官方二进制 `!calea` + `bad command name calea` → 官方 parity 负结果，非我方缺口。
7. **BGP `local.role` 强制参数**：7.26 的 `/routing bgp connection add` 必须给 `local.role`（ebgp/ibgp 等），缺省即 `Script Error: missing value(s) ... local.role`；已写入板级配方。
8. **RouterOS SSH 登录限流**：短时间高频新会话会临时拒绝（Permission denied/rc=5），ControlMaster 复用后稳定；后续 QEMU CLI 波建议默认复用。

---

## 7. 台账行（CAMPAIGN ledger）

- 文件：`git/opros_build/docs/campaign/ledger/results.jsonl`（append-only，flock）
- 行 ID：`XG040G-GENERIC-GROUPS-B1`
- status：`PARTIAL`（5 PASS / 4 PARTIAL / 6 ENV-BLOCKED / 1 N）
- note：含本报告 sha256、kernel/initrd 哈希、各组判定与证据路径、未上板/未提交声明。

---

## 8. 结论与下一步

- **已闭环（PASS）**：Internet-tools（核心项）、NTP-peers、Proxy、SOCKS、UPnP。
- **部分闭环（PARTIAL）**：Hotspot（配置+服务启动，激活/重定向待真机客户端）、IPsec（控制面+出方向 ESP，双向数据待板级/REA）、BGP-session-dump（会话+命令，dump 文件待真实前缀）、Cloud（本地侧+外部不可达）。
- **本地侧已验、外部 ENV**：Backup-cloud、RADIUS、Keymat、ACME（客户端流程已真实驱动）、SCEP、RPKI。
- **官方 parity 负结果**：CALEA。
- **下一步（板级窗口，配方见 §4）**：Hotspot 真机客户端；IPsec 双向 + XFRM 104B REA；BGP 真实前缀 dump；Cloud/Backup/RADIUS/Keymat/ACME/SCEP/RPKI 的真实外部服务验收。

（完）
