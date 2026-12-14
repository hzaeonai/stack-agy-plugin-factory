<!-- stack-readme:masthead -->
<div align="center">

<h1>stack-agy-plugin-factory</h1>

<p><strong>让 Agent 按统一流程、工程结构和设计规范，从零做出带可视化面板、Hook 与测试的 Antigravity 插件。</strong></p>

<p><a href="#quick-start"><strong>快速开始</strong></a> &nbsp;·&nbsp; <a href="references/engineering.md"><strong>工程约定</strong></a></p>

<!-- stack-readme:metadata -->
<p>
  <a href="LICENSE"><img src="https://img.shields.io/badge/%E8%AE%B8%E5%8F%AF%E8%AF%81-MIT-eab308?style=flat-square" alt="许可证 · MIT"></a>
  <img src="https://img.shields.io/badge/Node.js-22%2B%20%C2%B7%20Python%203-3776ab?style=flat-square" alt="Node.js 22+ · Python 3">
</p>

<p><strong>简体中文</strong> &nbsp;·&nbsp; <a href="README.en.md" hreflang="en">English</a></p>

</div>
<!-- stack-readme:masthead:end -->

<!-- stack-readme:hero:start -->
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/stack-readme/hero-dark.svg">
    <img width="960" src="assets/stack-readme/hero.svg" alt="从插件想法经过流程、脚手架与验收清单，变成可运行的 Antigravity 插件。">
  </picture>
</p>
<!-- stack-readme:hero:end -->

## 使用示例

向 Agent 说：

> 用 stack-agy-plugin-factory 做一个插件：侧栏显示本周待办，并在会话结束时自动汇总。

Agent 会先确认面板形态、是否需要 Hook 与本地数据，生成仓库骨架，再实现并运行构建、测试和冒烟检查。新建和升级都可使用工厂内置的设计规范和面板样式，无需安装其他插件。

<a name="quick-start"></a>

## 快速开始

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/stack-readme/zh-CN-quick-start-dark.svg">
    <img width="916" src="assets/stack-readme/zh-CN-quick-start.svg" alt="对齐需求与选型 → 脚手架生成骨架 → 实现并按清单验收">
  </picture>
</p>

### 让 Agent 安装（推荐）

把下面这段话发给你的 Agent。

```text
请帮我安装这个项目：stack-agy-plugin-factory。
https://github.com/hzaeonai/stack-agy-plugin-factory
先核对安装说明和我当前的环境，保留已有配置。安装后验证是否可用，告诉我在哪里打开或怎么调用。
```

### 手动安装与使用

先把本仓库放进 Agent 的技能目录（Antigravity 为 `~/.agents/skills/`），再生成插件：

```bash
git clone https://github.com/hzaeonai/stack-agy-plugin-factory ~/.agents/skills/stack-agy-plugin-factory
python3 ~/.agents/skills/stack-agy-plugin-factory/scripts/scaffold.py my-plugin --dir ~/code --hook --skill
cd ~/code/my-plugin
npm --prefix web install
ego-browser skill
npm run verify
./install.sh
```

`install.sh` 会把插件软链接到 `~/.gemini/config/plugins/my-plugin`。在 Antigravity 中确认插件已启用并重启对应 MCP Server 后，即可在左侧栏或右侧辅助栏打开面板。需要 Node.js 22+ 与 Python 3。

**你会得到** · 可复用的面板组件、独立设置、亮暗主题、三语界面和可在 Antigravity 加载的单文件面板。本机 `npm run verify` 会构建并检查协议，并用 Ego Lite 验证布局和设置交互。项目自带 GitHub Actions 工作流，提交 `web/package-lock.json` 后由托管 runner 执行 `npm run verify:ci`。

## 使用指南

[工程约定](references/engineering.md) · [设计规范](references/design.md) · [验收清单](references/checklist.md)

<a name="license"></a>

## 许可证

[MIT](LICENSE)
