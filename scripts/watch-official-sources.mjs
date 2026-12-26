#!/usr/bin/env node
/**
 * 果知·选果指南 —— 官方来源巡检脚本（v1.1，2026-12-26；v1.1 支持 manualOnly 门户人工入口）
 *
 * 用途：按 data/official-watchlist.json 抓取官方标准/公告/机构入口页面，
 * 与 data/official-snapshots.json 中上次基线的 SHA-256 哈希比对，输出
 * data/official-update-report.json。发现变化只提示“待核对”，绝不自动修改
 * index.html 或写入任何未核实的指标数值。
 *
 * 用法：
 *   node scripts/watch-official-sources.mjs                      # 巡检并写报告（不改基线）
 *   node scripts/watch-official-sources.mjs --init               # 首次建立基线（不改已存在项，除非 --force）
 *   node scripts/watch-official-sources.mjs --update-snapshots   # 核对完成后更新成功抓取项的基线
 *   node scripts/watch-official-sources.mjs --fail-on-change     # 有变更或错误时退出码 2（适合 CI 门禁）
 *   node scripts/watch-official-sources.mjs --help
 */
import fs from 'node:fs/promises';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(SCRIPT_DIR, '..');
const WATCHLIST_PATH = path.join(ROOT, 'data', 'official-watchlist.json');
const SNAPSHOTS_PATH = path.join(ROOT, 'data', 'official-snapshots.json');
const REPORT_PATH = path.join(ROOT, 'data', 'official-update-report.json');
const MAX_BYTES = 25 * 1024 * 1024;
const DEFAULT_TIMEOUT_MS = 25000;
const USER_AGENT = 'GuozhiWatch/1.0 (+https://yumowang.github.io/guozhi-web-live/; official-source-monitor)';

export function sha256Hex(input) {
  return crypto.createHash('sha256').update(input).digest('hex');
}

export function normalizeText(html) {
  const rawTitle = (String(html).match(/<title[^>]*>([\s\S]*?)<\/title>/i) || [])[1] || '';
  const title = decodeEntities(rawTitle).replace(/\s+/g, ' ').trim();
  const text = decodeEntities(
    String(html)
      .replace(/<script[\s\S]*?<\/script>/gi, ' ')
      .replace(/<style[\s\S]*?<\/style>/gi, ' ')
      .replace(/<!--[\s\S]*?-->/g, ' ')
      .replace(/<noscript[\s\S]*?<\/noscript>/gi, ' ')
      .replace(/<[^>]+>/g, ' ')
  ).replace(/\s+/g, ' ').trim();
  return { title, text };
}

function decodeEntities(s) {
  return String(s)
    .replace(/&nbsp;/gi, ' ')
    .replace(/&amp;/gi, '&')
    .replace(/&lt;/gi, '<')
    .replace(/&gt;/gi, '>')
    .replace(/&quot;/gi, '"')
    .replace(/&#39;|&apos;/gi, "'")
    .replace(/&#x([0-9a-f]+);/gi, (_, h) => {
      const n = parseInt(h, 16);
      return Number.isFinite(n) && n > 0 && n <= 0x10ffff ? String.fromCodePoint(n) : ' ';
    })
    .replace(/&#(\d+);/g, (_, d) => {
      const n = parseInt(d, 10);
      return Number.isFinite(n) && n > 0 && n <= 0x10ffff ? String.fromCodePoint(n) : ' ';
    });
}

function decodeBody(buf, contentType) {
  let charset = (String(contentType || '').match(/charset\s*=\s*["']?([\w-]+)/i) || [])[1];
  if (!charset) {
    const head = buf.subarray(0, 4096).toString('latin1');
    const m = head.match(/charset\s*=\s*["']?([\w-]+)/i);
    if (m) charset = m[1];
  }
  try {
    return new TextDecoder(charset || 'utf-8').decode(buf);
  } catch {
    return buf.toString('utf8');
  }
}

function looksBinary(item, contentType, buf) {
  const ct = String(contentType || '').toLowerCase();
  if (ct.includes('pdf') || ct.includes('octet-stream') || ct.includes('zip')) return true;
  if (/\.pdf(\?|$)/i.test(item.url || '')) return true;
  const head = buf.subarray(0, 5).toString('latin1');
  return head.startsWith('%PDF-');
}

export async function fetchOfficialPage(item, timeoutMs = DEFAULT_TIMEOUT_MS) {
  const attempt = async (url, allowHttpFallback) => {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), timeoutMs);
    try {
      const res = await fetch(url, {
        redirect: 'follow',
        signal: controller.signal,
        headers: {
          'user-agent': USER_AGENT,
          'accept': 'text/html,application/xhtml+xml,application/pdf,*/*;q=0.8',
          'accept-language': 'zh-CN,zh;q=0.9,en;q=0.6'
        }
      });
      const buf = Buffer.from(await res.arrayBuffer());
      if (!res.ok) throw new Error(`HTTP ${res.status} ${res.statusText || ''}`.trim());
      if (buf.length === 0) throw new Error('空响应（0 字节，可能被反爬/需 JS/POST）');
      if (buf.length > MAX_BYTES) throw new Error(`响应超过 ${MAX_BYTES} 字节上限`);
      const contentType = res.headers.get('content-type') || '';
      const finalUrl = res.url || url;
      if (looksBinary(item, contentType, buf)) {
        return {
          kind: 'binary',
          httpStatus: res.status,
          contentType,
          finalUrl,
          bytes: buf.length,
          title: '',
          textLength: 0,
          hash: sha256Hex(buf)
        };
      }
      const html = decodeBody(buf, contentType);
      const { title, text } = normalizeText(html);
      if (text.length < 20) throw new Error(`可读文本过短（${text.length} 字符，可能为 JS 壳或拦截页）`);
      return {
        kind: 'html',
        httpStatus: res.status,
        contentType,
        finalUrl,
        bytes: buf.length,
        title,
        textLength: text.length,
        hash: sha256Hex(text || html)
      };
    } catch (err) {
      const cause = err && err.cause;
      const code = (cause && cause.code) || (err && err.code) || '';
      if (allowHttpFallback && /^https:\/\//i.test(url) && code === 'ERR_SSL_UNSAFE_LEGACY_RENEGOTIATION_DISABLED') {
        return attempt(url.replace(/^https:\/\//i, 'http://'), false);
      }
      if (err && err.name === 'AbortError') throw new Error(`抓取超时（>${timeoutMs}ms）`);
      if (cause && (cause.code || cause.message)) throw new Error(`${err.message}: ${cause.code ? cause.code + ' ' : ''}${cause.message}`.trim());
      throw err;
    } finally {
      clearTimeout(timer);
    }
  };
  return attempt(item.url, true);
}

async function readJson(file, fallback) {
  try {
    return JSON.parse(await fs.readFile(file, 'utf8'));
  } catch (e) {
    if (e && e.code === 'ENOENT') return fallback;
    throw e;
  }
}

async function writeJson(file, obj) {
  await fs.mkdir(path.dirname(file), { recursive: true });
  await fs.writeFile(file, JSON.stringify(obj, null, 2) + '\n', 'utf8');
}

function printHelp() {
  console.log(`果知官方来源巡检脚本
用法：
  node scripts/watch-official-sources.mjs                      巡检并输出 data/official-update-report.json
  node scripts/watch-official-sources.mjs --init               首次建立官方来源快照基线
  node scripts/watch-official-sources.mjs --init --force       重建全部基线（慎用，会掩盖未核对变更）
  node scripts/watch-official-sources.mjs --update-snapshots   核对完成后更新成功抓取项的基线
  node scripts/watch-official-sources.mjs --fail-on-change     有 changed 或 error 时以退出码 2 结束
  node scripts/watch-official-sources.mjs --timeout 15000      设置单页抓取超时毫秒数
说明：巡检只发现页面变化，不修改 index.html，不写入任何指标数值。`);
}

export async function runWatch(options = {}) {
  const {
    init = false,
    force = false,
    updateSnapshots = false,
    timeoutMs = DEFAULT_TIMEOUT_MS
  } = options;

  const watchlist = await readJson(WATCHLIST_PATH, null);
  if (!watchlist || !Array.isArray(watchlist.items) || !watchlist.items.length) {
    throw new Error('data/official-watchlist.json 缺失或 items 为空');
  }
  const oldSnapshots = await readJson(SNAPSHOTS_PATH, { version: 1, updatedAt: null, items: {} });
  const snapshots = {
    version: 1,
    updatedAt: oldSnapshots.updatedAt || null,
    items: { ...(oldSnapshots.items || {}) }
  };
  const now = new Date().toISOString();
  const reportItems = [];
  let changed = 0, newCount = 0, unchanged = 0, baseline = 0, errors = 0, manual = 0;

  for (const item of watchlist.items) {
    const prev = snapshots.items[item.id] || null;
    if (!item.id || !item.url) {
      errors += 1;
      reportItems.push({ id: item.id || '(missing id)', name: item.name || '', category: item.category || '', url: item.url || '', status: 'error', error: '清单项缺少 id 或 url', detectedAt: now });
      continue;
    }
    if (item.manualOnly) {
      manual += 1;
      reportItems.push({
        id: item.id,
        name: item.name,
        category: item.category,
        url: item.url,
        scope: item.scope || '',
        status: 'manual',
        manualReason: item.manualReason || '仅作人工核对入口，不参与哈希告警',
        detectedAt: now
      });
      continue;
    }
    try {
      const result = await fetchOfficialPage(item, timeoutMs);
      let status;
      if (init) {
        status = (prev && !force) ? 'unchanged' : 'baseline';
        if (status === 'baseline') baseline += 1; else unchanged += 1;
      } else if (!prev || !prev.hash) {
        status = 'new';
        newCount += 1;
      } else if (prev.hash !== result.hash) {
        status = 'changed';
        changed += 1;
      } else {
        status = 'unchanged';
        unchanged += 1;
      }
      reportItems.push({
        id: item.id,
        name: item.name,
        category: item.category,
        url: item.url,
        finalUrl: result.finalUrl,
        scope: item.scope || '',
        status,
        httpStatus: result.httpStatus,
        contentType: result.contentType,
        bytes: result.bytes,
        kind: result.kind,
        title: result.title,
        textLength: result.textLength,
        hash: result.hash,
        previousHash: prev && prev.hash ? prev.hash : null,
        detectedAt: now
      });
      if (init || updateSnapshots) {
        const keepPrev = init && prev && !force;
        snapshots.items[item.id] = {
          ...(keepPrev ? prev : {}),
          name: item.name,
          url: item.url,
          finalUrl: result.finalUrl,
          hash: result.hash,
          kind: result.kind,
          title: result.title,
          textLength: result.textLength,
          bytes: result.bytes,
          httpStatus: result.httpStatus,
          lastCheckedAt: now,
          ...(init && prev && !force ? {} : { capturedAt: now })
        };
      }
    } catch (err) {
      errors += 1;
      reportItems.push({
        id: item.id,
        name: item.name,
        category: item.category,
        url: item.url,
        scope: item.scope || '',
        status: 'error',
        httpStatus: null,
        hash: null,
        previousHash: prev && prev.hash ? prev.hash : null,
        error: String((err && err.message) || err),
        detectedAt: now
      });
    }
  }

  if (init || updateSnapshots) snapshots.updatedAt = now;
  const report = {
    version: 1,
    generatedAt: now,
    watchlistVersion: (watchlist.meta && watchlist.meta.version) || null,
    mode: init ? 'init' : (updateSnapshots ? 'update-snapshots' : 'check'),
    policy: '只发现官方页面变化并生成待核报告，不自动写入任何数值；请核对原文后更新数据、来源与快照基线。',
    summary: {
      checked: watchlist.items.length,
      changed,
      new: newCount,
      unchanged,
      baseline,
      manual,
      errors
    },
    items: reportItems
  };
  await writeJson(REPORT_PATH, report);
  if (init || updateSnapshots) await writeJson(SNAPSHOTS_PATH, snapshots);
  return report;
}

async function main() {
  const args = process.argv.slice(2);
  if (args.includes('--help') || args.includes('-h')) return printHelp();
  const timeoutIdx = args.indexOf('--timeout');
  const timeoutMs = timeoutIdx >= 0 ? Math.max(3000, Number(args[timeoutIdx + 1]) || DEFAULT_TIMEOUT_MS) : DEFAULT_TIMEOUT_MS;
  const report = await runWatch({
    init: args.includes('--init'),
    force: args.includes('--force'),
    updateSnapshots: args.includes('--update-snapshots'),
    timeoutMs
  });
  console.log(`[${report.generatedAt}] 巡检完成（模式：${report.mode}）：共 ${report.summary.checked} 项，变化 ${report.summary.changed}，新增基线 ${report.summary.new}，不变 ${report.summary.unchanged}，人工入口 ${report.summary.manual}，新建基线 ${report.summary.baseline}，错误 ${report.summary.errors}`);
  for (const it of report.items) {
    const extra = it.status === 'changed' ? `  ${String(it.previousHash || '').slice(0, 12)} → ${String(it.hash || '').slice(0, 12)}` : (it.error ? `  ${it.error}` : '');
    console.log(`  [${it.status}] ${it.id}${extra}`);
  }
  console.log('报告已写入 data/official-update-report.json；未修改 index.html。');
  if (args.includes('--fail-on-change') && (report.summary.changed > 0 || report.summary.errors > 0)) process.exitCode = 2;
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  main().catch((err) => {
    console.error('巡检失败：' + ((err && err.stack) || err));
    process.exit(1);
  });
}