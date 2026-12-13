---
name: stack-agy-plugin-factory
compatibility: 面向 Antigravity。生成需 Python 3，构建需 Node.js 22+，宿主验收需实际插件环境。
description: 从零制作 Antigravity 插件的通用流程、工程结构、视觉规范与可运行脚手架（MCP App 可视化面板 + 可选 Hook + 可选 Skill + 本地数据 + 测试 + install.sh）。用户说"做个 Antigravity 插件""给插件加设置面板/看板/Hook""新建 MCP App"时使用。
---

# Antigravity 插件工厂

一套自包含的方法：流程 + 工程约定 + 设计规范 + 脚手架。所有内容都在本技能目录内，不依赖任何外部项目或源码。

> 平台机制（`plugin.json` 字段、`_meta` 入口、CSP、生命周期、`RefreshMcpServers`）以 Antigravity 内置技能 `plugin` 与 `mcp-app-development` 为准（若当前环境存在则先读）；本技能负责"怎么组织、怎么做得稳、做得好看"。

## 按交付范围执行

只讨论方案时给出选型与理由。生成骨架时用脚手架并验证生成物。完整插件按下列步骤构建与验收。安装、挂载和重启须在已授权的目标环境进行。缺少宿主时可交付本地构建与测试结果，标明未完成的宿主验收。

1. **只澄清影响实现或授权的问题**：解决什么问题；需要哪些形态——面板（侧栏 `aux_pane` / 整页 `global` / 对话内 inline）、Hook（`PreInvocation` / `Stop`）、对话内 Skill；有无外部 API/密钥；是否需要本地持久数据。能推断的不要问。
2. **选型**（见下表）并一句话告知用户。
3. **命名**：小写 kebab-case；先查已安装插件，确保 `name` 与 MCP server 名不冲突。无法读取目标环境时列为安装前核验项。
4. **脚手架**：
   ```bash
   python3 <本技能目录>/scripts/scaffold.py <插件名> --dir <父目录> [--hook] [--skill] [--author 名]
   ```
   生成可直接构建、测试、挂载的仓库骨架（需 Node 22+、Python 3）。
5. **实现**：先服务端（存储 → 工具），再前端，最后 Hook/Skill。遵守 `references/engineering.md`、`references/design.md`。
6. **验证**：按 `references/checklist.md` 核对本次范围，完整验收须覆盖以下事项（构建、测试、冒烟、挂载、重启 MCP、真实打开面板看渲染）。
7. **文档**：README 至少含价值主张、安装、入口位置、截图、隐私说明、许可证。
8. **交付**：说明插件位置、入口、已验证项与未验证项。

## 选型

| 场景 | 选择 |
| --- | --- |
| 交互面板、图表、多视图（默认） | Node 22 + React 19 + Vite 单文件 |
| 面板简单、逻辑偏 Python 生态 | Python 3.9+ 标准库 + 单文件前端（见 engineering.md 说明） |
| 只要对话内能力 | 只做 Skill（`SKILL.md` + 脚本），不硬配 MCP |
| 后台自动动作 | Hook：快、静默、可关 |

## 硬性原则

1. 一个插件一个目的；入口少而清晰。
2. 仓库与安装分离：仓库含 `plugin/`（运行时内容）、`web/`、`tests/`、`install.sh`；用软链接把 `~/.gemini/config/plugins/<名>` 指向仓库 `plugin/`，改完即生效。
3. 零侵入：不改客户端本体与签名，只读官方本地数据或调用公开本地接口。
4. 密钥/隐私：仅存 `${PLUGIN_DATA}`，`0600`、原子写；回传 UI/模型一律脱敏；日志不含会话正文。
5. 面板状态放服务端（iframe 无持久存储），编辑即保存（app-only 工具）。
6. 工具分层：给模型的工具少而语义化；给 UI 的以 `app_` 为前缀且 `visibility:["app"]`；入口工具无参也返回默认视图。
7. 大数据走 app-only 工具（`structuredContent` 上限 1 MiB）。
8. 跟随宿主主题与语言；至少 `en / zh-CN / zh-TW`。
9. 可测可降级：核心逻辑纯函数 + 依赖注入；测试不碰真实网络与用户数据；失败有明确空态/错误态。
10. 启动器容错：探测 Homebrew/nvm/fnm/volta 等路径（GUI 启动 PATH 不全），失败给可读报错。

## 目录

- `references/engineering.md`：目录结构与服务端/Hook/数据/构建/安装/测试约定
- `references/design.md`：视觉与交互规范
- `references/checklist.md`：验收清单与常见坑
- `scripts/scaffold.py`：脚手架生成器（模板内置于脚本）
