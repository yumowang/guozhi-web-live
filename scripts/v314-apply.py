from pathlib import Path

root = Path.cwd()
p = root / 'index.html'
s = p.read_text(encoding='utf-8')

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit(f'replace count {n} != {count}: {old[:80]}')
    s = s.replace(old, new)

def write_crlf(path, text):
    with open(path, 'w', encoding='utf-8', newline='\r\n') as f:
        f.write(text)

rep('>v3.13</small>', '>v3.14</small>')
rep("version:'v3.13',", "version:'v3.14',")
ledger_anchor = 'const DATA_CHANGE_LEDGER=[\n'
ledger_row = "  {date:'2026-12-27',ver:'v3.14',scope:'农林经济管理特色与供应信息层',target:'首页「本月采购月历」速览卡、采购月历「跨品类供应对比」、首页探索入口与 60 秒演示路线',change:'首页新增「本月采购月历」速览卡：按当前月份展示七品类鲜果应季 / 贮藏期品牌数，点击品类直达该品类采购月历，点击「打开采购月历」查看全部；采购月历页新增「跨品类供应对比」条形清单，按同一尺度对比七品类当月鲜果/贮藏品牌数，点击行切换品类筛选；首页探索更多新增「采购月历」入口，60 秒演示路线第 4 步增加「看采购月历」按钮与说明（保持 6 步）；全部复用既有 freshMonths / storageMonths 与采购月历统计函数，不新增顶部 tab，品牌 / 品种 / 文化 / 价格 / 来源与 15 项巡检清单 0 改动；sw.js 缓存升 guozhi-v35。',basis:'只做既有采购月历统计的入口前置与跨品类对比展示：当月鲜果/贮藏品牌数由 procureMonthCount() 从既有 freshMonths / storageMonths 按鲜果优先、同月同品牌不重复计数计算；相对价格带与 A 级依据沿用既有字段，不新增未核实数据，不表示实时产量、库存或报价。'},\n"
rep(ledger_anchor, ledger_anchor + ledger_row)

css_anchor = '/* 响应式微调 */'
css_new = '''/* v3.14：采购月历首页速览与跨品类供应对比（复用既有统计，不新增数据） */
.proc-home-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:12px}
.proc-home-item{appearance:none;font:inherit;text-align:left;display:flex;flex-direction:column;gap:4px;padding:10px 12px;border:1px solid var(--line);background:var(--bg);border-radius:12px;color:var(--ink2);cursor:pointer;min-width:0;transition:border-color .15s,box-shadow .15s}
.proc-home-item:hover{border-color:var(--brand);box-shadow:var(--shadow)}
.proc-home-item:focus-visible{outline:2px solid var(--brand);outline-offset:2px}
.proc-home-item .ph-top{display:flex;align-items:center;justify-content:space-between;gap:6px;min-width:0}
.proc-home-item .ph-name{font-size:12.5px;font-weight:700;color:var(--ink);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.proc-home-item .ph-n{font-size:11px;color:var(--brand);font-weight:700;white-space:nowrap}
.proc-home-item .ph-sub{font-size:11px;color:var(--ink3);line-height:1.4;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.proc-home-foot{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px 12px;margin-top:10px;font-size:11.5px;color:var(--ink3);line-height:1.65}
.proc-cross{display:flex;flex-direction:column;gap:6px;margin-top:12px}
.proc-xrow{appearance:none;font:inherit;width:100%;display:grid;grid-template-columns:84px minmax(48px,1fr) auto;align-items:center;gap:10px;padding:7px 8px;border:1px solid transparent;border-radius:10px;background:transparent;color:var(--ink2);cursor:pointer;text-align:left}
.proc-xrow:hover{background:var(--bg);border-color:var(--line)}
.proc-xrow:focus-visible{outline:2px solid var(--brand);outline-offset:2px}
.proc-xrow.on{background:var(--brand-soft);border-color:var(--brand)}
.proc-xrow .proc-xname{font-size:12px;font-weight:700;color:var(--ink);white-space:nowrap}
.proc-xrow .proc-xbars{display:flex;height:8px;border-radius:999px;background:var(--bg);border:1px solid var(--line);overflow:hidden;min-width:0}
.proc-xrow .proc-xbars i{display:block;height:100%}
.proc-xrow .proc-xbars .pf{background:var(--green)}
.proc-xrow .proc-xbars .ps{background:var(--brand)}
.proc-xrow .proc-xval{font-size:11.5px;color:var(--ink3);white-space:nowrap}
.proc-xrow .proc-xval b{font-size:12.5px;color:var(--ink)}
.proc-leg{display:flex;gap:12px;flex-wrap:wrap;font-size:11px;color:var(--ink3);margin-top:8px}
.proc-leg span{display:inline-flex;align-items:center;gap:4px}
.proc-leg i{display:inline-block;width:10px;height:6px;border-radius:2px}
.proc-leg .lf{background:var(--green)}
.proc-leg .ls{background:var(--brand)}
'''
rep(css_anchor, css_new + css_anchor)

style_end = '</style>'
if s.count(style_end) != 1:
    raise SystemExit('style end not unique')
mobile_css = '''@media (max-width:560px){
  .proc-home-grid{grid-template-columns:repeat(2,minmax(0,1fr))}
  .proc-xrow{grid-template-columns:72px minmax(36px,1fr) auto;gap:7px;padding:6px 4px}
  .proc-xrow .proc-xval small{font-size:10.5px}
}
'''
rep(style_end, mobile_css + style_end)

js_anchor = 'function procureState(b,m){'
js_new = '''function goProcure(cat){
  procureMonth=month;
  procureCat=(cat&&FRUITS[cat])?cat:'all';
  procureStatus='all';
  setView('procure');
}
function procureHomeCardHTML(){
  const mc=procureMonthCount(month,'all');
  const items=Object.keys(FRUITS).map(function(k){
    const f=FRUITS[k],c=procureMonthCount(month,k);
    const sub=c.total?('鲜果 '+c.fresh+' · 贮藏 '+c.storage):'本月无在供记录';
    return '<button type="button" class="proc-home-item" onclick="goProcure(\\''+k+'\\')" aria-label="'+escAttr(f.name+' '+month+' 月：鲜果 '+c.fresh+' 个，贮藏 '+c.storage+' 个')+'"><span class="ph-top"><span class="ph-name">'+f.emoji+' '+f.name+'</span><span class="ph-n">'+c.total+' 个</span></span><span class="ph-sub">'+sub+'</span></button>';
  }).join('');
  return '<div class="card" id="homeProcure"><h2>本月采购月历 <small>'+month+' 月 · 鲜果 '+mc.fresh+' / 贮藏 '+mc.storage+' · 覆盖 '+mc.cats+' 品类</small></h2>'
    +'<div class="proc-home-grid">'+items+'</div>'
    +'<div class="proc-home-foot"><span>按已收录品牌公开供应期整理，同一品牌按鲜果优先不重复计数；不代表实时产量或报价。</span><button type="button" class="btn ghost" onclick="goProcure(\\'all\\')">打开采购月历 ›</button></div></div>';
}
'''
rep(js_anchor, js_new + js_anchor)

home_anchor = "  +'<div class=\"season\"><div class=\"head\"><span class=\"month\">'+month+' 月 · '+mi.s+'</span><span class=\"badge\">当季</span></div><p>'+mi.l+'</p><div style=\"margin-top:10px\">'+sea+'</div></div>'\n"
rep(home_anchor, home_anchor + "  +procureHomeCardHTML()\n")

entry_anchor = "  +'<div class=\"entry\" role=\"button\" tabindex=\"0\" onclick=\"setView(\\'varieties\\')\"><div class=\"left\"><span class=\"ico\">'+svgIcon('leaf')+'</span><div><div class=\"t\">品种科普</div>"
entry_new = "  +'<div class=\"entry\" role=\"button\" tabindex=\"0\" onclick=\"goProcure(\\'all\\')\"><div class=\"left\"><span class=\"ico\">'+svgIcon('basket')+'</span><div><div class=\"t\">采购月历</div><div class=\"d\">按月、品类看产区供应：鲜果应季与贮藏期品牌数、相对价格带与 A 级依据，可复制当月清单</div></div></div><span class=\"go\">看供应 ›</span></div>'\n"
rep(entry_anchor, entry_new + entry_anchor)

demo_old = "+'<div class=\"demo-step\"><span class=\"demo-num\">4</span><div class=\"demo-body\"><div class=\"dt\">2-3 个品牌并排对比</div><div class=\"dd\">对比页叠加雷达图、专业指标与产业维度（供应窗口、依据类型、标准/公告），价格行旁可进入品牌详情做「总价优先、元/kg辅助」的价格自查。</div><div class=\"demo-actions\"><button class=\"btn ghost\" onclick=\"setView(\\'compare\\')\">打开品牌对比</button><button class=\"btn ghost\" onclick=\"setView(\\'brands\\')\">浏览品牌卡</button><button class=\"btn ghost\" onclick=\"goDetail(\\''+F().brands[0].id+'\\')\">看价格自查（'+F().brands[0].name+'）</button></div></div></div>'"
demo_new = "+'<div class=\"demo-step\"><span class=\"demo-num\">4</span><div class=\"demo-body\"><div class=\"dt\">2-3 个品牌并排对比</div><div class=\"dd\">对比页叠加雷达图、专业指标与产业维度（供应窗口、依据类型、标准/公告），价格行旁可进入品牌详情做「总价优先、元/kg辅助」的价格自查；想按月看产区供应可打开「采购月历」，按品类对比鲜果应季与贮藏期。</div><div class=\"demo-actions\"><button class=\"btn ghost\" onclick=\"setView(\\'compare\\')\">打开品牌对比</button><button class=\"btn ghost\" onclick=\"setView(\\'brands\\')\">浏览品牌卡</button><button class=\"btn ghost\" onclick=\"goDetail(\\''+F().brands[0].id+'\\')\">看价格自查（'+F().brands[0].name+'）</button><button class=\"btn ghost\" onclick=\"goProcure(\\'all\\')\">看采购月历</button></div></div></div>'"
rep(demo_old, demo_new)

proc_anchor = "  const mc=procureMonthCount(m,cat);\n  const groups=procureItems(m,cat,stFilter);"
proc_new = """  const monthCats={};let maxCat=1;
  Object.keys(FRUITS).forEach(function(k){monthCats[k]=procureMonthCount(m,k);if(monthCats[k].total>maxCat)maxCat=monthCats[k].total;});
  const crossRows=Object.keys(FRUITS).map(function(k){
    const f=FRUITS[k],c=monthCats[k];
    const wf=Math.round(c.fresh/maxCat*100),ws=Math.round(c.storage/maxCat*100);
    return '<button type="button" class="proc-xrow'+(cat===k?' on':'')+'" aria-pressed="'+(cat===k)+'" aria-label="'+escAttr(f.name+'：鲜果 '+c.fresh+' 个，贮藏 '+c.storage+' 个')+'" onclick="procureCat=\\''+k+'\\';procureStatus=\\'all\\';render()"><span class="proc-xname">'+f.emoji+' '+f.name+'</span><span class="proc-xbars" aria-hidden="true"><i class="pf" style="width:'+wf+'%"></i><i class="ps" style="width:'+ws+'%"></i></span><span class="proc-xval"><b>'+c.total+'</b> <small>鲜 '+c.fresh+' · 藏 '+c.storage+'</small></span></button>';
  }).join('');
  const mc=procureMonthCount(m,cat);
  const groups=procureItems(m,cat,stFilter);"""
rep(proc_anchor, proc_new)

proc_card_anchor = "+'<div class=\"card\"><h2>全年供应概览 <small>当月在供品牌数 · 鲜果 + 贮藏</small></h2><div class=\"proc-overview\">'+monthBtns+'</div><p class=\"proc-boundary\">数字为当月有供应记录的已收录品牌数（同一品牌按鲜果优先归类，不重复计数）；'+(cat==='all'?'当前为全部品类':('当前为'+FRUITS[cat].name))+'。</p></div>'\n"
proc_card_new = proc_card_anchor + "  +'<div class=\"card\" id=\"procCross\"><h2>'+m+' 月跨品类供应对比 <small>鲜果 / 贮藏品牌数</small></h2><div class=\"proc-cross\">'+crossRows+'</div><div class=\"proc-leg\"><span><i class=\"lf\"></i>鲜果应季</span><span><i class=\"ls\"></i>贮藏期</span></div><p class=\"proc-boundary\">按同一尺度对比当月各品类在供品牌数；点击品类可筛选下方清单。</p></div>'\n"
rep(proc_card_anchor, proc_card_new)

write_crlf(p, s)
print('index written', p.stat().st_size)

swp = root / 'sw.js'
sw = swp.read_text(encoding='utf-8')
if "const CACHE = 'guozhi-v34';" not in sw:
    raise SystemExit('sw cache anchor missing')
sw = sw.replace("const CACHE = 'guozhi-v34';", "const CACHE = 'guozhi-v35';")
write_crlf(swp, sw)
print('sw written', swp.stat().st_size)

mp = root / 'manifest.json'
man = mp.read_text(encoding='utf-8')
if man.count('（v3.13）') != 2:
    raise SystemExit('manifest labels count != 2: ' + str(man.count('（v3.13）')))
man = man.replace('（v3.13）', '（v3.14）')
write_crlf(mp, man)
print('manifest written', mp.stat().st_size)
