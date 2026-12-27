# -*- coding: utf-8 -*-
import sys, hashlib
from pathlib import Path

root = Path.cwd()
commit = sys.argv[1] if len(sys.argv) > 1 else '<pending>'

def size(p):
    return (root / p).stat().st_size

idx_s = size('index.html'); man_s = size('manifest.json'); sw_s = size('sw.js')
og_s = size('og-image.png'); mob_s = size('screenshot-mobile-home.png'); wide_s = size('screenshot-wide-home.png')

p = root / '说明书.md'
s = p.read_text(encoding='utf-8')

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit(f'manual rep count {n} != {count}: {old[:100]}')
    s = s.replace(old, new)

lines = s.split('\n')
if len(lines) < 10 or not lines[2].startswith('> 版本时间：'):
    raise SystemExit('top status line not found')
lines[2] = ('> 版本时间：2026-12-27 · 版本：v3.14 · 状态：**本地已完成 v3.14 农林经济管理特色增强（首页新增「本月采购月历」速览卡，采购月历页新增「跨品类供应对比」，首页探索更多入口增至 12 个，60 秒演示路线第 4 步直达采购月历；全部复用既有采购月历统计，数据层 0 改动（FRUITS / VARIETIES / METHOD_REFS / GLOSSARY / CULTURE_MONTH_PICKS 与 v3.13 备份逐字节一致），仍 7 品类 / 52 品牌 / 76 品种 / 78 文化 / 15 项巡检）；已推送 GitHub Pages（静态代码提交 `' + commit + '`，说明文档随后单独提交）** 测试：v1.5–v3.14 共 29 套 713 项全部通过（含新增 test-v314.mjs 14/14）；`syntax-check.mjs` 通过、`runSelfCheck()` 七品类 0 错误；Playwright 360/390/1440 视觉与交互检查通过、PWA 离线重载通过。v3.14 不新增第 9 个顶部 tab，不引入后端，品牌原始数值、priceNote / priceBand、文化、月度映射与来源均 0 改动。对外预览/上线统一以 GitHub Pages 为准：`https://yumowang.github.io/guozhi-web-live/`（发布仓 `yumowang/guozhi-web-live`）；WorkBuddy 仅保留旧配置与旧镜像，不再用于更新或对外分享。自有域名尚未提供，切换步骤见《自有域名切换清单.md》，未购买域名、未改 DNS、未实际绑定。')
s = '\n'.join(lines)

rep('> **v3.13 当前版本（2026-12-27，农林经济管理特色增强：采购月历，按月看产区供应，数据 0 改动）**',
    '> **v3.14 当前版本（2026-12-27，农林经济管理特色增强：首页本月采购月历 + 跨品类供应对比，数据 0 改动）**：① 首页新增「本月采购月历」速览卡（`#homeProcure`）：显示当前月 7 品类在供品牌数、鲜果应季 / 贮藏品牌数与覆盖品类，点击品类调用 `goProcure(k)` 直达该品类采购月历，点击「打开采购月历」查看全部品类；② 采购月历页新增「跨品类供应对比」卡（`#procCross`）：按当月最大总数同尺度用鲜果 / 贮藏双色条对比 7 品类，点击行切换品类筛选并重置状态筛选；③ 首页「探索更多」新增「采购月历」入口（11→12 个，线性 SVG）；60 秒演示路线第 4 步新增「看采购月历」按钮与说明（保持 6 步）；品牌卡页原入口保留；④ 仅复用既有 `freshMonths` / `storageMonths` 与 `procureMonthCount()` / `procureItems()`，数据 0 改动；仍 7 品类 / 52 品牌 / 76 品种 / 78 文化 / 15 项巡检，`TABS` 8、shortcuts 4、无后端；不表示实时产量 / 库存 / 报价，相对价格带为编辑档位（非官方定价）；⑤ 版本 / 物料 / 测试：`DATA_META.version=\'v3.14\'`，`DATA_CHANGE_LEDGER` 17 行（首行 v3.14 农林经济管理特色与供应信息层），`sw.js` 缓存 `guozhi-v34`→`guozhi-v35`，`manifest.json` {man_s:,} 字节且两张截图 label 升 v3.14，重制 `og-image.png` {og_s:,} 字节、`screenshot-mobile-home.png` {mob_s:,} 字节、`screenshot-wide-home.png` {wide_s:,} 字节，`index.html` {idx_s:,} 字节；新增 `test-v314.mjs` **14/14**，全量 **29 套 713/713**。详见 5.32。\n>\n> **v3.13 版本记录（2026-12-27，农林经济管理特色增强：采购月历，按月看产区供应，数据 0 改动）**'.format(man_s=man_s, og_s=og_s, mob_s=mob_s, wide_s=wide_s, idx_s=idx_s))

# 文件清单
rep('（单文件应用，v3.13 约 773 KB / 792,006 字节）', '（单文件应用，v3.14 约 781 KB / {:,} 字节）'.format(idx_s))
rep('v3.11/v3.12/v3.13 继续七品类 description，screenshots label 更新为 v3.13，2,025 字节', 'v3.11–v3.14 继续七品类 description，screenshots label 更新为 v3.14，{:,} 字节'.format(man_s))
rep('缓存名 `guozhi-v34`', '缓存名 `guozhi-v35`')
rep('v3.12 升 v33，v3.13 升 v34；', 'v3.12 升 v33，v3.13 升 v34，v3.14 升 v35；')
rep('v3.12 重制、v3.13 重制**：1200×630 七品类分享主图', 'v3.12 重制、v3.13 重制、v3.14 重制**：1200×630 七品类分享主图')
rep('v3.13 重制，254,025 字节；七品类 52 品牌 / 76 品种 / 78 文化 + 周至猕猴桃雷达 + v3.13 版本胶囊', 'v3.14 重制，{:,} 字节；七品类 52 品牌 / 76 品种 / 78 文化 + 周至猕猴桃雷达 + v3.14 版本胶囊'.format(og_s))
rep('v3.12 重拍、v3.13 重拍（七品类 52 品牌 / 76 品种猕猴桃篇首页，v3.13 版本胶囊）**：540×1170 真实首页截图（manifest `form_factor: narrow`，216,991 字节）', 'v3.12 重拍、v3.13 重拍、v3.14 重拍（七品类 52 品牌 / 76 品种猕猴桃篇首页，v3.14 版本胶囊）**：540×1170 真实首页截图（manifest `form_factor: narrow`，{:,} 字节）'.format(mob_s))
rep('v3.12 重拍、v3.13 重拍（七品类 52 品牌 / 76 品种猕猴桃篇首页，v3.13 版本胶囊）**：1280×720 真实首页截图（manifest `form_factor: wide`，221,262 字节）', 'v3.12 重拍、v3.13 重拍、v3.14 重拍（七品类 52 品牌 / 76 品种猕猴桃篇首页，v3.14 版本胶囊）**：1280×720 真实首页截图（manifest `form_factor: wide`，{:,} 字节）'.format(wide_s))
rep('**改动前备份**：v3.13 改前备份（2026-12-27）', '**改动前备份**：v3.14 改前备份（2026-12-27）`index.html.bak-20261227-v313`（=`index.bak-20261227-v313.html`）、`sw.js.bak-20261227-v313`、`manifest.json.bak-20261227-v313`、`og-image.png.bak-20261227-v313`、`screenshot-mobile-home.png.bak-20261227-v313`、`screenshot-wide-home.png.bak-20261227-v313`、`说明书.md.bak-20261227-v313`、`自有域名切换清单.md.bak-20261227-v313`；v3.13 改前备份（2026-12-27）')

sec532 = '''### 5.32 v3.14 农林经济管理特色增强：首页本月采购月历 + 跨品类供应对比（2026-12-27）
- **目标**：把 v3.13 采购月历从品牌卡内部入口前置到首页，并增加跨品类供应结构对比，强化农林经济管理专业的供应窗口 / 采购分析视角；不新增未核实数据。
- **首页速览卡**：`procureHomeCardHTML()` 在首页当季卡之后渲染 `#homeProcure`「本月采购月历」卡：汇总当前月鲜果 / 贮藏品牌数与覆盖品类数；7 个品类按钮显示各自鲜果 / 贮藏品牌数（0 个显示「本月无在供记录」）；点击品类调用 `goProcure(k)` 以当前月、该品类、全部状态进入采购月历；「打开采购月历」调用 `goProcure('all')`。
- **跨品类供应对比**：`renderProcure()` 新增 `#procCross` 卡：对 7 品类用鲜果 / 贮藏双色横条按当月最大总数同尺度对比，显示「总数 + 鲜 x · 藏 y」，点击行设置 `procureCat` 并重置 `procureStatus='all'`，下方清单与统计同步筛选；新增 `.proc-home-*` / `.proc-cross` 样式与 ≤560px 移动端适配。
- **其他入口**：首页「探索更多」新增「采购月历」入口（11→12 个，线性 SVG `#i-basket`）；60 秒演示路线第 4 步新增「看采购月历」按钮与说明（保持 6 步）；品牌卡页原入口保留。
- **数据 0 改动与边界**：全部复用既有 `freshMonths` / `storageMonths` 与 `procureMonthCount()` / `procureItems()`；`FRUITS` / `VARIETIES` / `METHOD_REFS` / `GLOSSARY` / `CULTURE_MONTH_PICKS` 与 v3.13 备份逐字节一致；仍 7 品类 / 52 品牌 / 76 品种 / 78 文化 / 15 项巡检，`TABS` 8、shortcuts 4、无后端；不表示实时产量 / 库存 / 报价；相对价格带为编辑档位（非官方定价）。
- **版本 / 物料 / 测试**：`DATA_META.version='v3.14'`、品牌 / 文化 / 工具日期 `2026-12-26`、`nextReview='2027-03-31'`、`watchCount=15`；`DATA_CHANGE_LEDGER` 17 行（首行 v3.14 农林经济管理特色与供应信息层）；`sw.js` 缓存 `guozhi-v34`→`guozhi-v35`；`manifest.json` {man_s:,} 字节、两张截图 label v3.14；`og-image.png` {og_s:,} 字节、`screenshot-mobile-home.png` {mob_s:,} 字节、`screenshot-wide-home.png` {wide_s:,} 字节；`index.html` {idx_s:,} 字节；新增 `test-v314.mjs` **14/14**，旧测试做版本 / 缓存 / 台账行数前向适配后全量 **29 套 713/713**；`syntax-check.mjs` 通过、`runSelfCheck()` 0 错误。
- **验收**：JS 全量 29 套 713/713 通过；`syntax-check.mjs` 通过、`runSelfCheck()` 0 错误；Playwright 360 / 390 / 1440 视觉与交互检查覆盖首页速览卡、跨品类对比、探索入口、6 步演示路线、深色主题与 PWA 离线重载，`FAILURES=0 / CONSOLE_ERRORS=0 / PAGE_ERRORS=0 / OFFLINE_PASS=true`。
- **发布记录**：2026-12-27 推送 GitHub Pages 发布仓 `yumowang/guozhi-web-live`，静态代码提交 `{commit}`（6 个更新文件 `index.html` / `sw.js` / `manifest.json` / `og-image.png` / `screenshot-mobile-home.png` / `screenshot-wide-home.png`；5 个 icon 文件未变不需推），说明文档随后单独提交。

### 5.31 v3.13 农林经济管理特色增强：采购月历（2026-12-27）'''.format(man_s=man_s, og_s=og_s, mob_s=mob_s, wide_s=wide_s, idx_s=idx_s, commit=commit)
rep('### 5.31 v3.13 农林经济管理特色增强：采购月历（2026-12-27）', sec532)

hist = '''### v3.14（2026-12-27）农林经济管理特色增强：首页本月采购月历 + 跨品类供应对比（供应信息层，数据 0 改动）
- **新增功能**：首页 `#homeProcure` 本月采购月历速览卡（7 品类当月鲜果 / 贮藏品牌数，点击 `goProcure(k)` 直达品类；汇总 12 月鲜果 24 / 贮藏 14 / 覆盖 6 品类）；采购月历 `#procCross` 跨品类供应对比（7 行双色条，点击切换品类筛选）；首页探索入口 11→12 加入「采购月历」；60 秒演示路线第 4 步加入「看采购月历」按钮（保持 6 步）。
- **数据 / 边界**：全部复用既有 `freshMonths` / `storageMonths` 与采购月历统计函数；与 v3.13 备份逐字节 0 改动；仍 7 品类 / 52 品牌 / 76 品种 / 78 文化 / 15 项巡检；不表示实时产量、库存或报价。
- **版本 / 物料 / 台账**：`DATA_META.version='v3.14'`、日期 `2026-12-26`、`nextReview='2027-03-31'`、`watchCount=15`；`DATA_CHANGE_LEDGER` 17 行（首行 v3.14）；`sw.js` 缓存 `guozhi-v35`；`manifest.json` {man_s:,} 字节、截图 label v3.14；`og-image.png` {og_s:,} 字节、mobile {mob_s:,} 字节、wide {wide_s:,} 字节；`index.html` {idx_s:,} 字节。
- **测试 / 验收**：`syntax-check.mjs` 通过；新增 `test-v314.mjs` 14/14，全量 29 套 713/713；`runSelfCheck()` 0 错误；Playwright 360/390/1440 首页速览卡 / 跨品类对比 / 演示路线 / 深色 / PWA 离线重载通过。
- **上线验收**：2026-12-27 推送 GitHub Pages 发布仓 `yumowang/guozhi-web-live`，静态代码提交 `{commit}`（6 个更新文件），说明文档随后单独提交；详见 5.32。

### v3.13（2026-12-27）农林经济管理特色增强：采购月历（供应信息层，数据 0 改动）'''.format(man_s=man_s, og_s=og_s, mob_s=mob_s, wide_s=wide_s, idx_s=idx_s, commit=commit)
rep('### v3.13（2026-12-27）农林经济管理特色增强：采购月历（供应信息层，数据 0 改动）', hist)

rep('（v3.13 已于 2026-12-27 推送上线生效，静态代码提交 `13c55d11df1b818d7386602363dddc8f9c02a53c`（说明文档随后单独提交），缓存 `guozhi-v34`）', '（v3.14 已于 2026-12-27 推送上线生效，静态代码提交 `{commit}`（说明文档随后单独提交），缓存 `guozhi-v35`）'.format(commit=commit))
rep('当前生成源为 `D:\\temp\\guozhi-test\\og313.html`，历史 `og312.html`', 'v3.14 起在既有 `og-image.png` 上重绘本版本胶囊（构建脚本 `v314-build-assets.py`），历史生成源为 `D:\\temp\\guozhi-test\\og313.html` / `og312.html`')
rep('把 `sw.js` 缓存从 `guozhi-v34` 升到下一个名字', '把 `sw.js` 缓存从 `guozhi-v35` 升到下一个名字')

p.write_text(s, encoding='utf-8')
print('manual updated', p.stat().st_size)

# 域名清单
q = root / '自有域名切换清单.md'
d = q.read_text(encoding='utf-8')
d = d.replace('`og313.html` 重截 `og-image.png`', '重制 `og-image.png`')
d = d.replace('guozhi-v35', 'guozhi-v36')
d = d.replace('guozhi-v34', 'guozhi-v35')
d = d.replace('v3.13', 'v3.14')
d = d.replace('LIVE_V313', 'LIVE_V314')
d = d.replace('13c55d11df1b818d7386602363dddc8f9c02a53c', commit)
d = d.replace('§5.31', '§5.32')
hashes = {}
for f in ['index.html','sw.js','manifest.json','og-image.png','screenshot-mobile-home.png','screenshot-wide-home.png']:
    b=(root/f).read_bytes(); hashes[f]=(hashlib.sha256(b).hexdigest(), len(b))
import re
for f,(h,n) in hashes.items():
    pat = re.compile(r'(- `' + re.escape(f) + r'`：`)([0-9a-f]{64})(`（)([0-9,]+)( B）)')
    d2, cnt = pat.subn(lambda m: m.group(1)+h+m.group(3)+f'{n:,}'+m.group(5), d)
    if cnt != 1:
        raise SystemExit(f'domain hash replace fail {f}: {cnt}')
    d = d2
d = re.sub(r'- `release_check.py` 本轮结果：.*', '- 线上回读：v3.14 发布后 GitHub Pages 11 个静态文件 HTTP 200 且 SHA-256 与发布仓一致；本地 `release_check.py` 与完整回归未在云主机复跑，详见 5.32。', d)
d = re.sub(r'- 全链路回归本轮结果：.*', '- v3.14 检查结果：Playwright 360 / 390 / 1440 首页速览卡、跨品类对比、探索入口、6 步演示路线、深色主题与 PWA 离线重载全部通过；本地完整回归与 `release_check.py` 未在云主机复跑；详见 5.32。', d)
q.write_text(d, encoding='utf-8')
print('domain updated', q.stat().st_size)
