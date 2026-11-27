# Agent Dashboard · Agent 工作看板

[English](README.md) · [下载 v0.1.0](https://github.com/mingmingde5106/agent-dashboard/releases/tag/v0.1.0) · MIT 开源 · 本地优先

把同一项目下的 Codex、ChatGPT、Work、Dot 会话放在一起。打开看板就能看到哪些任务等你处理、近 7 天或 30 天在哪些项目上交互最多，并跳回原始会话。

![深色中文看板，展示合成项目与任务状态](docs/media/overview-zh-dark.png)

## 快速开始

解压发布包后，Mac 上双击 **Start-Codex.command** 即可启动带 Codex 自动发现的看板。也可以进入项目目录，用 Python 3.9 或更高版本运行：

```sh
python3 dashboard.py serve --codex --open
```

浏览器地址为 `http://127.0.0.1:8765`，在终端按 Ctrl+C 即可停止。仅需手动看板时使用 `python3 dashboard.py serve --open`。核心功能无需 API Key 或模型费用。

想先体验，可直接用现代浏览器打开发布包中的 **agent-dashboard.html**。选择「体验演示」即可查看合成项目，退出演示即可管理自己的项目。离线版支持手动记录，自动发现需要启动本地服务。

| 想做什么 | 怎么操作 |
| --- | --- |
| 添加关注 | 「新建项目」手工创建，或在「发现项目」中一键关注。 |
| 调整顺序 | 展开项目详情，可置顶、上移、下移、归档。到「已归档」恢复。 |
| 跨 Agent 关联 | 项目详情 → 关联会话；选择已发现的会话，或填写平台、名称和原始链接。 |
| 了解活跃度 | 切换 7 天或 30 天，查看交互次数、不同活跃日期和最近交互时间。 |
| 处理待办 | 「任务监控」筛选六种状态，点击会话链接回到原始环境。 |
| 手动补充与保存 | 会话上可「记一次交互」或「记录状态」。设置区提供备份与恢复。 |

**数据覆盖**：Codex 项目发现来自本地 App Server。交互计数从启用并信任 Hooks 后开始；历史线程更新时间只用于发现。任务状态根据观测更新，运行或等待信号超过 15 分钟后显示未知。ChatGPT、Work 和 Dot 当前依靠手动关联。演示和实际看板分开保存。

**升级**：备份看板，解压新版本并沿用相同浏览器、服务地址、端口和数据目录。Git 安装也可以切换到新的发布标签。详细位置、Hooks 安装及授权见安装教程。

[安装、Hooks 与升级](docs/INSTALL.md) · [产品与技术设计](docs/DESIGN.md) · [适配器指南](docs/ADAPTERS.md) · [隐私与安全](SECURITY.md) · [开发进度](docs/PROGRESS.md)
