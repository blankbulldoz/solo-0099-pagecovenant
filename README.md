# 页契 · Pagecovenant

页契是扇页恢复联审服务。把独立采集端的二进制声明放入中文工作台，检查最新代次是否具备两份一致的见证。可交接范围可下载原始页字节及复核凭证。

## 启动

需要 Python 3.10 或以上和支持 ES 模块的浏览器。服务只使用 Python 标准库。在项目根目录运行：

```sh
python3 -m pagecovenant.service.server --port 8769
```

浏览器打开 `http://127.0.0.1:8769`。点击「装入示范原件」，检查可交接、撤页、未见状态与不同意见。把范围设为 `[0, 3)`，生成凭证、下载原始字节，再打开凭证原样复核。选择「内层游程越界」和其他示范混合逐件接收，看完整性错误与合法来源如何呈现。示范来源取自合成介质。

## 接口

所有操作在 `/pagecovenant/api/` 下，除示范与状态读取使用 GET，其余使用 JSON POST。单件的 `wire` 为原件 Base64，联审的 `inputs` 是两或三份原件 Base64 列表。`receive` 接收一至六份。对照的 `against` 表示第二组，`verify` 另收 `certificate`。`start` 和 `stop` 表示左闭右开页窗。`author` 接收 `medium`、`lane`、`pages`、`version` 和 `claims`。声明格式为 `[页号,代次,动作]` 或 `[页号,代次,1,十六进制字节]`。`trace` 接收 `page`，`reseal` 接收 `version` 和 `storage`（`raw` 或 `compact`）。`extract`、`author`、`reseal` 成功时返回二进制下载。具体协议见规格。

| 操作 | 入口 |
| --- | --- |
| 制件、整流核验、页史 | `author`、`inspect`、`trace` |
| 联审、范围交接、裁决比较 | `adjudicate`、`extract`、`compare` |
| 重封、凭证生成、凭证复核 | `reseal`、`issue`、`verify` |
| 混合逐件接收 | `receive` |

默认绑定回环地址，原件不在服务外留存。接件槽为 4，套接字空闲读取上限为 4 秒，请求正文上限 13,000,000 字节。来源标识需要使用者核对。摘要核验内容完整性。

## 工作流检查

```sh
python3 -m compileall -q pagecovenant
python3 -m pagecovenant.walkthrough all
```

检查启动独立临时端口，经实际 HTTP 接口运行示例及拒绝路径。自动化测试套件延后。

示范原件目录 `examples` 列出小介质与整介质。`full-a`、`full-b`、`full-c` 是 4096 页的同介质独立来源。`full-align` 比较时替换 `full-c`，`full-revision` 比较时替换 `full-b`，`full-short` 是 `full-b` 的封尾截断样件。浏览器选择整介质后可手动将止页设为 4096。
