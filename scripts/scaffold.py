#!/usr/bin/env python3
"""Antigravity 插件脚手架（Node + React + Vite 单文件 MCP App）。

用法：python3 scaffold.py <插件名> --dir <父目录> [--short <MCP短名>] [--hook] [--skill] [--author NAME]
生成 <父目录>/<插件名>/ 完整仓库骨架；已存在则拒绝。
"""
import argparse
import os
import re
import stat
import sys
from pathlib import Path

F = {}  # 相对路径 -> 内容（占位符 __NAME__ __SHORT__ __ENVVAR__ __AUTHOR__ __TITLE__）

F["plugin/plugin.json"] = """{
  "name": "__NAME__",
  "displayName": "__TITLE__",
  "version": "0.1.0",
  "description": "TODO：一两句话说明插件做什么、给谁用。",
  "logo": "assets/logo.svg",
  "author": { "name": "__AUTHOR__" },
  "suggestedPrompts": [
    "打开 __TITLE__ 面板",
    "TODO：第二条示例提示",
    "TODO：第三条示例提示"
  ]
}
"""

F["plugin/mcp_config.json"] = """{
  "mcpServers": {
    "__SHORT__": {
      "command": "bash",
      "args": [
        "${PLUGIN_ROOT}/bin/run-node.sh",
        "${PLUGIN_ROOT}/server/index.mjs",
        "--data-dir=${PLUGIN_DATA}"
      ]
    }
  }
}
"""

F["plugin/bin/run-node.sh"] = """#!/usr/bin/env bash
set -euo pipefail

find_node() {
  local c
  for c in /opt/homebrew/bin/node /usr/local/bin/node; do
    [ -x "$c" ] && { printf '%s\\n' "$c"; return 0; }
  done
  if command -v node >/dev/null 2>&1; then command -v node; return 0; fi
  for c in "${HOME}/.volta/bin" "${HOME}/.fnm/aliases/default/bin" "${HOME}/.local/share/fnm/aliases/default/bin"; do
    [ -x "${c}/node" ] && { printf '%s\\n' "${c}/node"; return 0; }
  done
  if [ -d "${HOME}/.nvm/versions/node" ]; then
    local latest
    latest="$(ls -1d "${HOME}/.nvm/versions/node"/v*/bin/node 2>/dev/null | sort -V | tail -n 1 || true)"
    [ -n "$latest" ] && [ -x "$latest" ] && { printf '%s\\n' "$latest"; return 0; }
  fi
  return 1
}

NODE_BIN="$(find_node || true)"
if [ -z "$NODE_BIN" ]; then
  echo "__NAME__: 未找到 node 可执行文件（需要 Node 22+）" >&2
  exit 127
fi
exec "$NODE_BIN" "$@"
"""

F["plugin/server/store.mjs"] = """import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

export const PLUGIN_NAME = '__NAME__';
export const DEFAULT_SETTINGS = { version: 1, language: 'auto' };

export function resolveDataDir(cliDir) {
  const raw = String(cliDir || process.env.PLUGIN_DATA || '').trim();
  if (raw) return raw;
  return path.join(os.homedir(), '.gemini', 'config', 'plugin-data', PLUGIN_NAME);
}

function atomicWrite(file, text, mode = 0o600) {
  fs.mkdirSync(path.dirname(file), { recursive: true });
  const tmp = `${file}.tmp.${process.pid}`;
  fs.writeFileSync(tmp, text, { mode });
  fs.renameSync(tmp, file);
}

export function createStore(dataDir) {
  const settingsFile = path.join(dataDir, 'settings.json');
  return {
    dataDir,
    loadSettings() {
      try {
        const parsed = JSON.parse(fs.readFileSync(settingsFile, 'utf8'));
        return { ...DEFAULT_SETTINGS, ...parsed };
      } catch {
        return { ...DEFAULT_SETTINGS };
      }
    },
    saveSettings(patch = {}) {
      const next = { ...this.loadSettings(), ...patch, version: DEFAULT_SETTINGS.version };
      atomicWrite(settingsFile, JSON.stringify(next, null, 2));
      return next;
    }
  };
}
"""

F["plugin/server/index.mjs"] = """import fs from 'node:fs';
import path from 'node:path';
import readline from 'node:readline';
import { fileURLToPath } from 'node:url';
import { createStore, resolveDataDir } from './store.mjs';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const DEFAULT_HTML_PATH = path.resolve(__dirname, '..', 'dist', 'app.html');

export const APP_RESOURCE_URI = 'ui://__NAME__/app.html';
export const APP_MIME_TYPE = 'text/html;profile=mcp-app';
export const SERVER_INFO = { name: '__NAME__', version: '0.1.0' };

export function readAppHtml() {
  const override = String(process.env.__ENVVAR___HTML || '').trim();
  const target = override ? path.resolve(override) : DEFAULT_HTML_PATH;
  if (!fs.existsSync(target)) {
    return '<!doctype html><html><body style="font-family:system-ui;padding:24px"><h3>__NAME__ 前端尚未构建</h3><p>请在项目根目录执行 npm run build。</p></body></html>';
  }
  return fs.readFileSync(target, 'utf8');
}

export function getServerCapabilities() {
  return { tools: { listChanged: true }, resources: {} };
}

export function getResourcesList() {
  return [{
    uri: APP_RESOURCE_URI,
    name: '__NAME__ UI',
    description: '__TITLE__ 交互界面',
    mimeType: APP_MIME_TYPE,
    _meta: { ui: { prefersBorder: false } }
  }];
}

const APP_ONLY = { ui: { visibility: ['app'] } };

export function getToolsList() {
  return [
    {
      name: 'open___SHORTSNAKE__',
      title: '__TITLE__',
      description: '打开 __TITLE__ 面板。',
      inputSchema: { type: 'object', properties: { tab: { type: 'string', description: '可选默认页签' } } },
      _meta: {
        ui: { resourceUri: APP_RESOURCE_URI },
        'ui/resourceUri': APP_RESOURCE_URI,
        'com.google.antigravity/ui': {
          entrypoints: [
            { type: 'global', title: '__TITLE__' },
            { type: 'aux_pane', title: '__TITLE__' }
          ]
        }
      }
    },
    {
      name: 'app_get_state',
      title: '读取面板状态',
      description: '仅供 UI 调用：读取设置与数据快照。',
      inputSchema: { type: 'object', properties: {} },
      _meta: APP_ONLY
    },
    {
      name: 'app_save_settings',
      title: '保存设置',
      description: '仅供 UI 调用：保存设置（编辑即保存）。',
      inputSchema: { type: 'object', properties: { settings: { type: 'object' } } },
      _meta: APP_ONLY
    }
  ];
}

export async function handleToolCall(name, args = {}, ctx = {}) {
  const store = ctx.store;
  if (name === 'open___SHORTSNAKE__') {
    const tab = typeof args?.tab === 'string' && args.tab.trim() ? args.tab.trim() : 'home';
    return {
      content: [{ type: 'text', text: '已打开 __TITLE__ 面板。' }],
      structuredContent: { initialView: 'dashboard', initialTab: tab, generatedAtMs: Date.now() }
    };
  }
  if (name === 'app_get_state') {
    return {
      content: [{ type: 'text', text: '已加载状态' }],
      structuredContent: { settings: store.loadSettings(), generatedAtMs: Date.now() }
    };
  }
  if (name === 'app_save_settings') {
    const settings = store.saveSettings(args?.settings || {});
    return { content: [{ type: 'text', text: '设置已保存' }], structuredContent: { ok: true, settings } };
  }
  return { isError: true, content: [{ type: 'text', text: `未知工具：${name}` }] };
}

export async function handleRequest(msg, ctx) {
  switch (msg.method) {
    case 'initialize':
      return {
        protocolVersion: msg.params?.protocolVersion || '2025-06-18',
        capabilities: getServerCapabilities(),
        serverInfo: SERVER_INFO
      };
    case 'ping': return {};
    case 'tools/list': return { tools: getToolsList() };
    case 'tools/call': {
      try {
        return await handleToolCall(msg.params?.name, msg.params?.arguments || {}, ctx);
      } catch (err) {
        return { isError: true, content: [{ type: 'text', text: `执行失败：${err?.message || err}` }] };
      }
    }
    case 'resources/list': return { resources: getResourcesList() };
    case 'resources/read':
      if (msg.params?.uri !== APP_RESOURCE_URI) throw Object.assign(new Error('未知资源'), { code: -32002 });
      return {
        contents: [{
          uri: APP_RESOURCE_URI,
          mimeType: APP_MIME_TYPE,
          text: readAppHtml(),
          _meta: { ui: { prefersBorder: false } }
        }]
      };
    default:
      throw Object.assign(new Error(`方法不存在：${msg.method}`), { code: -32601 });
  }
}

export function main(argv = process.argv.slice(2)) {
  const arg = argv.find((a) => a.startsWith('--data-dir='));
  const store = createStore(resolveDataDir(arg ? arg.slice('--data-dir='.length) : ''));
  const ctx = { store };
  const send = (obj) => process.stdout.write(`${JSON.stringify(obj)}\\n`);
  const rl = readline.createInterface({ input: process.stdin });
  rl.on('line', async (line) => {
    if (!line.trim()) return;
    let msg;
    try { msg = JSON.parse(line); } catch { return; }
    if (msg.id === undefined || msg.id === null) return; // 通知无需响应
    try {
      send({ jsonrpc: '2.0', id: msg.id, result: await handleRequest(msg, ctx) });
    } catch (err) {
      send({ jsonrpc: '2.0', id: msg.id, error: { code: err.code || -32603, message: String(err.message || err) } });
    }
  });
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) main();
"""

F["plugin/hooks/hook.mjs"] = """// Hook 约定：读取 stdin JSON（带超时/大小上限）；任何异常静默退出 0，绝不阻塞主流程。
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const dataDir = String(process.env.PLUGIN_DATA || '').trim()
  || path.join(os.homedir(), '.gemini', 'config', 'plugin-data', '__NAME__');

function readStdin() {
  return new Promise((resolve) => {
    let data = '';
    let done = false;
    const finish = () => { if (!done) { done = true; resolve(data); } };
    process.stdin.setEncoding('utf8');
    process.stdin.on('data', (c) => { data += c; if (data.length > 512 * 1024) finish(); });
    process.stdin.on('end', finish);
    process.stdin.on('error', finish);
    setTimeout(finish, 800).unref();
  });
}

try {
  const raw = await readStdin();
  if (raw.trim()) {
    const payload = JSON.parse(raw);
    // TODO：按 payload.conversationId / modelName / hookEventName 处理；注意去重节流。
    fs.mkdirSync(dataDir, { recursive: true });
    fs.writeFileSync(path.join(dataDir, 'last_hook.json'), JSON.stringify({
      conversationId: payload?.conversationId || '',
      hookEventName: payload?.hookEventName || '',
      updatedAtMs: Date.now()
    }));
  }
} catch {
  // 静默
}
process.exit(0);
"""

F["plugin/hooks.json"] = """{
  "__NAME__": {
    "Stop": [
      { "type": "command", "command": "bash ./bin/run-node.sh ./hooks/hook.mjs", "timeout": 3 }
    ]
  }
}
"""

F["plugin/skills/__NAME__/SKILL.md"] = """---
name: __NAME__
description: TODO：写清触发场景（用户会怎么说）与能力边界。
---

# __TITLE__

TODO：对话内工作流。需要面板时调用 `open___SHORTSNAKE__` 工具。
"""

F["plugin/assets/logo.svg"] = """<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 24 24" fill="none">
  <style>
    .fg { stroke: #18181B; }
    .track { stroke: #18181B; stroke-opacity: .22; }
    @media (prefers-color-scheme: dark) { .fg { stroke: #F4F4F5; } .track { stroke: #F4F4F5; stroke-opacity: .26; } }
  </style>
  <circle class="track" cx="12" cy="12" r="9.75" stroke-width="1.85" />
  <path class="fg" d="M 12 2.25 A 9.75 9.75 0 0 1 21.75 12" stroke-width="1.85" stroke-linecap="round" />
  <line class="fg" x1="8" y1="12" x2="16" y2="12" stroke-width="1.85" stroke-linecap="round" />
</svg>
"""

F["web/package.json"] = """{
  "name": "__NAME__-web",
  "version": "0.1.0",
  "private": true,
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build && mv ../plugin/dist/index.html ../plugin/dist/app.html"
  },
  "dependencies": {
    "@modelcontextprotocol/ext-apps": "^1.0.1",
    "lucide-react": "^0.475.0",
    "react": "^19.0.0",
    "react-dom": "^19.0.0"
  },
  "devDependencies": {
    "@types/react": "^19.0.8",
    "@types/react-dom": "^19.0.3",
    "@vitejs/plugin-react": "^4.3.4",
    "typescript": "^5.7.3",
    "vite": "^6.1.0",
    "vite-plugin-singlefile": "^2.0.3"
  }
}
"""

F["web/vite.config.ts"] = """import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import { viteSingleFile } from 'vite-plugin-singlefile';

const __dirname = path.dirname(fileURLToPath(import.meta.url));

export default defineConfig({
  plugins: [react(), viteSingleFile()],
  build: {
    outDir: path.resolve(__dirname, '../plugin/dist'),
    emptyOutDir: true,
    assetsInlineLimit: 100_000_000,
    rollupOptions: {
      input: path.resolve(__dirname, 'index.html'),
      output: { entryFileNames: 'app.js' }
    }
  }
});
"""

F["web/tsconfig.json"] = """{
  "compilerOptions": {
    "target": "ES2022",
    "lib": ["ES2022", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "moduleResolution": "bundler",
    "jsx": "react-jsx",
    "strict": true,
    "skipLibCheck": true,
    "noEmit": true
  },
  "include": ["src"]
}
"""

F["web/index.html"] = """<!doctype html>
<html lang="zh-CN">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>__TITLE__</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
"""

F["web/src/main.tsx"] = """import React from 'react';
import { createRoot } from 'react-dom/client';
import { App as McpApp, applyDocumentTheme, applyHostStyleVariables } from '@modelcontextprotocol/ext-apps';
import { UI } from './App';
import './styles/global.css';

const app = new McpApp({ name: '__NAME__', version: '0.1.0' }, {});
const root = createRoot(document.getElementById('root')!);

function applyHost() {
  const ctx = app.getHostContext();
  if (ctx?.theme) applyDocumentTheme(ctx.theme);
  if (ctx?.styles?.variables) applyHostStyleVariables(ctx.styles.variables);
}

let latest: Record<string, unknown> = {};
const render = () => root.render(<UI app={app} initial={latest} />);

// 先注册处理器，再 connect，避免漏通知
app.ontoolresult = (result) => { latest = (result.structuredContent as Record<string, unknown>) || {}; render(); };
app.onhostcontextchanged = () => applyHost();

app.connect().then(() => { applyHost(); render(); }).catch((e) => {
  root.render(<pre style={{ padding: 16 }}>连接宿主失败：{String(e)}</pre>);
});
"""

F["web/src/App.tsx"] = """import { useCallback, useEffect, useState } from 'react';
import type { App } from '@modelcontextprotocol/ext-apps';
import { RefreshCw } from 'lucide-react';

type Props = { app: App; initial: Record<string, unknown> };
type State = { loading: boolean; error: string; data: Record<string, unknown> | null };

export function UI({ app, initial }: Props) {
  const [s, setS] = useState<State>({ loading: true, error: '', data: null });

  const load = useCallback(async () => {
    setS((p) => ({ ...p, loading: true, error: '' }));
    try {
      const r = await app.callServerTool({ name: 'app_get_state', arguments: {} });
      setS({ loading: false, error: '', data: (r.structuredContent as Record<string, unknown>) || {} });
    } catch (e) {
      setS({ loading: false, error: String((e as Error)?.message || e), data: null });
    }
  }, [app]);

  useEffect(() => { void load(); }, [load, initial]);

  return (
    <main className="page">
      <header className="bar">
        <h1>__TITLE__</h1>
        <button className="btn" onClick={() => void load()} disabled={s.loading}>
          <RefreshCw size={14} /> 刷新
        </button>
      </header>
      {s.loading && <div className="card muted">加载中…</div>}
      {s.error && <div className="card danger">加载失败：{s.error}<button className="btn" onClick={() => void load()}>重试</button></div>}
      {!s.loading && !s.error && !s.data && <div className="card muted">暂无数据</div>}
      {s.data && <div className="card"><pre>{JSON.stringify(s.data, null, 2)}</pre></div>}
    </main>
  );
}
"""

F["web/src/styles/global.css"] = """:root {
  --bg-page: var(--color-background-primary, #f5f6fa);
  --bg-card: var(--color-background-secondary, #ffffff);
  --bg-subtle: var(--color-background-tertiary, #f2f4f8);
  --text-main: var(--color-text-primary, #0f172a);
  --text-muted: var(--color-text-secondary, #525e70);
  --text-faint: var(--color-text-tertiary, #94a3b8);
  --border-color: var(--color-border-primary, rgba(15, 23, 42, 0.08));
  --shadow-card: 0 1px 2px rgba(15, 23, 42, 0.04), 0 8px 24px rgba(15, 23, 42, 0.03);
  --accent: #6d28d9;
  --accent-soft: rgba(109, 40, 217, 0.1);
  --ok: #10b981;
  --warn: #f59e0b;
  --danger: #ef4444;
  --danger-soft: rgba(239, 68, 68, 0.12);
  --radius-lg: 16px;
  --radius-md: 11px;
  --ease: cubic-bezier(0.22, 1, 0.36, 1);
}
[data-theme="dark"] {
  --bg-page: var(--color-background-primary, #101217);
  --bg-card: var(--color-background-secondary, #171a21);
  --bg-subtle: var(--color-background-tertiary, #20242e);
  --text-main: var(--color-text-primary, #f1f5f9);
  --text-muted: var(--color-text-secondary, #9aa4b4);
  --text-faint: var(--color-text-tertiary, #64748b);
  --border-color: var(--color-border-primary, rgba(255, 255, 255, 0.08));
  --shadow-card: 0 1px 2px rgba(0, 0, 0, 0.25), 0 10px 28px rgba(0, 0, 0, 0.22);
  --accent: #a78bfa;
  --accent-soft: rgba(167, 139, 250, 0.16);
}
* { box-sizing: border-box; }
html, body { margin: 0; background: var(--bg-page); color: var(--text-main);
  font-family: var(--font-sans, -apple-system, BlinkMacSystemFont, "SF Pro Text", "Segoe UI", Roboto, sans-serif);
  font-size: 13px; font-variant-numeric: tabular-nums; }
.page { padding: 16px; display: grid; gap: 12px; }
.bar { display: flex; align-items: center; justify-content: space-between; }
.bar h1 { margin: 0; font-size: 16px; }
.card { background: var(--bg-card); border: 1px solid var(--border-color); border-radius: var(--radius-lg);
  box-shadow: var(--shadow-card); padding: 14px; }
.card pre { margin: 0; white-space: pre-wrap; word-break: break-all; }
.muted { color: var(--text-muted); }
.danger { background: var(--danger-soft); color: var(--danger); display: flex; gap: 8px; align-items: center; }
.btn { display: inline-flex; gap: 6px; align-items: center; border: 1px solid var(--border-color);
  background: var(--bg-subtle); color: var(--text-main); border-radius: var(--radius-md); padding: 6px 10px;
  cursor: pointer; transition: all 0.2s var(--ease); }
.btn:hover:not(:disabled) { background: var(--accent-soft); color: var(--accent); }
.btn:disabled { opacity: 0.6; cursor: default; }
"""

F["tests/mcp-server.test.mjs"] = """import test from 'node:test';
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import os from 'node:os';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');

function rpc(requests) {
  const dataDir = fs.mkdtempSync(path.join(os.tmpdir(), '__NAME__-'));
  return new Promise((resolve, reject) => {
    const child = spawn(process.execPath, [path.join(root, 'plugin/server/index.mjs'), `--data-dir=${dataDir}`]);
    const out = [];
    let buf = '';
    const timer = setTimeout(() => { child.kill(); reject(new Error('timeout')); }, 8000);
    child.stdout.setEncoding('utf8');
    child.stdout.on('data', (c) => {
      buf += c;
      const lines = buf.split('\\n');
      buf = lines.pop() || '';
      for (const l of lines) if (l.trim()) out.push(JSON.parse(l));
      if (out.length >= requests.length) { clearTimeout(timer); child.kill(); resolve(out.sort((x, y) => x.id - y.id)); }
    });
    for (const r of requests) child.stdin.write(`${JSON.stringify({ jsonrpc: '2.0', ...r })}\\n`);
  });
}

test('tools/list 暴露入口与 app-only 工具', async () => {
  const [res] = await rpc([{ id: 1, method: 'tools/list' }]);
  const tools = res.result.tools;
  const open = tools.find((t) => t.name.startsWith('open_'));
  assert.ok(open._meta.ui.resourceUri.startsWith('ui://'));
  assert.ok(open._meta['com.google.antigravity/ui'].entrypoints.length >= 1);
  for (const t of tools.filter((x) => x.name.startsWith('app_'))) {
    assert.deepEqual(t._meta.ui.visibility, ['app']);
  }
});

test('入口工具无参返回默认视图；resources/read MIME 正确', async () => {
  const [call, read] = await rpc([
    { id: 1, method: 'tools/call', params: { name: 'open___SHORTSNAKE__', arguments: {} } },
    { id: 2, method: 'resources/read', params: { uri: 'ui://__NAME__/app.html' } }
  ]);
  assert.equal(call.result.structuredContent.initialView, 'dashboard');
  assert.equal(read.result.contents[0].mimeType, 'text/html;profile=mcp-app');
  assert.ok(read.result.contents[0].text.length > 0);
});
"""

F["tests/smoke-local.mjs"] = """// 对真实本机数据的只读冒烟：确认 server 能启动并响应 tools/list。
import { spawn } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const child = spawn('bash', [path.join(root, 'plugin/bin/run-node.sh'), path.join(root, 'plugin/server/index.mjs')]);
child.stdout.setEncoding('utf8');
child.stdout.once('data', (d) => {
  const ok = JSON.parse(d.split('\\n')[0]).result.tools.length > 0;
  console.log(ok ? 'smoke OK' : 'smoke FAIL');
  child.kill();
  process.exit(ok ? 0 : 1);
});
child.stdin.write(`${JSON.stringify({ jsonrpc: '2.0', id: 1, method: 'tools/list' })}\\n`);
setTimeout(() => { console.error('smoke timeout'); child.kill(); process.exit(1); }, 8000);
"""

F["install.sh"] = """#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "$0")" && pwd)"
PLUGIN_SRC="${REPO_DIR}/plugin"
TARGET_DIR="${HOME}/.gemini/config/plugins"
TARGET_LINK="${TARGET_DIR}/__NAME__"

if [ ! -f "${PLUGIN_SRC}/dist/app.html" ]; then
  echo "未找到 ${PLUGIN_SRC}/dist/app.html，请先运行 npm run build" >&2
  exit 1
fi

mkdir -p "${TARGET_DIR}"
if [ -L "${TARGET_LINK}" ]; then
  rm "${TARGET_LINK}"
elif [ -e "${TARGET_LINK}" ]; then
  echo "目标已存在且非软链接，请先手动处理：${TARGET_LINK}" >&2
  exit 1
fi

ln -s "${PLUGIN_SRC}" "${TARGET_LINK}"
echo "已挂载插件软链接：${TARGET_LINK} -> ${PLUGIN_SRC}"
bash "${TARGET_LINK}/bin/run-node.sh" -v
echo "启动器自检通过。请在 Antigravity 中确认插件已启用，并重启对应 MCP Server。"
"""

F["package.json"] = """{
  "name": "__NAME__",
  "version": "0.1.0",
  "private": true,
  "license": "MIT",
  "type": "module",
  "scripts": {
    "build:web": "npm --prefix web run build",
    "build": "npm run build:web",
    "test": "node --test tests/*.test.mjs",
    "smoke": "node tests/smoke-local.mjs"
  }
}
"""

F[".gitignore"] = """node_modules/
web/node_modules/
web/dist/
.DS_Store
*.log
.tmp.*
plugin/dist/*.tmp
"""

F["README.md"] = """# __NAME__

TODO：一句话价值主张。建议补充：安装步骤、入口位置、截图、隐私说明、许可证。

## 快速开始

```bash
npm --prefix web install
npm run build
npm test
./install.sh
```
"""


def snake(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("--dir", required=True)
    ap.add_argument("--short", help="MCP server 短名，默认取插件名最后一段（按 - 分隔）")
    ap.add_argument("--hook", action="store_true")
    ap.add_argument("--skill", action="store_true")
    ap.add_argument("--author", default=os.environ.get("USER", "your-name"))
    a = ap.parse_args()

    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", a.name):
        print("插件名需为小写 kebab-case", file=sys.stderr)
        return 2
    short = a.short or a.name.split("-")[-1]
    repl = {
        "__NAME__": a.name,
        "__SHORTSNAKE__": snake(short),
        "__SHORT__": short,
        "__ENVVAR__": snake(a.name).upper(),
        "__AUTHOR__": a.author,
        "__TITLE__": a.name,
    }
    dest = Path(a.dir).expanduser() / a.name
    if dest.exists():
        print(f"目标已存在：{dest}", file=sys.stderr)
        return 1

    for rel, content in F.items():
        if rel == "plugin/hooks/hook.mjs" or rel == "plugin/hooks.json":
            if not a.hook:
                continue
        if rel.startswith("plugin/skills/") and not a.skill:
            continue
        for k in sorted(repl, key=len, reverse=True):
            rel = rel.replace(k, repl[k])
            content = content.replace(k, repl[k])
        p = dest / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
        if rel.endswith(".sh"):
            p.chmod(p.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

    print(f"已生成：{dest}")
    print("下一步：cd 进入后执行 npm --prefix web install && npm run build && npm test，再 ./install.sh")
    print("同时核对：plugin.json 的 TODO、MCP/server 名冲突、references/checklist.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
