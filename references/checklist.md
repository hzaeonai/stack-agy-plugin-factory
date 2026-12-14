# 交付验收清单

逐项勾选，未验证的在交付说明里明确写出。

## 结构与元数据
- [ ] `name` 与 MCP server 名未与已安装插件冲突（内置 `plugin` 技能 Step 0）
- [ ] `plugin.json` 只含合法字段，3 条 `suggestedPrompts`，logo 路径相对且文件存在
- [ ] `mcp_config.json` 使用 `${PLUGIN_ROOT}`/`${PLUGIN_DATA}`，无硬编码绝对路径
- [ ] 三处版本号一致（plugin.json / package.json / SERVER_INFO）

## 功能
- [ ] 入口工具 `{}` 调用返回默认视图；`aux_pane`/`global` 标题本地化
- [ ] UI 专用工具均 `visibility:["app"]`，且以 `app_` 开头
- [ ] 大数据由 app-only 工具返回，`structuredContent` < 1 MiB
- [ ] 资源 MIME 正确、HTML < 10 MiB、未构建时有友好提示
- [ ] 密钥 0600、原子写、UI 与日志无明文
- [ ] Hook：空输入/坏 JSON 静默退出；有超时；有总开关；不阻塞主流程
- [ ] 外部 API 失败有错误态；本地数据缺失有空态

## 视觉与交互
- [ ] 卡片、间距、导航和胶囊按钮符合[通用设计规范](design.md)或用户指定的设计要求。整页与辅助栏只有一处产品标题，对话内标题仍可识别
- [ ] 在面板实际可用宽度约 320/390 px（窄栏）、1164 px（14 寸笔记本场景）、2560 px（外接宽屏场景）检查；内容按宿主宽度铺满，只有规定的边距，无横向滚动、文字截断或过宽留白
- [ ] 检查亮、暗主题及切换；宿主变量有 fallback，表单与焦点环清晰
- [ ] 设置可从面板按钮和设置工具入口抵达。进入时聚焦标题，返回操作沿用胶囊按钮，保留已选页签、滚动与焦点。已有筛选、选中项和派发草稿的插件须额外确认状态保留
- [ ] 从已有对话进入全局面板后，宿主后退能返回同一条对话。若提供自定义退出，同样在真实宿主验证并记录版本
- [ ] 有派发功能时验证窄宽表单、提交期间防重、失败保留草稿、成功以真实回执为准
- [ ] 加载/空/错误/降级四态齐全
- [ ] 三语文案完整，无硬编码中文漏在英文界面

## 验证命令
- [ ] 首次运行 `npm --prefix web install`，并按 `ego-browser skill` 启动 Ego Lite。提交 `web/package-lock.json`，供生成的 GitHub Actions 复现依赖
- [ ] `npm run verify` 全绿，覆盖 TypeScript、单文件产物、协议测试、Ego Lite 浏览器 UI 与启动冒烟。浏览器对实际尺寸、标题、主题、焦点、滚动、保存和错误恢复做断言
- [ ] 模板的业务示例被替换时，同步调整 UI 用例的入口、设置和服务端适配，保留适用的公共行为断言
- [ ] `./install.sh` 成功并通过启动器自检
- [ ] 需要人工看预览或截图时用 ego-browser 技能（Ego Lite）
- [ ] 重启 MCP（`RefreshMcpServers`，server 名为 `<插件>_<短名>`）后，**在真实宿主打开面板**，核对加载的安装产物、入口标题与返回对话。浏览器预览的结果单列，保留尚未实测的宿主项目
- [ ] 重新跑内置 `plugin` 技能 Step 0 清单，确认插件及其工具出现

## 常见坑
| 现象 | 原因 / 处理 |
| --- | --- |
| 面板白屏 | `connect()` 前未注册处理器 / 脚本被 CSP 拦；务必单文件内联 |
| GUI 启动找不到 node/python | PATH 不全；使用 `run-*.sh` 探测 Homebrew/nvm/fnm/volta |
| 改了服务端没生效 | 运行中的 server 是旧进程，需 `RefreshMcpServers` |
| 入口不出现在 "+" 菜单 | 缺 `com.google.antigravity/ui.entrypoints` 或工具没有 `resourceUri` |
| 全局视图按钮无效 | 没有 `message`/`updateModelContext` 能力，用 `getHostCapabilities()` 隐藏 |
| 点「返回对话」无反应 | 先用宿主自带后退，验证返回原对话；`requestTeardown()` 在 2.40.0 未能实现该导航 |
| 出现两处产品标题 | 检查宿主是否已渲染标题，并区分整页/辅助栏和对话内渲染 |
| 状态丢失 | iframe 无持久存储，改为 app-only 工具写服务端 |
| 切主题颜色不对 | `onhostcontextchanged` 里重新应用 `styles.variables` |
| `plugin.json` 改了字段没反应 | 未知字段被静默丢弃，核对字段名 |
