# 视觉与交互规范（经验证的默认值，可按品牌替换）

目标观感：克制、信息密度高、与宿主融为一体；卡片化、圆角、低对比阴影，亮暗主题自动切换。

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

主题：`applyDocumentTheme(ctx.theme)` 设置 `data-theme`；字体 `var(--font-sans, -apple-system, "SF Pro Text", "Segoe UI", Roboto, sans-serif)`；数字用 `font-variant-numeric: tabular-nums`。

## 布局

- 两种宿主面积：**global**（整页，可多页签：首页/明细/趋势/设置）与 **aux_pane**（窄侧栏，单列紧凑）。同一 `app.html` 用 `initialView` 区分，窄栏使用紧凑组件。
- 页签栏置顶，设置作为最后一个页签；卡片栅格 `grid` 自适应，窄宽时折叠为单列。
- 不使用外链字体/图片/CDN；图标用 `lucide-react`；图表用手写 SVG/CSS（热力图、流线趋势、treemap），避免重型依赖。

## 状态必须齐全

每个视图都要有：加载（骨架或轻量 spinner）、空态（说明原因+下一步）、错误态（可读原因+重试）、降级提示（数据来源回退时）。禁止白屏与裸异常。

## 交互

- 编辑即保存（app-only 工具），保存后轻量提示；危险操作二次确认。
- 密钥输入框：已保存时仅显示"已保存"徽标，不回显明文；提供"清除"。
- 连通性/刷新按钮显示进行中与耗时；轮询在页面隐藏时暂停。
- 下拉/选择使用自绘 `CustomSelect`（原生 select 在 iframe 暗色下观感不稳）。
- 窄栏顶部放紧凑状态条（核心指标一眼可见），详情下钻。

## 多语言

`i18n/messages.ts` 三语 `en / zh-CN / zh-TW`，语言来源优先级：用户设置 > 宿主 `locale` > 环境变量 > `en`；服务端入口标题同样本地化，语言变化时 `notifyToolsListChanged`。数字/日期用 `Intl` 按 locale 格式化。

## 文案

简体中文为主，简短、动词开头；单位与数字之间不加多余空格规则保持一致；错误文案说明"发生了什么 + 怎么办"。

## Logo

128×128 svg，线条风格，1.85 描边，圆角端点，`@media (prefers-color-scheme: dark)` 切换前景色，四周留约 10% 空白。
