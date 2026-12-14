<!-- stack-readme:masthead -->
<div align="center">

<h1>stack-agy-plugin-factory</h1>

<p><strong>Lets an agent build Antigravity plugins with visual panels, hooks and tests from one consistent workflow, structure and design spec.</strong></p>

<p><a href="#quick-start"><strong>Quick start</strong></a> &nbsp;·&nbsp; <a href="references/engineering.md"><strong>Engineering conventions</strong></a></p>

<!-- stack-readme:metadata -->
<p>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-eab308?style=flat-square" alt="License · MIT"></a>
  <img src="https://img.shields.io/badge/Node.js-22%2B%20%C2%B7%20Python%203-3776ab?style=flat-square" alt="Node.js 22+ · Python 3">
</p>

<p><a href="README.md" hreflang="zh-CN">简体中文</a> &nbsp;·&nbsp; <strong>English</strong></p>

</div>
<!-- stack-readme:masthead:end -->

<!-- stack-readme:hero:start -->
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/stack-readme/en-hero-dark.svg">
    <img width="960" src="assets/stack-readme/en-hero.svg" alt="A plugin idea passes through the workflow, scaffold and checklist to become a working Antigravity plugin.">
  </picture>
</p>
<!-- stack-readme:hero:end -->

## Usage example

Tell your agent:

> Use stack-agy-plugin-factory to build a plugin: a side panel showing this week's todos, with an automatic summary when a session ends.

The agent confirms the panel type, hook and local-data needs, scaffolds the repo, then implements it and runs build, tests and a smoke check. The factory provides its own design spec and panel styles for new and existing projects. No other plugins need to be installed.

<a name="quick-start"></a>

## Quick start

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/stack-readme/en-quick-start-dark.svg">
    <img width="916" src="assets/stack-readme/en-quick-start.svg" alt="Align needs and pick a stack → Scaffold the skeleton → Implement and verify">
  </picture>
</p>

### Ask your agent to install it (recommended)

Send this to your agent:

```text
Please install this project: stack-agy-plugin-factory.
https://github.com/hzaeonai/stack-agy-plugin-factory
Check the installation instructions against my setup and preserve my existing settings. Verify it works and show me how to open or invoke it.
```

### Manual installation and usage

Clone the repository into your agent's skills directory (`~/.agents/skills/` for Antigravity), then generate a plugin.

```bash
git clone https://github.com/hzaeonai/stack-agy-plugin-factory ~/.agents/skills/stack-agy-plugin-factory
python3 ~/.agents/skills/stack-agy-plugin-factory/scripts/scaffold.py my-plugin --dir ~/code --hook --skill
cd ~/code/my-plugin
npm --prefix web install
ego-browser skill
npm run verify
./install.sh
```

`install.sh` symlinks the plugin into `~/.gemini/config/plugins/my-plugin`. Enable it in Antigravity and restart its MCP server to open the panel from the left sidebar or the right aux pane. Requires Node.js 22+ and Python 3.

**What you get** · Reusable panel components, a dedicated settings page, light and dark themes, and a single-file panel with three UI languages. Locally, `npm run verify` builds the panel, checks the protocol, and uses Ego Lite to verify the layout and settings interactions. Commit `web/package-lock.json` so the included GitHub Actions workflow can run `npm run verify:ci` on the hosted runner.

## Documentation

[Engineering conventions](references/engineering.md) · [Design spec](references/design.md) · [Acceptance checklist](references/checklist.md)

<a name="license"></a>

## License

[MIT](LICENSE)
