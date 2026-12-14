# 工程约定

## 仓库结构（Node 方案）

```text
<plugin-name>/
├── plugin/                   # 软链接安装的内容；只放运行时文件
│   ├── plugin.json           # name/displayName/version/description/logo/author/repository/suggestedPrompts(3 条)
│   ├── mcp_config.json       # server 名短（如 dashboard），平台自动加 <plugin>_ 前缀
│   ├── hooks.json            # 可选；键为插件名
│   ├── bin/run-node.sh       # 启动器：探测 node
│   ├── server/               # index.mjs（协议）+ store/collector 等纯逻辑模块
│   ├── hooks/                # 可选
│   ├── skills/<名>/SKILL.md  # 可选
│   ├── dist/app.html         # 构建产物（单文件，提交或随发布生成）
│   └── assets/logo.svg       # 128x128，亮暗两套 prefers-color-scheme，留约 10% 边距
├── web/                      # React + Vite + vite-plugin-singlefile
│   ├── src/ui/               # 通用面板组件与设置导航
│   └── ui-tests/             # Playwright 与本地 MCP Apps 模拟宿主
├── tests/                    # node --test；含 mcp-server.test.mjs 与 smoke-local.mjs
├── .github/workflows/verify.yml # 安装锁定依赖并运行 npm run verify
├── assets/                   # README 截图/示意图
├── install.sh  package.json  README.md  README.en.md  LICENSE  .gitignore
```

Python 方案（可选）对应：`plugin/scripts/*.py`（纯标准库实现同样的 JSON-RPC）、`bin/run-python.sh`（探测 python3≥3.9）、前端用任意打包器内联为单个 `plugin/ui/app.html`，测试用 `unittest`。目录职责与 Node 方案一一对应。

## plugin.json

- 只用文档字段：`name displayName version description logo author repository homepage suggestedPrompts disabled`；多余字段会被静默丢弃。
- `description` 写清"做什么、给谁"，中文，一两句。
- `suggestedPrompts` 3 条，以动词开头，直接可点。
- `logo` 为相对路径 svg/png。

## mcp_config.json

```json
{"mcpServers":{"<短名>":{"command":"bash","args":["${PLUGIN_ROOT}/bin/run-node.sh","${PLUGIN_ROOT}/server/index.mjs","--data-dir=${PLUGIN_DATA}"]}}}
```

## 服务端（server/index.mjs）

- 零依赖，手写 stdio JSON-RPC（按行）：`initialize`、`ping`、`tools/list`、`tools/call`、`resources/list`、`resources/read`，通知忽略。capabilities 声明 `tools`（需要动态标题则 `listChanged:true`）与 `resources`。
- 协议层与业务层分离：`getToolsList()`、`handleToolCall(name,args,ctx)` 为导出纯函数，`ctx` 注入 `store`、`lsOptions`、`fsOptions`，便于测试。
- UI 资源：`ui://<插件名>/app.html`，MIME `text/html;profile=mcp-app`，`_meta.ui.prefersBorder:false`；HTML 读取支持环境变量覆盖路径（如 `<PLUGIN>_HTML`）以便不构建就能迭代，并按 `size:mtime` 缓存；文件缺失返回可读的"尚未构建"页。
- 入口工具 `_meta` 三件套：`ui.resourceUri`、`ui/resourceUri`、`com.google.antigravity/ui.entrypoints`（`aux_pane` / `global`，各带 `title`）。入口标题按 locale 本地化。
- 工具返回：`content`（给模型的短句，不含敏感信息）+ `structuredContent`（给 UI）。
- 错误：工具内部异常捕获为 `{isError:true, content:[...]}`，不要让进程崩溃。stdout 只输出协议，日志写 stderr。

## 本地数据（store.mjs）

- 数据目录：`--data-dir` > `PLUGIN_DATA` > `~/.gemini/config/plugin-data/<插件名>`。
- 设置文件带 `version`，读取时与默认值合并、容错损坏 JSON；写入走"临时文件 + rename"，敏感文件 `0600`。
- 增量账本/缓存放数据目录，可随时重建；提供"重建缓存"app-only 工具。

## 读取 Antigravity 本地数据

- 优先走 Language Server 本地 Connect 接口（`ANTIGRAVITY_LS_ADDRESS` / `ANTIGRAVITY_CSRF_TOKEN`，仅调用读/公开方法），失败回退读本地文件，并在 UI 标注"降级"。
- 会话 id、模型名等从 Hook 载荷获取（`conversationId`、`modelName`、`hookEventName`），Hook 写入数据目录供面板读取。

## Hook

- `hooks.json` 顶层键为插件名，事件如 `PreInvocation`、`Stop`；命令用 `bash ./bin/run-node.sh ./hooks/x.mjs`（相对插件根），`timeout` 小（建议 3–10 秒）。
- 从 stdin 读 JSON，**带超时与大小上限**；无输入、解析失败都静默 `exit 0`。
- 去重/节流（如 5 秒内同状态不重复写）；绝不阻塞主流程；耗时工作（调模型）要有硬超时并后台化/记录失败。
- 必须有总开关（暂停/恢复）与"人工结果优先"的保护（如手动标题锁定）。

## 前端构建

- `web/`：React 19 + `@modelcontextprotocol/ext-apps` + `lucide-react` + Vite 6 + `vite-plugin-singlefile`。构建先执行 `tsc --noEmit`，再将 Vite 单文件输出 `plugin/dist/index.html` 改名为 `app.html`。
- 连接顺序：先注册 `ontoolinput/ontoolresult/onhostcontextchanged`，再 `app.connect()`；之后读取 `getHostContext()` 应用主题。
- 用 `getHostCapabilities()` 决定是否展示依赖 `message`/`updateModelContext` 的按钮（global 视图没有）。
- 数据加载：入口 `structuredContent` 只带 `initialView/initialTab` 等轻量参数。真实数据在挂载后用 `app.callServerTool` 调用 app-only 工具。刷新失败保留已有数据，展示错误与重试。只有业务需要时再轮询，页面隐藏时暂停。
- 概览与设置是模板视图。设置独立显示，概览保持挂载，存储返回所需的滚动和焦点。偏好保存以 `app_save_settings` 回执为准。工具直达与面板内按钮共用导航；业务筛选和输入草稿应有明确的状态归属。
- Antigravity 已实测整页和辅助栏由宿主提供产品标题。生成模板使用宿主名为 `Antigravity` 且未提供 `containerDimensions` 识别这两种呈现，升级目标宿主时复核。全局返回对话由宿主负责，`requestTeardown()` 在已测的 2.40.0 无法完成此导航。

## install.sh

软链接 `plugin/` 到 `~/.gemini/config/plugins/<名>`：先校验 `dist/app.html` 存在；已有软链接则替换，已有真实目录则拒绝并提示；最后执行启动器 `-v` 自检并打印入口位置。

## 测试

- Node：`node --test tests/*.test.mjs`，覆盖 ① 纯逻辑（解析、计费/规则、合并）② 子进程拉起 server 的协议测试（initialize→tools/list→tools/call→resources/read，断言入口 `_meta`、`app` 可见性、MIME）③ `smoke-local.mjs` 对真实本机数据只读冒烟。
- Python：`unittest` + `mock`，不发真实请求，临时目录隔离数据。
- Node 模板首次运行 `npm --prefix web install` 和 `npm run ui:install`。`npm run verify` 依次运行构建、协议测试、`test:ui` 和启动冒烟。提交 `web/package-lock.json`，使生成的 CI 能用 `npm ci` 安装对应版本。GitHub Actions 可在分支保护中设为合并检查。
- UI 测试使用 Chromium 打开 `plugin/dist/app.html`。模拟宿主监听本机临时端口，调用模板服务端并为每个用例隔离数据。断言实际布局和交互，避免逐像素截图比较。新增业务时按实际视图调整测试数据和语义定位，补上项目自己的关键状态与流程断言。
- 工厂 CI 从空目录生成示例再运行同一套检查。真实安装、MCP 刷新、宿主标题及返回原对话仍要在目标 Antigravity 上验证，报告注明覆盖范围。
- 修 Bug 先写回归测试。

### 为旧插件补用模板与检查

在临时目录生成新示例。按需迁移 `web/src/ui/` 和样式，把公共面板接入现有业务。再接入 `web/ui-tests/`、Playwright 配置、依赖和命令。调整模拟宿主的工具适配和断言，使它能验证旧项目的真实入口、设置和返回状态。检查通过后再启用 CI。

## 版本与发布

`plugin.json`、`package.json`、`SERVER_INFO` 三处版本同步；语义化版本；改动后重启 MCP（见内置 `mcp-app-development` 的 `RefreshMcpServers`）。
