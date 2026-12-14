# 面板设计与交互

本页定义通用的 Antigravity 面板样式。[脚手架](../scripts/scaffold.py)生成 `web/src/ui/Panel.tsx`、`web/src/styles/global.css` 和设置导航 `usePanelNavigation.ts`。直接使用 `PanelShell`、`PanelHeader`、`PanelCard` 和 `PanelAction` 搭建面板。业务页面可组合这些组件，设定自己的内容与导航。样式、图标和代码由目标项目构建进单文件 HTML。

## 颜色令牌

宿主变量优先，带 fallback：

```css
:root{
  --bg-page:var(--color-background-primary,#f5f6fa);
  --bg-card:var(--color-background-secondary,#fff);
  --bg-subtle:var(--color-background-tertiary,#f2f4f8);
  --text-main:var(--color-text-primary,#0f172a);
  --text-muted:var(--color-text-secondary,#525e70);
  --text-faint:var(--color-text-tertiary,#94a3b8);
  --border-color:var(--color-border-primary,rgba(15,23,42,.08));
  --shadow-card:0 1px 2px rgba(15,23,42,.04),0 8px 24px rgba(15,23,42,.03);
  --accent:#6d28d9; --accent-soft:rgba(109,40,217,.1);
  --ok:#10b981; --warn:#f59e0b; --danger:#ef4444; --info:#3b82f6; /* 各配 -soft 12% 透明度 */
  --radius-xl:18px; --radius-lg:16px; --radius-md:11px; --radius-sm:8px;
  --ease:cubic-bezier(.22,1,.36,1);
}
[data-theme="dark"]{ /* 同名变量改暗色值；accent 提亮为 #a78bfa */ }
```

连接和宿主上下文变化时应用 `applyDocumentTheme` 与 `applyHostStyleVariables`。宿主未提供主题时跟随系统。用 `color-scheme` 保持表单控件和滚动条的主题一致。字体沿用 `--font-sans`，数字用 `font-variant-numeric: tabular-nums`。

## 布局

- **整页与辅助栏**由 Antigravity 显示插件标题，内容区保留业务标题和操作。**对话内**卡片按需显示自己的标题。同一份 HTML 按实际容器宽度适配，`initialView` 和 `initialTab` 只表达业务入口。
- **版心**用 `width: 100%` 铺满当前面板。桌面左右各留 16 px，宽度 `≤520px` 时各留 14 px。外接宽屏沿用相同边距。长文段落可独立限宽，栅格用 `minmax(0, 1fr)` 和窄屏单列处理长标题。
- **顶部操作**与下方卡片左右对齐，不加贯穿面板的分割线。右侧次要操作沿用中性色胶囊，32 px 高、13 px 图标、6 px 间距。强确认操作使用宿主强调色。操作组在窄宽时换行并保留文字。
- **卡片**以 `--bg-card` 为表面，默认使用 16 px 圆角、1 px 边框及浅阴影。内边距为上下 14 px、左右 20 px。标题与正文分层，卡片内的行支持换行。
- **分段导航**用于多个并列视图。低对比容器用 3 px 内边距和 2 px 间距，按钮用 `6px 13px` 内边距和胶囊圆角。当前项有独立表面和浅阴影，并暴露 `aria-current`。右侧操作与左侧分段在窄屏重排。单视图无需增加一个装饰性页签。
- 图标用 `lucide-react`。自带字体、SVG 与样式打包到单个 HTML。图表按数据需要选用 SVG/CSS 或组件。

## 状态必须齐全

视图覆盖加载、空态、错误与恢复。刷新时保留上次成功数据，错误提示说明可用的恢复动作。数据来源回退时显示采集范围与更新时间。

## 交互

- **设置**使用独立页面。右上角提供与刷新同样式的返回按钮，标签写明返回位置，如「返回概览」。进入后聚焦设置标题，返回后恢复原视图已有的页签、筛选、选中项、草稿与滚动位置，焦点回到设置入口。简单偏好用 app-only 工具即时保存，提供保存中、成功和失败反馈。多字段表单可集中保存。
- **退出全局面板**使用 Antigravity 自带后退。在 2.40.0 实测，宿主后退可返回原对话，`requestTeardown()` 未能完成该导航。需要自定义退出按钮时，先在目标宿主版本验证正式导航接口及返回原对话的结果。
- 密钥输入框：已保存时仅显示"已保存"徽标，不回显明文；提供"清除"。
- 连通性/刷新按钮显示进行中与耗时；轮询在页面隐藏时暂停。
- 固定选项可使用带标签的原生 `select` 并验证深色。可搜索的长列表优先复用现有选择器，检查键盘选择、触发器与弹层宽度，以及长文本在窄栏的换行。

### 可选的业务场景

- **任务看板**在宽屏并排显示队列和详情，在窄栏打开单列详情，提供返回队列的胶囊按钮并保留筛选。任务时间、进度、事件、文件和最终回复按真实记录展示。未知状态显示「暂无记录」，任务失败与单次命令失败分别表达。详情、设置和结果阅读各有明确入口。
- **派发与续发**共用表单与提交逻辑。先输入任务，再核对项目、范围和执行模式。提交期间防重复点击，失败保留草稿。提交成功以执行端回执为准。窄栏保持提交操作可达，弹层可用 `Esc` 关闭并恢复焦点。

## 多语言

三语 `en / zh-CN / zh-TW`。脚手架按用户设置、宿主 `locale`、系统语言的顺序解析，最终回退至 `en`。环境配置按同一优先级解析服务端入口标题。数字与日期用 `Intl`，保留产品名称的原拼写。

## 文案

简体中文为主，简短、动词开头；单位与数字之间不加多余空格规则保持一致；错误文案说明"发生了什么 + 怎么办"。

## Logo

128×128 svg，线条风格，1.85 描边，圆角端点，`@media (prefers-color-scheme: dark)` 切换前景色，四周留约 10% 空白。
