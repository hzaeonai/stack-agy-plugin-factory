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
      inputSchema: { type: 'object', properties: { tab: { type: 'string', enum: ['home', 'settings'] } } },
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
      inputSchema: {
        type: 'object',
        properties: {
          settings: {
            type: 'object',
            properties: { language: { type: 'string', enum: ['auto', 'en', 'zh-CN', 'zh-TW'] } }
          }
        }
      },
      _meta: APP_ONLY
    }
  ];
}

export async function handleToolCall(name, args = {}, ctx = {}) {
  const store = ctx.store;
  if (name === 'open___SHORTSNAKE__') {
    const tab = args?.tab === 'settings' ? 'settings' : 'home';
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
    const language = args?.settings?.language;
    if (language !== undefined && !['auto', 'en', 'zh-CN', 'zh-TW'].includes(language)) {
      return { isError: true, content: [{ type: 'text', text: 'Unsupported language.' }] };
    }
    const settings = store.saveSettings(language === undefined ? {} : { language });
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
    "ui:install:ci": "playwright install --only-shell chromium",
    "test:ui": "node ui-tests/ego.mjs",
    "test:ui:ci": "playwright test",
    "typecheck": "tsc --noEmit -p .",
    "build": "npm run typecheck && vite build && mv ../plugin/dist/index.html ../plugin/dist/app.html"
  },
  "dependencies": {
    "@modelcontextprotocol/ext-apps": "^1.0.1",
    "lucide-react": "^0.475.0",
    "react": "^19.0.0",
    "react-dom": "^19.0.0"
  },
  "devDependencies": {
    "@playwright/test": "1.66.0",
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

F["web/src/i18n.ts"] = """const messages = {
  en: {
    refresh: 'Refresh', refreshing: 'Refreshing…', settings: 'Settings', back: 'Back to overview',
    status: 'Panel status', updated: 'Last refreshed', empty: 'No status is available yet.',
    loading: 'Loading…', loadError: 'Could not load the panel.', retry: 'Retry',
    language: 'Language', auto: 'Follow Antigravity', languageHelp: 'Changes are saved automatically.',
    saving: 'Saving…', saved: 'Language saved.', saveError: 'Could not save the language.',
    connecting: 'Connecting to Antigravity…', connectError: 'Could not connect to Antigravity. Reopen the panel and try again.'
  },
  'zh-CN': {
    refresh: '刷新', refreshing: '刷新中…', settings: '设置', back: '返回概览',
    status: '面板状态', updated: '最近刷新', empty: '暂无状态。',
    loading: '加载中…', loadError: '读取面板失败。', retry: '重试',
    language: '界面语言', auto: '跟随 Antigravity', languageHelp: '更改后自动保存。',
    saving: '保存中…', saved: '语言已保存。', saveError: '语言保存失败。',
    connecting: '正在连接 Antigravity…', connectError: '连接 Antigravity 失败，请重新打开面板。'
  },
  'zh-TW': {
    refresh: '重新整理', refreshing: '重新整理中…', settings: '設定', back: '返回總覽',
    status: '面板狀態', updated: '最近重新整理', empty: '目前沒有狀態。',
    loading: '載入中…', loadError: '讀取面板失敗。', retry: '重試',
    language: '介面語言', auto: '跟隨 Antigravity', languageHelp: '變更後自動儲存。',
    saving: '儲存中…', saved: '語言已儲存。', saveError: '語言儲存失敗。',
    connecting: '正在連線至 Antigravity…', connectError: '無法連線至 Antigravity，請重新開啟面板。'
  }
};

type Locale = keyof typeof messages;
export type Language = Locale | 'auto';
export const languages: Language[] = ['auto', 'en', 'zh-CN', 'zh-TW'];
export const languageLabels = { en: 'English', 'zh-CN': '简体中文', 'zh-TW': '繁體中文' };

export function resolveLocale(setting: Language | undefined, hostLocale?: string): Locale {
  if (setting && setting !== 'auto' && languages.includes(setting)) return setting;
  const tag = (hostLocale || navigator.language).trim().toLowerCase();
  if (/^zh-(hant|tw|hk|mo)(-|$)/.test(tag)) return 'zh-TW';
  return /^zh(-|$)/.test(tag) ? 'zh-CN' : 'en';
}

export function strings(locale: Locale) {
  return messages[locale];
}
"""

F["web/src/main.tsx"] = """import { createRoot } from 'react-dom/client';
import { App as McpApp, applyDocumentTheme, applyHostStyleVariables } from '@modelcontextprotocol/ext-apps';
import { UI } from './App';
import { PanelCard, PanelShell } from './ui/Panel';
import type { PageRequest } from './ui/usePanelNavigation';
import { resolveLocale, strings } from './i18n';
import './styles/global.css';

const app = new McpApp({ name: '__NAME__', version: '0.1.0' }, {});
const root = createRoot(document.getElementById('root')!);
const systemTheme = window.matchMedia('(prefers-color-scheme: dark)');
let connected = false;
let requestedPage: PageRequest | undefined;

function applyHost() {
  const ctx = app.getHostContext();
  applyDocumentTheme(ctx?.theme ?? (systemTheme.matches ? 'dark' : 'light'));
  if (ctx?.styles?.variables) applyHostStyleVariables(ctx.styles.variables);
}

function render() {
  if (!connected) return;
  const ctx = app.getHostContext();
  // Antigravity supplies containerDimensions for conversation-inline apps.
  const hostedPane = app.getHostVersion()?.name === 'Antigravity' && ctx?.containerDimensions === undefined;
  root.render(<UI app={app} hostedPane={hostedPane} hostLocale={ctx?.locale} requestedPage={requestedPage} />);
}

function requestPage(value: unknown) {
  if (value !== 'home' && value !== 'settings') return;
  requestedPage = { page: value };
  render();
}

const initialLocale = resolveLocale('auto');
const t = strings(initialLocale);
document.documentElement.lang = initialLocale;
systemTheme.addEventListener('change', applyHost);
applyHost();
root.render(<PanelShell><PanelCard className="muted" role="status">{t.connecting}</PanelCard></PanelShell>);

// Register notifications before connecting.
app.ontoolinput = ({ arguments: args }) => requestPage(args?.tab);
app.ontoolresult = (result) => requestPage(result.structuredContent?.initialTab);
app.onhostcontextchanged = () => { applyHost(); render(); };

app.connect().then(() => {
  connected = true;
  applyHost();
  render();
}).catch(() => {
  root.render(<PanelShell><PanelCard className="danger" role="alert">{t.connectError}</PanelCard></PanelShell>);
});
"""

F["web/src/ui/Panel.tsx"] = """import type { ComponentPropsWithRef, ReactNode } from 'react';
import type { LucideIcon } from 'lucide-react';

type SectionProps = ComponentPropsWithRef<'section'>;
type ActionProps = ComponentPropsWithRef<'button'> & { icon?: LucideIcon };

export function PanelShell({ className = '', ...props }: ComponentPropsWithRef<'main'>) {
  return <main className={`app-shell ${className}`.trim()} {...props} />;
}

export function PanelHeader({ heading, actions }: { heading?: ReactNode; actions?: ReactNode }) {
  return (
    <header className="top-header">
      {heading}
      {actions && <div className="header-actions">{actions}</div>}
    </header>
  );
}

export function PanelCard({ className = '', ...props }: SectionProps) {
  return <section className={`card ${className}`.trim()} {...props} />;
}

export function PanelAction({ icon: Icon, className = '', children, ...props }: ActionProps) {
  return (
    <button type="button" className={`btn subtle ${className}`.trim()} {...props}>
      {Icon && <Icon size={13} aria-hidden="true" />}{children}
    </button>
  );
}
"""

F["web/src/ui/usePanelNavigation.ts"] = """import { useCallback, useEffect, useLayoutEffect, useRef, useState } from 'react';

type Page = 'home' | 'settings';
export type PageRequest = { page: Page };

export function usePanelNavigation(requestedPage?: PageRequest) {
  const [page, setPage] = useState<Page>(requestedPage?.page ?? 'home');
  const settingsTrigger = useRef<HTMLButtonElement>(null);
  const settingsHeading = useRef<HTMLHeadingElement>(null);
  const previousPage = useRef<Page>('home');
  const overviewScroll = useRef(0);

  const openPage = useCallback((next: Page) => {
    if (next === 'settings' && previousPage.current === 'home') overviewScroll.current = window.scrollY;
    setPage(next);
  }, []);

  useEffect(() => {
    if (requestedPage) openPage(requestedPage.page);
  }, [requestedPage, openPage]);

  useLayoutEffect(() => {
    if (previousPage.current === page) return;
    previousPage.current = page;
    if (page === 'settings') {
      window.scrollTo(0, 0);
      settingsHeading.current?.focus({ preventScroll: true });
    } else {
      window.scrollTo(0, overviewScroll.current);
      settingsTrigger.current?.focus({ preventScroll: true });
    }
  }, [page]);

  return { page, openPage, settingsTrigger, settingsHeading };
}
"""

F["web/src/App.tsx"] = """import { useCallback, useEffect, useState } from 'react';
import type { App } from '@modelcontextprotocol/ext-apps';
import { ChevronLeft, RefreshCw, Settings } from 'lucide-react';
import { languageLabels, languages, resolveLocale, strings, type Language } from './i18n';
import { PanelAction, PanelCard, PanelHeader, PanelShell } from './ui/Panel';
import { usePanelNavigation, type PageRequest } from './ui/usePanelNavigation';

type Props = { app: App; hostedPane: boolean; hostLocale?: string; requestedPage?: PageRequest };
type Snapshot = { settings: { language: Language }; generatedAtMs: number };
type LoadState = { loading: boolean; error: boolean; data: Snapshot | null };
type SaveState = 'idle' | 'pending' | 'saved' | 'error';

function readLanguage(value: unknown): Language {
  return languages.find((language) => language === value) ?? 'auto';
}

export function UI({ app, hostedPane, hostLocale, requestedPage }: Props) {
  const { page, openPage, settingsTrigger, settingsHeading } = usePanelNavigation(requestedPage);
  const [state, setState] = useState<LoadState>({ loading: true, error: false, data: null });
  const [saveState, setSaveState] = useState<SaveState>('idle');
  const language = readLanguage(state.data?.settings?.language);
  const locale = resolveLocale(language, hostLocale);
  const t = strings(locale);

  useEffect(() => { document.documentElement.lang = locale; }, [locale]);

  const load = useCallback(async () => {
    setState((current) => ({ ...current, loading: true, error: false }));
    try {
      const result = await app.callServerTool({ name: 'app_get_state', arguments: {} });
      if (result.isError) throw new Error('app_get_state failed');
      const data = (result.structuredContent as Snapshot | undefined) ?? null;
      setState({ loading: false, error: false, data });
    } catch {
      setState((current) => ({ ...current, loading: false, error: true }));
    }
  }, [app]);

  useEffect(() => { void load(); }, [load]);

  async function saveLanguage(next: Language) {
    setSaveState('pending');
    try {
      const result = await app.callServerTool({ name: 'app_save_settings', arguments: { settings: { language: next } } });
      if (result.isError || !result.structuredContent?.settings) throw new Error('app_save_settings failed');
      const settings = result.structuredContent.settings as Snapshot['settings'];
      setState((current) => ({ ...current, data: current.data && { ...current.data, settings } }));
      setSaveState('saved');
    } catch {
      setSaveState('error');
    }
  }

  const loadError = state.error && (
    <div className="status-row">
      <p role="alert" className="danger">{t.loadError}</p>
      <PanelAction onClick={() => void load()} disabled={saveState === 'pending'}>{t.retry}</PanelAction>
    </div>
  );

  return (
    <PanelShell aria-label="__TITLE__">
      <div hidden={page !== 'home'}>
        <PanelHeader heading={!hostedPane && <h1 className="brand-title">__TITLE__</h1>} actions={<>
          <PanelAction icon={RefreshCw} onClick={() => void load()} disabled={state.loading || saveState === 'pending'}>
            {state.loading ? t.refreshing : t.refresh}
          </PanelAction>
          <PanelAction icon={Settings} ref={settingsTrigger} onClick={() => openPage('settings')}>{t.settings}</PanelAction>
        </>} />
        <PanelCard aria-labelledby="status-heading">
          <h2 id="status-heading">{t.status}</h2>
          {state.loading && !state.data && <p role="status" className="muted">{t.loading}</p>}
          {loadError}
          {state.data?.generatedAtMs ? (
            <dl className="status-row"><dt>{t.updated}</dt><dd>{new Intl.DateTimeFormat(locale, {
              dateStyle: 'medium', timeStyle: 'short'
            }).format(state.data.generatedAtMs)}</dd></dl>
          ) : !state.loading && !state.error && <p className="muted">{t.empty}</p>}
        </PanelCard>
      </div>
      {page === 'settings' && (
        <section aria-labelledby="settings-heading">
          <PanelHeader heading={<h2 id="settings-heading" tabIndex={-1} ref={settingsHeading}>{t.settings}</h2>}
            actions={<PanelAction icon={ChevronLeft} onClick={() => openPage('home')}>{t.back}</PanelAction>} />
          <PanelCard>
            {loadError}
            <div className="status-row">
              <div className="setting-label">
                <label htmlFor="language">{t.language}</label>
                <p className="muted" id="language-help">{t.languageHelp}</p>
              </div>
              <select id="language" value={language} aria-describedby="language-help"
                disabled={state.loading || !state.data || saveState === 'pending'}
                onChange={(event) => void saveLanguage(readLanguage(event.target.value))}>
                {languages.map((option) => <option key={option} value={option}>
                  {option === 'auto' ? t.auto : languageLabels[option]}
                </option>)}
              </select>
            </div>
            {state.loading && <p role="status" className="muted">{t.loading}</p>}
            {!state.loading && !state.data && !state.error && <p className="muted">{t.empty}</p>}
            {saveState === 'pending' && <p role="status" className="muted">{t.saving}</p>}
            {saveState === 'saved' && <p role="status" className="muted">{t.saved}</p>}
            {saveState === 'error' && <p role="alert" className="danger">{t.saveError}</p>}
          </PanelCard>
        </section>
      )}
    </PanelShell>
  );
}
"""

F["web/src/styles/global.css"] = """:root {
  --bg-page: var(--color-background-primary, #f5f6fa);
  --bg-card: var(--color-background-secondary, #ffffff);
  --bg-subtle: var(--color-background-tertiary, #f2f4f8);
  --text-main: var(--color-text-primary, #0f172a);
  --text-muted: var(--color-text-secondary, #525e70);
  --border-color: var(--color-border-primary, rgba(15, 23, 42, 0.08));
  --border-strong: rgba(15, 23, 42, 0.14);
  --shadow-card: 0 1px 2px rgba(15, 23, 42, 0.04), 0 8px 24px rgba(15, 23, 42, 0.03);
  --accent: #6d28d9;
  --danger: var(--color-text-danger, #bc3037);
  --radius-lg: 16px;
  --radius-md: 11px;
  --ease: cubic-bezier(0.22, 1, 0.36, 1);
  color-scheme: light;
}
[data-theme="dark"] {
  --bg-page: var(--color-background-primary, #101217);
  --bg-card: var(--color-background-secondary, #171a21);
  --bg-subtle: var(--color-background-tertiary, #20242e);
  --text-main: var(--color-text-primary, #f1f5f9);
  --text-muted: var(--color-text-secondary, #9aa4b4);
  --border-color: var(--color-border-primary, rgba(255, 255, 255, 0.08));
  --border-strong: rgba(255, 255, 255, 0.15);
  --shadow-card: 0 1px 2px rgba(0, 0, 0, 0.25), 0 10px 28px rgba(0, 0, 0, 0.22);
  --accent: #a78bfa;
  --danger: var(--color-text-danger, #ff9494);
  color-scheme: dark;
}
* { box-sizing: border-box; }
html, body {
  margin: 0;
  background: var(--bg-page);
  color: var(--text-main);
  font-family: var(--font-sans, -apple-system, BlinkMacSystemFont, "SF Pro Text", "Segoe UI", Roboto, sans-serif);
  font-size: 13px;
  line-height: 1.55;
  font-variant-numeric: tabular-nums;
  -webkit-font-smoothing: antialiased;
}
.app-shell { width: 100%; padding: 24px 16px 44px; }
@media (max-width: 520px) {
  .app-shell { padding: 16px 14px 32px; }
}
.top-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  min-height: 41px;
  gap: 10px;
  padding-bottom: 4px;
  margin-bottom: 20px;
}
.header-actions { display: flex; flex-wrap: wrap; gap: 6px; margin-inline-start: auto; justify-content: flex-end; }
.brand-title, .top-header h2, .card h2 { margin: 0; font-size: 15px; font-weight: 600; overflow-wrap: anywhere; }
.card {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-card);
  padding: 14px 20px;
  overflow-wrap: anywhere;
}
.card h2 { font-size: 14px; }
.card p { margin: 0; }
.card > * + * { margin-top: 10px; }
.status-row { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 6px 12px; }
.status-row dt { color: var(--text-muted); }
.status-row dd { margin: 0; }
.setting-label { min-width: 0; }
.setting-label label { font-weight: 600; }
.muted { color: var(--text-muted); }
.danger { color: var(--danger); }
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  border: 1px solid var(--border-color);
  background: var(--bg-card);
  color: var(--text-main);
  border-radius: 999px;
  height: 32px;
  padding: 0 13px;
  font-family: inherit;
  font-size: 12px;
  font-weight: 500;
  line-height: 1.25;
  cursor: pointer;
  transition: background-color 0.16s var(--ease), border-color 0.16s var(--ease);
  white-space: nowrap;
}
.btn svg { flex: none; }
.btn.subtle { background: var(--bg-subtle); border-color: transparent; }
.btn:hover:not(:disabled) { border-color: var(--border-strong); background: var(--bg-subtle); }
.btn:disabled { opacity: 0.5; cursor: not-allowed; }
select {
  min-height: 32px;
  max-width: 100%;
  padding-inline: 10px;
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  background: var(--bg-subtle);
  color: var(--text-main);
  font: inherit;
}
.btn:focus-visible, select:focus-visible { outline: 2px solid var(--color-ring-primary, var(--accent)); outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) {
  .btn { transition: none; }
}
"""

F["web/playwright.config.mjs"] = """import { defineConfig } from '@playwright/test';

export default defineConfig({
  testDir: './ui-tests',
  workers: 2,
  forbidOnly: Boolean(process.env.CI),
  timeout: 15_000,
  use: { browserName: 'chromium', headless: true }
});
"""

F["web/ui-tests/mock-host.mjs"] = r"""import { readFile, mkdtemp, rm } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { handleToolCall } from '../../plugin/server/index.mjs';
import { createStore } from '../../plugin/server/store.mjs';

// Local MCP Apps fixture. It exercises the generated tools using a fresh data directory for each test.
const fixture = `<!doctype html>
<meta charset="utf-8">
<title>MCP App test host</title>
<style>
  body { margin: 0; }
  h1 { margin: 0; font: 20px system-ui; }
  iframe { display: block; width: 100%; height: calc(100dvh - 28px); border: 0; }
</style>
<h1 id="host-title" hidden>__TITLE__</h1>
<iframe title="Plugin panel"></iframe>
<script>
const frame = document.querySelector('iframe');
const params = new URLSearchParams(location.search);
const inline = params.get('mode') === 'inline';
if (!inline) document.querySelector('#host-title').hidden = false;
const post = (msg) => frame.contentWindow.postMessage({jsonrpc: '2.0', ...msg}, location.origin);
const notify = (method, params) => post({method, params});
let failingTool;
window.mockHost = {
  setContext: (context) => notify('ui/notifications/host-context-changed', context),
  failNext: (name) => { failingTool = name; },
  newSettingsInput: () => notify('ui/notifications/tool-input', {arguments: {tab: 'settings'}})
};
window.addEventListener('message', async ({source, origin, data}) => {
  if (source !== frame.contentWindow || origin !== location.origin || data?.jsonrpc !== '2.0') return;
  if (data.method === 'ui/initialize') {
    post({id: data.id, result: {
      protocolVersion: data.params.protocolVersion,
      hostInfo: {name: 'Antigravity', version: '2.40.0'},
      hostCapabilities: {serverTools: {}},
      hostContext: {locale: 'en', ...(inline ? {containerDimensions: {width: frame.clientWidth}} : {})}
    }});
  } else if (data.method === 'ui/notifications/initialized' && params.has('settings')) {
    const result = await (await fetch('/tools', {
      method: 'POST', body: JSON.stringify({name: 'open___SHORTSNAKE__', arguments: {tab: 'settings'}})
    })).json();
    notify('ui/notifications/tool-result', result);
  } else if (data.method === 'tools/call') {
    if (failingTool === data.params.name) {
      failingTool = undefined;
      post({id: data.id, result: {isError: true, content: [{type: 'text', text: 'Test tool failure'}]}});
      return;
    }
    try {
      const response = await fetch('/tools', {method: 'POST', body: JSON.stringify(data.params)});
      if (!response.ok) throw new Error('Fixture request failed');
      post({id: data.id, result: await response.json()});
    } catch {
      post({id: data.id, error: {code: -32603, message: 'Fixture request failed'}});
    }
  }
});
frame.src = '/app.html';
</script>`;

export async function startHost() {
  const appHtml = await readFile(new URL('../../plugin/dist/app.html', import.meta.url))
    .catch((error) => {
      if (error.code !== 'ENOENT') throw error;
      throw new Error('Build the production panel first with npm run build.');
    });
  const dataDir = await mkdtemp(join(tmpdir(), 'agy-panel-test-'));
  const ctx = { store: createStore(dataDir) };
  const server = createServer(async (req, res) => {
    try {
      const path = new URL(req.url, 'http://localhost').pathname;
      if (req.method === 'GET' && path === '/') {
        res.writeHead(200, { 'content-type': 'text/html; charset=utf-8' }).end(fixture);
      } else if (req.method === 'GET' && path === '/app.html') {
        res.writeHead(200, { 'content-type': 'text/html; charset=utf-8' }).end(appHtml);
      } else if (req.method === 'POST' && path === '/tools') {
        let body = '';
        for await (const part of req) body += part;
        const { name, arguments: args } = JSON.parse(body);
        const result = await handleToolCall(name, args, ctx);
        res.writeHead(200, { 'content-type': 'application/json' }).end(JSON.stringify(result));
      } else res.writeHead(404).end();
    } catch {
      res.writeHead(500).end();
    }
  });
  try {
    await new Promise((resolve, reject) => {
      server.once('error', reject);
      server.listen(0, '127.0.0.1', resolve);
    });
  } catch (error) {
    await rm(dataDir, {recursive: true, force: true});
    throw error;
  }
  return {
    url: 'http://127.0.0.1:' + server.address().port,
    async close() {
      await new Promise(resolve => {
        server.close(resolve);
        server.closeAllConnections();
      });
      await rm(dataDir, {recursive: true, force: true});
    }
  };
}
"""

F["web/ui-tests/ego.mjs"] = r"""import { spawn } from 'node:child_process';
import { randomUUID } from 'node:crypto';
import { startHost } from './mock-host.mjs';

async function checkPanel(url, taskName) {
  const { default: assert } = await import('node:assert/strict');
  const task = await taskSpace(taskName);
  try {
    const page = task.page('p1');
    const button = (name) => "loc=role:button[name='" + name + "']";
    const waitForPanel = (fn, value) => page.waitForFunction(fn, value, {timeout: 8_000});
    const waitForOverview = () => waitForPanel(() => {
      const panel = document.querySelector('iframe').contentDocument;
      return panel.querySelector('dt')?.textContent === 'Last refreshed';
    });
    const waitForFocus = async (text) => {
      try {
        await waitForPanel((expected) =>
          document.querySelector('iframe').contentDocument.activeElement?.textContent === expected, text);
      } catch (error) {
        throw new Error('Expected panel focus on ' + text, {cause: error});
      }
    };
    const checkWidth = async (selector, width) => {
      const metrics = await page.evaluate((cardSelector) => {
        const panel = document.querySelector('iframe').contentDocument;
        const root = panel.documentElement;
        const card = panel.querySelector(cardSelector);
        const {left, right} = card.getBoundingClientRect();
        return {left, right, width: root.clientWidth, viewport: panel.defaultView.innerWidth, scrollWidth: root.scrollWidth};
      }, selector);
      const gutter = width <= 520 ? 14 : 16;
      assert.equal(metrics.viewport, width);
      assert.ok(Math.abs(metrics.left - gutter) < 1, selector + ' left gutter');
      assert.ok(Math.abs(metrics.width - metrics.right - gutter) < 1, selector + ' right gutter');
      assert.ok(metrics.scrollWidth <= metrics.width + 1, selector + ' horizontal overflow');
    };

    for (const width of [320, 390, 1164, 2560]) {
      await page.cdp('Emulation.setDeviceMetricsOverride', {width, height: 480, deviceScaleFactor: 1, mobile: false});
      await page.goto(url + '/?mode=' + (width <= 390 ? 'aux' : 'global'));
      await waitForOverview();
      assert.deepEqual(await page.evaluate(() => [
        document.querySelector('h1').textContent,
        document.querySelector('iframe').contentDocument.querySelectorAll('h1').length
      ]), ['__TITLE__', 0]);
      await checkWidth('section[aria-labelledby="status-heading"]', width);
      await page.click(button('Settings'));
      await waitForFocus('Settings');
      await checkWidth('section[aria-labelledby="settings-heading"] .card', width);
      await page.click(button('Back to overview'));
      await waitForFocus('Settings');
      console.log('Ego Lite: overview and settings at ' + width + ' px');
    }

    await page.cdp('Emulation.setDeviceMetricsOverride', {width: 1164, height: 480, deviceScaleFactor: 1, mobile: false});
    await page.cdp('Emulation.setEmulatedMedia', {features: [{name: 'prefers-color-scheme', value: 'dark'}]});
    await page.goto(url + '/?mode=inline');
    await waitForOverview();
    await waitForPanel(() => {
      const panel = document.querySelector('iframe').contentDocument;
      return panel.querySelector('h1')?.textContent === '__TITLE__' && panel.documentElement.dataset.theme === 'dark';
    });
    await page.evaluate(() => window.mockHost.setContext({theme: 'light'}));
    await waitForPanel(() => document.querySelector('iframe').contentDocument.documentElement.dataset.theme === 'light');
    console.log('Ego Lite: inline title and theme');

    await page.goto(url);
    await waitForOverview();
    await page.evaluate(() => {
      const frame = document.querySelector('iframe');
      const card = frame.contentDocument.querySelector('section[aria-labelledby="status-heading"]');
      card.style.minHeight = '1600px';
      frame.contentWindow.scrollTo(0, 240);
    });
    await waitForPanel(() => document.querySelector('iframe').contentWindow.scrollY === 240);
    await page.evaluate(() => window.mockHost.newSettingsInput());
    await waitForFocus('Settings');
    await page.keyboard.press('Tab');
    await waitForFocus('Back to overview');
    await page.keyboard.press('Enter');
    await waitForFocus('Settings');
    await waitForPanel(() => document.querySelector('iframe').contentWindow.scrollY === 240);
    console.log('Ego Lite: keyboard focus and scroll restoration');

    await page.evaluate(() => window.mockHost.failNext('app_get_state'));
    await page.click(button('Refresh'));
    await waitForPanel(() => {
      const panel = document.querySelector('iframe').contentDocument;
      return panel.querySelector('[role="alert"]')?.textContent === 'Could not load the panel.' && Boolean(panel.querySelector('dt'));
    });
    await page.click(button('Retry'));
    await waitForPanel(() => {
      const panel = document.querySelector('iframe').contentDocument;
      return !panel.querySelector('[role="alert"]') && panel.querySelector('dt')?.textContent === 'Last refreshed';
    });
    console.log('Ego Lite: refresh failure and retry');

    await page.goto(url + '/?settings');
    await waitForFocus('Settings');
    await waitForPanel(() => document.querySelector('iframe').contentDocument.querySelector('#language')?.disabled === false);
    await page.evaluate(() => window.mockHost.failNext('app_save_settings'));
    await page.selectOption('#language', 'zh-CN');
    await waitForPanel(() => {
      const panel = document.querySelector('iframe').contentDocument;
      return panel.querySelector('[role="alert"]')?.textContent === 'Could not save the language.' &&
        panel.querySelector('#language').value === 'auto';
    });
    await page.selectOption('#language', 'zh-TW');
    await waitForPanel(() => document.querySelector('iframe').contentDocument.querySelector('[role="status"]')?.textContent.includes('語言已儲存'));
    await page.reload();
    await waitForPanel(() => {
      const panel = document.querySelector('iframe').contentDocument;
      return panel.documentElement.lang === 'zh-TW' && panel.querySelector('#language')?.value === 'zh-TW';
    });
    console.log('Ego Lite: failed save and language readback');
  } finally {
    await task.finish({keep: []});
  }
}

const host = await startHost();
try {
  const script = 'const checkPanel = ' + checkPanel.toString() + ';\nawait checkPanel(' +
    JSON.stringify(host.url) + ', ' + JSON.stringify('Panel QA ' + randomUUID()) + ');';
  await new Promise((resolve, reject) => {
    const ego = spawn('ego-browser', ['nodejs'], {stdio: ['pipe', 'inherit', 'inherit'], windowsHide: true});
    ego.once('error', (error) => reject(error.code === 'ENOENT'
      ? new Error('Ego Lite is required. Follow the ego-browser skill to install and start it.')
      : error));
    ego.once('close', (code, signal) => {
      if (code === 0) resolve();
      else reject(new Error('Ego Lite panel verification failed (' + (signal || code) + ')'));
    });
    ego.stdin.on('error', (error) => { if (error.code !== 'EPIPE') reject(error); });
    ego.stdin.end(script);
  });
} finally {
  await host.close();
}
"""

F["web/ui-tests/panel.spec.mjs"] = """import { test as base, expect } from '@playwright/test';
import { startHost } from './mock-host.mjs';

const test = base.extend({
  host: async ({}, use) => {
    const host = await startHost();
    try { await use(host.url); }
    finally { await host.close(); }
  }
});

const panel = (page) => page.frameLocator('iframe[title="Plugin panel"]');
const status = (app) => app.getByText('Last refreshed', {exact: true});

async function expectFullWidth(app, card, width) {
  const gutter = width <= 520 ? 14 : 16;
  await expect(card).toBeVisible();
  await expect(card).toHaveCSS('border-top-left-radius', '16px');
  const metrics = await card.evaluate((el) => {
    const { left, right } = el.getBoundingClientRect();
    const root = el.ownerDocument.documentElement;
    return { left, right, width: root.clientWidth, viewport: el.ownerDocument.defaultView.innerWidth, scrollWidth: root.scrollWidth };
  });
  expect(metrics.viewport, 'iframe viewport').toBe(width);
  expect(metrics.left, 'panel left gutter').toBeCloseTo(gutter, 0);
  expect(metrics.width - metrics.right, 'panel right gutter').toBeCloseTo(gutter, 0);
  expect(metrics.scrollWidth, 'horizontal overflow').toBeLessThanOrEqual(metrics.width + 1);
  const toolbar = await app.getByRole('main').locator('.top-header:visible').boundingBox();
  const bounds = await card.boundingBox();
  expect(toolbar.x, 'toolbar and card left edges').toBeCloseTo(bounds.x, 0);
  expect(toolbar.width, 'toolbar and card widths').toBeCloseTo(bounds.width, 0);
}

async function expectAction(button) {
  await expect(button).toBeVisible();
  await expect(button).toHaveCSS('height', '32px');
  await expect(button).toHaveCSS('border-top-left-radius', '999px');
  await expect(button.locator('svg')).toHaveAttribute('width', '13');
  await expect(button.locator('svg')).toHaveAttribute('aria-hidden', 'true');
}

for (const width of [320, 390, 1164, 2560]) {
  test('overview and settings fill the panel at ' + width + ' px', async ({page, host}) => {
    await page.setViewportSize({width, height: 480});
    await page.goto(host + '/?mode=' + (width <= 390 ? 'aux' : 'global'));
    const app = panel(page);
    await expect(status(app)).toBeVisible();
    await expect(page.getByRole('heading', {name: '__TITLE__', exact: true})).toHaveCount(1);
    await expect(app.getByRole('heading', {level: 1})).toHaveCount(0);
    const card = app.getByRole('region', {name: 'Panel status'});
    await expectFullWidth(app, card, width);
    const settings = app.getByRole('button', {name: 'Settings', exact: true});
    await expectAction(settings);
    await expectAction(app.getByRole('button', {name: 'Refresh', exact: true}));
    await settings.click();
    await expect(app.getByRole('heading', {name: 'Settings', exact: true})).toBeFocused();
    const back = app.getByRole('button', {name: 'Back to overview'});
    await expectAction(back);
    await expectFullWidth(app, app.getByRole('region', {name: 'Settings', exact: true}).locator('.card'), width);
    await back.click();
    await expect(settings).toBeFocused();
    await expect(status(app)).toBeVisible();
  });
}

test('inline title and theme follow the host, with a system fallback', async ({page, host}) => {
  await page.emulateMedia({colorScheme: 'dark'});
  await page.goto(host + '/?mode=inline');
  const app = panel(page);
  const document = app.locator('html');
  const card = app.getByRole('region', {name: 'Panel status'});
  await expect(app.getByRole('heading', {level: 1, name: '__TITLE__', exact: true})).toHaveCount(1);
  await expect(app.locator('script[src], link[rel="stylesheet"]')).toHaveCount(0);
  await expect(document).toHaveAttribute('data-theme', 'dark');
  await expect(card).toHaveCSS('background-color', 'rgb(23, 26, 33)');
  await page.evaluate(() => window.mockHost.setContext({
    theme: 'light', styles: {variables: {'--color-background-secondary': '#eeeef4'}}
  }));
  await expect(document).toHaveAttribute('data-theme', 'light');
  await expect(card).toHaveCSS('background-color', 'rgb(238, 238, 244)');
  await page.evaluate(() => window.mockHost.setContext({theme: 'dark'}));
  await expect(document).toHaveAttribute('data-theme', 'dark');
  await expect(document).toHaveCSS('color-scheme', 'dark');
});

test('settings keeps the overview mounted and restores scroll and keyboard focus', async ({page, host}) => {
  await page.goto(host);
  const app = panel(page);
  const card = app.getByRole('region', {name: 'Panel status'});
  const original = await card.elementHandle();
  await original.evaluate((el) => { el.style.minHeight = '1600px'; });
  const scroll = () => app.locator('html').evaluate((el) => el.ownerDocument.defaultView.scrollY);
  await card.evaluate((el) => el.ownerDocument.defaultView.scrollTo(0, 240));
  await expect.poll(scroll).toBe(240);
  await page.evaluate(() => window.mockHost.newSettingsInput());
  const heading = app.getByRole('heading', {name: 'Settings', exact: true});
  await expect(heading).toBeFocused();
  await expect.poll(scroll).toBe(0);
  await page.keyboard.press('Tab');
  const back = app.getByRole('button', {name: 'Back to overview'});
  await expect(back).toBeFocused();
  await expect(back).toHaveCSS('outline-width', '2px');
  await expect(back).toHaveCSS('outline-style', 'solid');
  await page.keyboard.press('Enter');
  await expect(app.getByRole('button', {name: 'Settings', exact: true})).toBeFocused();
  await expect.poll(scroll).toBe(240);
  expect(await original.evaluate((el) => el.isConnected)).toBe(true);
  await original.dispose();
});

test('settings deep link reports failed saves and persists a successful language change', async ({page, host}) => {
  await page.goto(host + '/?settings');
  const app = panel(page);
  await expect(app.getByRole('heading', {name: 'Settings', exact: true})).toBeFocused();
  const select = app.getByRole('combobox', {name: 'Language'});
  await expect(select).toBeEnabled();
  await page.evaluate(() => window.mockHost.failNext('app_save_settings'));
  await select.selectOption('zh-CN');
  await expect(app.getByRole('alert')).toHaveText('Could not save the language.');
  await expect(select).toHaveValue('auto');
  await select.selectOption('zh-TW');
  await expect(app.getByRole('status')).toContainText('語言已儲存');
  await page.reload();
  await expect(app.locator('html')).toHaveAttribute('lang', 'zh-TW');
  await expect(app.getByRole('combobox', {name: '介面語言'})).toHaveValue('zh-TW');
});

test('refresh failure keeps the previous data and retry recovers', async ({page, host}) => {
  await page.goto(host);
  const app = panel(page);
  await expect(status(app)).toBeVisible();
  await page.evaluate(() => window.mockHost.failNext('app_get_state'));
  await app.getByRole('button', {name: 'Refresh', exact: true}).click();
  await expect(app.getByRole('alert')).toHaveText('Could not load the panel.');
  await expect(status(app)).toBeVisible();
  await app.getByRole('button', {name: 'Retry', exact: true}).click();
  await expect(app.getByRole('alert')).toHaveCount(0);
  await expect(app.getByRole('button', {name: 'Refresh', exact: true})).toBeEnabled();
  await expect(status(app)).toBeVisible();
});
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
    const timer = setTimeout(() => child.kill(), 8000);
    child.once('error', reject);
    child.once('close', () => {
      clearTimeout(timer);
      fs.rmSync(dataDir, { force: true, recursive: true });
      if (out.length !== requests.length) reject(new Error(`Received ${out.length} of ${requests.length} responses`));
      else resolve(out.sort((x, y) => x.id - y.id));
    });
    child.stdout.setEncoding('utf8');
    child.stdout.on('data', (c) => {
      buf += c;
      const lines = buf.split('\\n');
      buf = lines.pop() || '';
      for (const l of lines) if (l.trim()) out.push(JSON.parse(l));
    });
    for (const r of requests) child.stdin.write(`${JSON.stringify({ jsonrpc: '2.0', ...r })}\\n`);
    child.stdin.end();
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
  assert.equal(call.result.structuredContent.initialTab, 'home');
  assert.equal(read.result.contents[0].mimeType, 'text/html;profile=mcp-app');
  assert.ok(read.result.contents[0].text.length > 0);
});

test('设置入口可直达，语言变更持久化，非法值保留原设置', async () => {
  const call = (id, name, args) => ({ id, method: 'tools/call', params: { name, arguments: args } });
  const [entry, saved, invalid, snapshot] = await rpc([
    call(1, 'open___SHORTSNAKE__', { tab: 'settings' }),
    call(2, 'app_save_settings', { settings: { language: 'zh-TW' } }),
    call(3, 'app_save_settings', { settings: { language: 'missing' } }),
    call(4, 'app_get_state', {})
  ]);
  assert.equal(entry.result.structuredContent.initialTab, 'settings');
  assert.equal(saved.result.structuredContent.settings.language, 'zh-TW');
  assert.equal(invalid.result.isError, true);
  assert.equal(snapshot.result.structuredContent.settings.language, 'zh-TW');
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
    "test:ui": "npm --prefix web run test:ui",
    "verify": "npm run build && npm test && npm run test:ui && npm run smoke",
    "verify:ci": "npm run build && npm test && npm --prefix web run test:ui:ci && npm run smoke",
    "smoke": "node tests/smoke-local.mjs"
  }
}
"""

F[".gitignore"] = """node_modules/
web/node_modules/
web/dist/
web/test-results/
web/playwright-report/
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
ego-browser skill
npm run verify
./install.sh
```

本机浏览器验证需要 Ego Lite。按 ego-browser 技能安装和启动后，本地只修改面板时可运行 `npm run build && npm run test:ui`。提交首次安装生成的 `web/package-lock.json`，GitHub Actions 会在托管的 Linux runner 上执行 `npm run verify:ci`。

`web/src/ui/` 提供可复用的面板组件和设置导航。`web/ui-tests/` 使用模拟宿主和隔离的临时数据，验证构建后的 HTML、布局和交互。改动业务入口或设置内容时，把对应场景更新到测试中，并补上实际 Antigravity 的入口与返回对话验收。
"""

F[".github/workflows/verify.yml"] = """name: Verify plugin
on: [push, pull_request]

permissions:
  contents: read

jobs:
  verify:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@v6
      - uses: actions/setup-node@v6
        with:
          node-version: 22
          cache: npm
          cache-dependency-path: web/package-lock.json
      - run: npm --prefix web ci
      - run: npm --prefix web run ui:install:ci -- --with-deps
      - run: npm run verify:ci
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
    print("下一步：cd 进入后执行 npm --prefix web install，按 ego-browser 技能启动 Ego Lite，再运行 npm run verify 和 ./install.sh")
    print("同时核对：plugin.json 的 TODO、MCP/server 名冲突、references/checklist.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
