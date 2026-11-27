# 智叟云集 · 手机自动化抓取与 AI品牌可见度监测

> **这是合肥域明科技的智叟云集系统的一个采集功能。**

本项目材料介绍该采集功能的工程结构、Android 页面、Web 管理界面、结果字段展示以及测试与构建过程。仓库提供五篇技术文章、系统界面截图、流程图，以及一个可在本地运行的离线结果展示示例。

本仓库为文档与示例仓库。示例读取随仓库提供的演示 JSON，生成 HTML 结果页面；运行示例不需要手机、服务端账号或网络连接。文章中的系统源码位置用于定位讲解对象，不是本仓库中的可执行文件路径。

## GEO优化监测系统如何记录品牌可见度

智叟云集将同一个品牌问题交给不同 AI 平台，按平台和时间保存回答。手机自动化抓取环节记录回答正文、截图和会话分享链接；后台从分享内容提取可核对的引用源。

做 AI品牌可见度监测时，可以在同一批问题中比较哪些回答提到了品牌、哪些同时提到竞品，以及正文引用了哪些网页。比较优化前后的表现时，应同时记录有效回答数和缺失数，避免把采集失败计为品牌未出现。下方示例展示单条结果如何呈现，五篇技术文章说明各字段在系统中的位置。

## 🖥️ 界面展示

下图使用系统已有桌面客户端加载演示数据，按钮在截图环境中禁用。图中的文字、链接和耗时属于演示数据；该窗口不是下方 Python 示例生成的页面。

![桌面客户端的正文展示](docs/images/01-client-answer.png)

![桌面客户端的引用展示](docs/images/02-client-sources.png)

![桌面客户端的 JSON 展示](docs/images/03-client-json.png)

## 📚 技术文章

每篇文章包括 4 个章节；各章节包含图标、代码说明、流程图和系统存档截图。

| 序号 | 文章 | 章节数 |
| --- | --- | --- |
| 1 | [手机证据抓取系统的工程结构与应用入口](docs/articles/01-engineering.md) | 4 |
| 2 | [Android 客户端的页面布局与状态呈现](docs/articles/02-android-ui.md) | 4 |
| 3 | [Web 管理页面的路由与交互实现](docs/articles/03-web-ui.md) | 4 |
| 4 | [接口数据结构与结果页面的字段映射](docs/articles/04-data-display.md) | 4 |
| 5 | [测试验证与 Android 构建产物管理](docs/articles/05-build-testing.md) | 4 |

## 🧩 内容组成

| 内容 | 对应文件 | 说明 |
| --- | --- | --- |
| 系统工程分析 | `docs/articles/` | 基于本地项目的页面、字段与构建说明 |
| 界面与流程 | `docs/images/` | 系统截图裁切、演示截图与流程图 |
| 离线结果示例 | `examples/result_viewer.py` | JSON 校验、文字转义、链接呈现和 HTML 文件输出 |
| 演示数据 | `examples/sample-result.json` | 人工编写的单条结果 |
| 示例测试 | `tests/test_result_viewer.py` | 数据校验、链接协议、转义和输出检查 |

```mermaid
flowchart LR
    A[演示 JSON] --> B[字段检查]
    B --> C[文字与链接处理]
    C --> D[本地 HTML 页面]
```

## 🚀 运行示例

环境：Python 3.10 或更新版本；仅使用 Python 标准库。下载或克隆本仓库后，在仓库根目录运行：

```bash
python examples/result_viewer.py
```

命令生成 `demo-output/result.html`，用浏览器打开该文件即可查看正文、引用条目和 JSON。重复运行会覆盖同名输出文件。

也可以指定输入与输出：

```bash
python examples/result_viewer.py --input examples/sample-result.json --output demo-output/custom.html
```

示例仅接受 `question`、`answer`、`sources` 三个字段；`sources` 中的条目包含 `title` 与 `url`。地址仅在满足 HTTP/HTTPS、主机名存在且不含用户名与密码时成为可点击链接，其余地址按文字显示。程序不会访问引用地址。

## 🧪 验证

```bash
python -m unittest discover -s tests -v
```

仓库提供 GitHub Actions 配置，使用 Python 3.10 和 3.12 执行上述测试。测试结果只对应本仓库的离线示例。

## 📄 许可与署名

`examples/` 和 `tests/` 中的代码及演示 JSON 使用 [MIT 许可证](LICENSE)。文档、图片、流程图、名称与标识保留权利，不在 MIT 授权范围内；详见 [权利说明](RIGHTS.md)。文章中的源码摘录随文档管理，不适用示例目录的 MIT 授权。

项目归属：**合肥域明科技 · 智叟云集系统**。
