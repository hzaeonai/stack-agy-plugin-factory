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

## 视觉
- [ ] 亮/暗主题都检查过；宿主变量带 fallback
- [ ] 侧栏窄宽与全局宽屏都检查过，无横向滚动与截断
- [ ] 加载/空/错误/降级四态齐全
- [ ] 三语文案完整，无硬编码中文漏在英文界面

## 验证命令
- [ ] `npm --prefix web install && npm run build` 成功，`plugin/dist/app.html` 生成
- [ ] `npm test` 全绿（含协议子进程测试）
- [ ] `npm run smoke` 对真实本机数据只读通过
- [ ] `./install.sh` 成功并通过启动器自检
- [ ] 重启 MCP（`RefreshMcpServers`，server 名为 `<插件>_<短名>`）后，**真实打开面板**确认渲染与交互。可在浏览器打开的预览用 ego-browser 技能（Ego Lite）截图；宿主内嵌面板在实际宿主中验收
- [ ] 重新跑内置 `plugin` 技能 Step 0 清单，确认插件及其工具出现

## 常见坑
| 现象 | 原因 / 处理 |
| --- | --- |
| 面板白屏 | `connect()` 前未注册处理器 / 脚本被 CSP 拦；务必单文件内联 |
| GUI 启动找不到 node/python | PATH 不全；使用 `run-*.sh` 探测 Homebrew/nvm/fnm/volta |
| 改了服务端没生效 | 运行中的 server 是旧进程，需 `RefreshMcpServers` |
| 入口不出现在 "+" 菜单 | 缺 `com.google.antigravity/ui.entrypoints` 或工具没有 `resourceUri` |
| 全局视图按钮无效 | 没有 `message`/`updateModelContext` 能力，用 `getHostCapabilities()` 隐藏 |
| 状态丢失 | iframe 无持久存储，改为 app-only 工具写服务端 |
| 切主题颜色不对 | `onhostcontextchanged` 里重新应用 `styles.variables` |
| `plugin.json` 改了字段没反应 | 未知字段被静默丢弃，核对字段名 |
