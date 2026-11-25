# NJUPT 网络攻防实验

本仓库提供基于 Docker 与 ContainerLab 的本地网络攻防实验环境。所有场景共用基础节点，Web 漏洞使用六个独立靶站镜像。场景通过 `scenarios/01.clab.yml` 至 `scenarios/11.clab.yml` 选择。

## 分支与文档

| 分支 | 内容 |
|---|---|
| `main` | 发布环境，包含实验基础设施、[使用说明](docs/使用说明.md)、[知识文档](docs/知识文档.md)和[实验指导](docs/实验指导.md)，不包含参考解法和题解证据。 |
| `solution` | 开发分支，包含全部实验环境、`docs/参考解决方案.md`、截图、抓包和题解辅助脚本。 |

日常开发和修订在 `solution` 完成。更新 `main` 时，先从最新 `solution` 合并，再删除参考解法、题解证据和题解辅助脚本，提交独立的发布变更。版本标签只创建在 `main`，使用注释标签并在说明中记录对应的 `solution` 提交哈希，例如：

```bash
git switch main
git merge --no-commit --no-ff solution
git rm -r docs/参考解决方案.md docs/assets/browser docs/assets/screenshots docs/assets/pcap docs/assets/wireshark
git rm -r --ignore-unmatch solutions
git commit -m "release: v0.1.0"
git tag -a v0.1.0 -m "solution=$(git rev-parse solution)"
```

`docs/assets/image-20261123215753692.png` 是使用说明中的环境图片，不属于题解证据，应保留在 `main`。

## 场景

| 编号 | 主题 | 节点 |
|---|---|---|
| 01 | 信息收集 | `server`、`gateway`、`attacker` |
| 02 | 网络欺骗与会话劫持 | `server`、`victim`、`dns`、`gateway`、`attacker` |
| 03 | 攻击检测 | `server`、`victim`、`dns`、`gateway`、`attacker` |
| 04 | 哈希破解 | `server`、`gateway`、`attacker` |
| 05 | SSH 弱口令爆破 | `victim`、`gateway`、`attacker` |
| 06 | SQL 注入 | `web-sqli`、`db`、`attacker` |
| 07 | XSS | `web-xss`、`db`、`bot`、`attacker` |
| 08 | CSRF | `web-csrf`、`db`、`bot`、`attacker` |
| 09 | SSRF | `web-ssrf`、`attacker` |
| 10 | 任意文件上传 | `web-upload`、`attacker` |
| 11 | IDOR | `web-idor`、`db`、`attacker` |

场景目录由 [catalog.yml](scenarios/catalog.yml) 维护。每个 Web 镜像只包含对应漏洞页面，不共享其他 Web 攻击入口。

场景 02、03、05 使用 `victim` 节点；场景 06 至 11 不部署 `victim`，Web 靶站统一映射到 WSL 的 `8080` 端口，Windows 宿主机通过 `http://localhost:8080` 访问。

## 使用流程

环境安装、镜像构建、学号设置、场景启动、victim 图形界面访问和清理统一见[使用说明](docs/使用说明.md)。实验原理见[知识文档](docs/知识文档.md)，场景目标与任务见[实验指导](docs/实验指导.md)。

## 安全边界

实验仅面向本仓库创建的本地隔离靶场。校园网、公网和其他未授权目标不在实验范围内。实验端口不得暴露到公网。

## 许可证

[MIT](LICENSE)
