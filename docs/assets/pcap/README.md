# 场景 02 抓包文件

| 文件 | 用途 |
|---|---|
| `02-arp-spoof.pcap` | 查看 ARP 欺骗产生的伪造 Reply |
| `02-tls-before-dns.pcap` | 查看 DNS 欺骗前经过 attacker 的 HTTPS 密文 |
| `02-dns-spoof.pcap` | 查看 DNS 查询和伪造 A 记录应答 |
| `02-tls-after-dns.pcap` | 查看 victim 与攻击者 HTTPS 服务之间的 TLS 会话 |
| `02-dns-tls.keys` | `02-tls-after-dns.pcap` 的 Wireshark TLS 解密材料 |
| `02-dns-phish.key` | 攻击者 HTTPS 服务的实验私钥 |
| `02-dns-phish.crt` | 攻击者 HTTPS 服务的实验证书 |

在 Wireshark 中打开 `02-tls-after-dns.pcap`，进入“编辑 > 首选项 > Protocols > TLS”，
通过 `RSA keys list` 的 `Edit...` 添加以下记录：

| 字段 | 值 |
|---|---|
| IP address | `10.30.50.99` |
| Port | `443` |
| Protocol | `http` |
| Key file | `02-dns-phish.key` |

应用设置后，使用 `http.request` 过滤器查看解密后的请求。

若当前 Wireshark 版本不提供 `RSA keys list`，可使用兼容方式：在同一 TLS 首选项页将
`(Pre)-Master-Secret log filename` 设置为 `02-dns-tls.keys`。

`02-tls-before-dns.pcap` 对应真实 server 的证书私钥，攻击者没有该私钥，因此只能看到
TLS 密文。

实验为便于演示 RSA 密钥解密，将 TLS 限定为 TLS 1.2 与 RSA 密钥交换套件。该设置仅用于
隔离靶场，不属于生产环境推荐配置。
