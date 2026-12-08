#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
把 _src/single.html（单文件哈希路由版）拆成多页静态站点。

产物（仓库根目录，即 GitHub Pages 根）：
  index.html services/index.html legal/... guides/... about/... privacy/...
  en/index.html en/services/index.html ...
  assets/site.css assets/site.js sitemap.xml robots.txt 404.html

用法：python3 build.py [--rebuild-dumps]
"""
import os, re, sys, json, posixpath, subprocess, html

HERE = os.path.dirname(os.path.abspath(__file__))
SINGLE = os.path.join(HERE, "_src", "single.html")
DUMP_TPL = os.path.join(HERE, "_src", "dump-{lang}.html")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
BASE = "https://ziwugroup.com"

LANGS = ["zh", "en"]
PAGES = ["home", "services", "legal", "guides", "about", "privacy"]

META = {
    "home": {
        "zh": ("子午企业服务 · 财税 · 法律 · 知识产权 | ZIWU / MERIDIAN",
               "子午企业服务（苏州）有限公司：面向有进出口权的外贸企业与小型制造企业，提供代理记账、出口退税、汇算清缴、合同审查与商标专利。"),
        "en": ("Meridian Corporate Services · Accounting, Tax and Legal | Suzhou",
               "Meridian Corporate Services (Suzhou) Co., Ltd. Bookkeeping, export tax refund, annual filing, contracts, trademarks and patents for exporters and small manufacturers in Suzhou."),
    },
    "services": {
        "zh": ("服务清单｜代理记账 · 出口退税 · 汇算清缴 · 设立与注销｜子午企业服务",
               "按阶段列出的服务清单与价格：建账、日常记账、出口退税、汇算清缴、变更与注销、专项加购，月费与按件价目公开。"),
        "en": ("Services | Bookkeeping, Export Tax Refund, Annual Filing | Meridian",
               "Services and prices by stage: set-up, monthly bookkeeping, export tax refund, annual filing, changes and deregistration, plus add-on projects."),
    },
    "legal": {
        "zh": ("法律与知识产权｜合同审查 · 债权 · 用工 · 商标 · 专利｜子午企业服务",
               "合同审查、应收账款催收、用工制度、商标注册与专利著作权登记，与财税事项在同一张时间表上推进。"),
        "en": ("Legal and IP | Contracts, Receivables, Employment, Trademarks | Meridian",
               "Contract review, receivables, employment policies, trademark and patent filing, scheduled together with your accounting calendar."),
    },
    "guides": {
        "zh": ("办事指南｜出口退税 · 研发加计 · 发票与税负 · 注销｜子午企业服务",
               "四篇办事指南：出口退税全流程、研发费用加计扣除、发票与税负、公司注销，写清材料、时点与常见卡点。"),
        "en": ("Guides | Export Refund, R&D Deduction, Invoicing, Deregistration | Meridian",
               "Four practical guides: export tax refund, R&D super-deduction, invoicing and tax burden, company deregistration."),
    },
    "about": {
        "zh": ("关于子午｜主体 · 做法 · 团队 · 边界｜子午企业服务",
               "子午企业服务（苏州）有限公司的主体信息、做事方式、团队分工与业务边界，以及我们不做哪些客户。"),
        "en": ("About Meridian | Entity, Method, Team, Scope",
               "Who we are, how we work, who does what, and the engagements we do not take."),
    },
    "privacy": {
        "zh": ("隐私与条款｜资料怎么收、怎么存、谁能看｜子午企业服务",
               "我们收集哪些资料、用于什么、存在哪里、谁能看到，以及服务条款与责任边界。"),
        "en": ("Privacy and Terms | How We Collect and Hold Your Data | Meridian",
               "What we collect, why, where it is stored, who can see it, and the terms of engagement."),
    },
}

NAV_CLASS = {"services": "nav-list", "legal": "drop-t", "guides": "nav-guides", "about": "nav-about"}


def page_dir(page, lang):
    return ("en/" if lang == "en" else "") + ("" if page == "home" else page + "/")


def prefix_for(page, lang):
    p = posixpath.relpath(".", page_dir(page, lang).rstrip("/") or ".")
    return "" if p == "." else p + "/"


def url_for(page, lang, prefix):
    d = page_dir(page, lang)
    return (prefix + d) if d else (prefix or "./")


def canonical(page, lang):
    return BASE + "/" + page_dir(page, lang)


# ---------- 抓取执行完 JS 的 DOM ----------
def dump(lang):
    path = DUMP_TPL.format(lang=lang)
    if "--rebuild-dumps" in sys.argv or not os.path.exists(path):
        frag = "#home-en" if lang == "en" else "#home"
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-sandbox",
                        "--virtual-time-budget=4000", "--dump-dom",
                        "file://%s%s" % (SINGLE, frag)],
                       stdout=open(path, "w", encoding="utf-8"),
                       stderr=subprocess.DEVNULL, check=True)
    return open(path, encoding="utf-8").read()


def slice_between(s, start_pat, end_pat):
    i = s.find(start_pat)
    j = s.find(end_pat, i)
    return s[i:j]


def parts(dom):
    """header / footer / views 的原始 HTML 片段（不做 DOM 往返，避免 SVG 被改写）"""
    header = slice_between(dom, "<header", "</header>") + "</header>"
    footer = slice_between(dom, "<footer", "</footer>") + "</footer>"
    pat = re.compile(r'<(div|section)[^>]*id="v-(%s)"[^>]*>' % "|".join(PAGES))
    hits = list(pat.finditer(dom))
    views = {}
    for i, m in enumerate(hits):
        name, tag = m.group(2), m.group(1)
        start = m.end()
        end = hits[i + 1].start() if i + 1 < len(hits) else dom.find("</main>", start)
        chunk = dom[start:end].rstrip()
        close = "</%s>" % tag
        if chunk.endswith(close):
            chunk = chunk[: -len(close)].rstrip()
        views[name] = chunk
    return header, footer, views


ATTR = r'\s%s\s*=\s*"([^"]*)"'


def get_attr(attrs, name):
    m = re.search(ATTR % name, attrs)
    return m.group(1) if m else None


def ids_of(fragment):
    return set(re.findall(r'\bid="([^"]+)"', fragment))


def fix_links(fragment, page, lang, prefix, ids_by_page):
    cur_ids = ids_by_page[page]

    def repl(m):
        attrs = m.group(1)
        href = get_attr(attrs, "href")
        jump = get_attr(attrs, "data-jump")
        stage = get_attr(attrs, "data-stage-link")
        # 清掉多页后无用的属性
        attrs = re.sub(r'\sdata-(?:i18n(?:-html)?|jump|stage-link|stage)\s*=\s*"[^"]*"', "", attrs)
        if href is None or not href.startswith("#"):
            return "<a" + attrs + ">"
        target = href[1:]
        dest, frag = None, target

        if jump:
            dest = jump
        elif stage:
            dest = "services"
        elif target == "top" or target in cur_ids:
            dest, frag = page, target
        elif target in PAGES:
            dest, frag = target, ""
        else:
            for p in PAGES:
                if target in ids_by_page[p]:
                    dest = p
                    break
            if dest is None:
                dest, frag = "home", ""

        if frag and frag != "top" and frag not in ids_by_page.get(dest, set()):
            frag = ""
        if dest == page:
            new = ("#" + frag) if frag else "./"
        else:
            new = url_for(dest, lang, prefix) + (("#" + frag) if frag else "")
        if re.search(ATTR % "href", attrs):
            attrs = re.sub(ATTR % "href", ' href="%s"' % new, attrs, count=1)
        else:
            attrs = ' href="%s"' % new + attrs
        return "<a" + attrs + ">"

    return re.sub(r"<a\b([^>]*)>", repl, fragment, flags=re.I)


def strip_i18n(s):
    s = re.sub(r'\sdata-i18n(?:-html)?\s*=\s*"[^"]*"', "", s)
    s = re.sub(r'\sdata-(?:jump|stage-link|stage)\s*=\s*"[^"]*"', "", s)
    return s


def mark_active(header, page):
    cls = NAV_CLASS.get(page)
    if not cls:
        return header
    return re.sub(r'class="([^"]*\b%s\b[^"]*)"' % cls,
                  lambda m: 'class="%s on"' % m.group(1) if "on" not in m.group(1).split() else m.group(0),
                  header, count=1)


def swap_lang_button(header, page, lang, prefix):
    other = "en" if lang == "zh" else "zh"
    href = url_for(page, other, prefix)
    label = '<span>&#127482;&#127480;</span><span>English</span>' if lang == "zh" \
        else '<span>&#127464;&#127475;</span><span>中文</span>'
    new = '<a class="lang" href="%s" hreflang="%s" rel="alternate">%s</a>' % (
        href, "en" if other == "en" else "zh-CN", label)
    return re.sub(r'<button[^>]*id="langBtn"[^>]*>.*?</button>', new, header, flags=re.S)


def strip_tags(x):
    return html.unescape(re.sub(r"<[^>]+>", " ", x)).replace("\xa0", " ").strip()


def faq_pairs(fragment):
    out = []
    for m in re.finditer(r'<button class="faq-q"><span[^>]*>(.*?)</span><i>\+</i></button>'
                         r'<div class="faq-a">(.*?)</div>', fragment, re.S):
        q, a = strip_tags(m.group(1)), strip_tags(m.group(2))
        if q and a:
            out.append((q, a))
    return out


def ld_home(lang):
    pairs = faq_pairs(DATA[lang][2]["home"])
    faq = {"@context": "https://schema.org", "@type": "FAQPage",
           "mainEntity": [{"@type": "Question", "name": q,
                           "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in pairs]}
    svc = {"@context": "https://schema.org", "@type": "AccountingService",
           "name": "子午企业服务（苏州）有限公司",
           "alternateName": "Meridian Corporate Services (Suzhou) Co., Ltd.",
           "url": BASE, "email": "service@ziwugroup.com", "telephone": "+86-176-2501-8006",
           "address": {"@type": "PostalAddress", "streetAddress": "扬富路 11 号 W02 幢 9 楼 901-133 室",
                       "addressLocality": "苏州", "addressRegion": "江苏", "postalCode": "215000",
                       "addressCountry": "CN"},
           "areaServed": ["苏州", "无锡", "常州", "上海"], "priceRange": "¥300-2500/月"}
    return [svc, faq]


def ld_crumb(page, lang):
    names = {"services": ("服务清单", "Services"), "legal": ("法律与知识产权", "Legal & IP"),
             "guides": ("办事指南", "Guides"), "about": ("关于", "About"),
             "privacy": ("隐私与条款", "Privacy & Terms")}
    nm = names[page][0 if lang == "zh" else 1]
    home = "首页" if lang == "zh" else "Home"
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": home, "item": BASE + "/"},
                {"@type": "ListItem", "position": 2, "name": nm, "item": canonical(page, lang)}]}


def head_for(page, lang, prefix):
    zh_url, en_url = canonical(page, "zh"), canonical(page, "en")
    title, desc = META[page][lang]
    blocks = ld_home(lang) if page == "home" else [ld_crumb(page, lang)]
    ld = "".join('<script type="application/ld+json">%s</script>\n'
                 % json.dumps(b, ensure_ascii=False) for b in blocks)
    og_alt = "子午企业服务 · ZIWU / MERIDIAN" if lang == "zh" else "Meridian Corporate Services · Suzhou"
    return (
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        "<title>%s</title>\n"
        '<meta name="description" content="%s">\n'
        '<meta name="theme-color" content="#1C2A31">\n'
        '<link rel="canonical" href="%s">\n'
        '<link rel="alternate" hreflang="zh-CN" href="%s">\n'
        '<link rel="alternate" hreflang="en" href="%s">\n'
        '<link rel="alternate" hreflang="x-default" href="%s">\n'
        '<meta property="og:type" content="website">\n'
        '<meta property="og:site_name" content="%s">\n'
        '<meta property="og:title" content="%s">\n'
        '<meta property="og:description" content="%s">\n'
        '<meta property="og:url" content="%s">\n'
        '<meta property="og:locale" content="%s">\n'
        '<meta property="og:image" content="%s/assets/og-image.png">\n'
        '<meta property="og:image:width" content="1200">\n'
        '<meta property="og:image:height" content="630">\n'
        '<meta property="og:image:alt" content="%s">\n'
        '<meta name="twitter:card" content="summary_large_image">\n'
        "%s"
        '<link rel="preconnect" href="https://miaoda.feishu.cn" crossorigin>\n'
        '<link rel="stylesheet" href="%sassets/site.css">\n'
        '<link rel="icon" href="data:image/svg+xml,%s">\n'
    ) % (
        html.escape(title, quote=True), html.escape(desc, quote=True),
        canonical(page, lang), zh_url, en_url, zh_url,
        "子午企业服务 ZIWU / MERIDIAN" if lang == "zh" else "Meridian Corporate Services ZIWU / MERIDIAN",
        html.escape(title, quote=True), html.escape(desc, quote=True),
        canonical(page, lang),
        "zh_CN" if lang == "zh" else "en_US",
        BASE, html.escape(og_alt, quote=True),
        ld, prefix,
        "%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 32 32%27%3E%3Crect width=%2732%27 height=%2732%27 fill=%27%23A2312C%27/%3E%3Ctext x=%2716%27 y=%2722%27 font-size=%2716%27 text-anchor=%27middle%27 fill=%27%23FFFDF8%27%3E%E5%AD%90%3C/text%3E%3C/svg%3E",
    )


EXTRA_CSS = """
/* ---- 费用示例 ---- */
.feex{margin-top:64px;padding-top:40px;border-top:1px solid var(--line)}
.feex-t td:nth-child(1){width:30%}.feex-t td:nth-child(2){width:30%}.feex-t td:nth-child(3){width:40%;font-size:12.5px;color:var(--grey-2)}
.feex-t td:nth-child(3) b{display:block;font-family:var(--en);font-size:17px;color:var(--ink);margin-bottom:5px;letter-spacing:.02em}
.feex-n{margin-top:14px;font-size:11.5px;color:var(--grey);line-height:1.9}

/* ---- 费用示例（深色区块内） ---- */
.price .feex{border-top-color:rgba(237,231,218,.18)}
.price .feex .num{color:#E5B3AF}
.price .feex .cal th{color:#F7F4ED;border-bottom-color:rgba(237,231,218,.25);font-weight:400}
.price .feex .cal td{color:rgba(247,244,237,.72);border-bottom-color:rgba(237,231,218,.1)}
.price .feex .cal td:first-child{color:#F7F4ED;font-family:var(--serif);font-size:13.5px;letter-spacing:.03em}
.price .feex .cal td:nth-child(2){color:rgba(247,244,237,.78);font-family:inherit;font-size:13px}
.price .feex .cal td:nth-child(3){color:rgba(247,244,237,.55)}
.price .feex .feex-t td:nth-child(3) b{color:#F7F4ED;font-size:18px}
.price .feex .feex-n{color:rgba(247,244,237,.42)}
@media(max-width:760px){.price .feex .cal tr{border-bottom-color:rgba(237,231,218,.12)}
  .feex-t td:nth-child(1),.feex-t td:nth-child(2),.feex-t td:nth-child(3){width:100%}
  .feex-t td:nth-child(3) b{font-size:17px;margin:6px 0 4px}
  .rel a{padding:13px 0}
  .byline{gap:4px 14px;font-size:11px}}

/* ---- 署名 / 接着看 ---- */
.byline{display:flex;flex-wrap:wrap;gap:6px 22px;margin-top:20px;font-size:11.5px;color:var(--grey);letter-spacing:.04em}
.byline span{position:relative}
.rel{margin:56px 0 18px;padding-top:30px;border-top:1px solid var(--line);display:grid;gap:0}
.rel .k{display:block;font-family:var(--serif);font-size:13px;letter-spacing:.06em;color:var(--ink);margin-bottom:6px}
.rel a{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 16px;padding:15px 0;border-bottom:1px solid var(--line-2);text-decoration:none}
.rel a b{font-family:var(--serif);font-weight:400;font-size:15px;color:var(--ink);letter-spacing:.04em}
.rel a span{font-size:12.5px;color:var(--grey)}
.rel a:hover b{color:var(--red)}

/* ---- multipage ---- */
a.lang{text-decoration:none;display:inline-flex}
.navlinks a.on::after{right:0}
.faq-a{overflow:hidden}
@media(max-width:420px){.nav-in{gap:10px}.nav-right{gap:12px}.lang{font-size:12px;padding:6px 9px}.brand-txt b{font-size:15px}}

/* ---- 面包屑 ---- */
.crumb{background:var(--bone);border-bottom:1px solid var(--line-2)}
.crumb .wrap{display:flex;align-items:center;gap:8px;padding:13px 28px;font-size:12px;color:var(--grey-2);letter-spacing:.02em}
.crumb a{color:var(--grey-2)}
.crumb a:hover{color:var(--red)}
.crumb i{font-style:normal;opacity:.5}
.crumb b{font-weight:400;color:var(--ink-2)}

/* ---- 申报日历 ---- */
.cal-sec{margin-top:70px;padding-top:44px;border-top:1px solid var(--line)}
.cal{width:100%;border-collapse:collapse;margin-top:6px;font-size:13.5px;table-layout:fixed}
.cal th:nth-child(1),.cal td:nth-child(1){width:30%}
.cal th:nth-child(2),.cal td:nth-child(2){width:22%}
.cal th:nth-child(3),.cal td:nth-child(3){width:48%}
.cal th{text-align:left;font-family:var(--serif);font-size:12px;letter-spacing:.1em;color:var(--ink);font-weight:600;padding:0 16px 11px 0;border-bottom:1px solid var(--line)}
.cal td{padding:15px 16px 15px 0;border-bottom:1px solid var(--line-2);color:var(--ink-2);line-height:1.75;vertical-align:top}
.cal td:first-child{color:var(--ink)}
.cal td:nth-child(2){color:var(--red);font-family:var(--en-sans);font-size:13px}
.cal td:nth-child(3){font-size:12.5px;color:var(--grey)}
@media(max-width:760px){
  .cal thead{display:none}
  .cal,.cal tbody,.cal tr,.cal td{display:block;width:100%}
  .cal tr{border-bottom:1px solid var(--line);padding:14px 0}
  .cal td{border:none;padding:0 0 4px}
  .cal td:nth-child(2){white-space:normal;margin:2px 0 6px}
}

/* ---- 初次接洽准备 ---- */
.prep{margin-top:26px;border-top:1px solid var(--line);padding-top:20px}
.prep .k{display:block;font-family:var(--serif);font-size:13px;letter-spacing:.06em;color:var(--ink)}
.prep ol{list-style:none;margin:12px 0 0;padding:0}
.prep li{display:flex;gap:12px;padding:10px 0;border-bottom:1px dotted var(--line);font-size:13px;line-height:1.7}
.prep li b{flex:none;width:112px;font-weight:400;color:var(--ink)}
.prep li span{color:var(--grey)}
.prep .hint{margin-top:12px;font-size:12px;color:var(--grey-2);line-height:1.8}
@media(max-width:560px){.prep li{flex-direction:column;gap:3px}.prep li b{width:auto}}

/* ---- 移动端固定联系条 ---- */
.mbar{display:none}
@media(max-width:960px){
  .mbar{display:flex;position:fixed;left:0;right:0;bottom:0;z-index:70;gap:10px;
        background:rgba(255,253,248,.96);backdrop-filter:blur(6px);border-top:1px solid var(--line);
        padding:9px 14px calc(9px + env(safe-area-inset-bottom))}
  .mbar a{flex:1;text-align:center;padding:11px 0;font-size:13.5px;color:var(--ink);border:1px solid var(--line)}
  .mbar a.p{background:var(--ink);border-color:var(--ink);color:#fff}
  body{padding-bottom:66px}
}

/* ---- 可访问性与打印 ---- */
:focus-visible{outline:2px solid var(--red);outline-offset:3px}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}html{scroll-behavior:auto}}
@media print{.nav,.mbar,.crumb,.sv-band,.cta-row,.mega{display:none!important}body{background:#fff;padding:0}section{padding:18px 0!important;break-inside:avoid}}
"""

CRUMB_NAME = {"services": ("服务清单", "Services"), "legal": ("法律与知识产权", "Legal & IP"),
              "guides": ("办事指南", "Guides"), "about": ("关于", "About"),
              "privacy": ("隐私与条款", "Privacy & Terms")}

CAL = {}
CAL["zh"] = """<div class="cal-sec">
        <div class="sec-head">
          <div><span class="num">申报日历</span><h2 style="margin-top:10px">一年里哪些日子不能错过</h2></div>
          <p class="note">按苏州工业园区常见口径整理，遇法定节假日顺延；以电子税务局与社保经办机构的当期公告为准。</p>
        </div>
        <table class="cal">
          <thead><tr><th>事项</th><th>期限</th><th>容易踩的坑</th></tr></thead>
          <tbody>
            <tr><td>增值税及附加税费（一般纳税人）</td><td>次月 15 日内</td><td>进项发票晚到当月抵不掉，别攒到年底一起勾选</td></tr>
            <tr><td>增值税（小规模纳税人）</td><td>季度终了 15 日内</td><td>按月还是按季以税种核定为准，中途也会变</td></tr>
            <tr><td>企业所得税季度预缴</td><td>季度终了 15 日内</td><td>和增值税同一批报，只报增值税会漏掉这一项</td></tr>
            <tr><td>工资个税代扣代缴</td><td>次月 15 日内</td><td>新员工当月没进名单，次月补报要写说明</td></tr>
            <tr><td>社保、公积金增减员</td><td>次月申报期内</td><td>跨月补缴要走线下；断缴影响落户、购房资格</td></tr>
            <tr><td>企业所得税汇算清缴</td><td>次年 5 月 31 日前</td><td>有亏损弥补、研发加计的，提前一个月备料</td></tr>
            <tr><td>工商年报</td><td>每年 6 月 30 日前</td><td>逾期进经营异常名录，移出还要走一遍流程</td></tr>
            <tr><td>出口退税申报</td><td>无月度硬截止</td><td>单证齐套的当月报掉；跨年单证在次年 4 月申报期前处理完</td></tr>
          </tbody>
        </table>
      </div>"""
CAL["en"] = """<div class="cal-sec">
        <div class="sec-head">
          <div><span class="num">Filing calendar</span><h2 style="margin-top:10px">The dates that cannot slip</h2></div>
          <p class="note">Based on common practice in Suzhou Industrial Park. Deadlines move to the next working day after public holidays; the e-tax bureau notice for the period governs.</p>
        </div>
        <table class="cal">
          <thead><tr><th>Item</th><th>Deadline</th><th>Where it goes wrong</th></tr></thead>
          <tbody>
            <tr><td>VAT and surcharges (general taxpayer)</td><td>By the 15th of the next month</td><td>Input invoices that arrive late cannot be credited that month; do not leave them all to December</td></tr>
            <tr><td>VAT (small-scale taxpayer)</td><td>By the 15th after quarter end</td><td>Monthly or quarterly follows your tax registration and can change mid-year</td></tr>
            <tr><td>Corporate income tax prepayment</td><td>By the 15th after quarter end</td><td>Filed with VAT; filing VAT alone does not cover it</td></tr>
            <tr><td>Payroll individual income tax</td><td>By the 15th of the next month</td><td>A new hire missing from the roster needs a written explanation when filed late</td></tr>
            <tr><td>Social insurance and housing fund changes</td><td>Within the next month's window</td><td>Back payments across months go offline; a break affects settlement and purchase eligibility</td></tr>
            <tr><td>Annual corporate income tax settlement</td><td>By 31 May of the next year</td><td>Loss carry-forward and R&amp;D super-deduction need the file a month early</td></tr>
            <tr><td>Annual business registration report</td><td>By 30 June each year</td><td>Miss it and you enter the abnormal operations list; removal takes a procedure</td></tr>
            <tr><td>Export tax refund filing</td><td>No fixed monthly deadline</td><td>File in the month the documents are complete; clear cross-year files before the April window</td></tr>
          </tbody>
        </table>
      </div>"""

PREP = {}
PREP["zh"] = """<div class="prep">
          <span class="k">第一次接触，带这三样</span>
          <ol>
            <li><b>营业执照</b><span>拍照就行，不用带原件。</span></li>
            <li><b>最近三个月申报表</b><span>或者账套备份，能看出做什么行业、票怎么开。</span></li>
            <li><b>最近一次对公流水</b><span>看收付节奏，比听描述准。</span></li>
          </ol>
          <p class="hint">手上没有也不要紧，先说清情况，我们判断要不要往下走。</p>
        </div>"""
PREP["en"] = """<div class="prep">
          <span class="k">For a first conversation, bring three things</span>
          <ol>
            <li><b>Business licence</b><span>A photo is enough; no original needed.</span></li>
            <li><b>Last three months of filings</b><span>Or a bookkeeping backup, which shows the trade and how invoices are issued.</span></li>
            <li><b>Latest company bank statement</b><span>The payment rhythm tells us more than a description does.</span></li>
          </ol>
          <p class="hint">If you do not have them yet, tell us the situation first and we will say whether it is worth going further.</p>
        </div>"""


FEEEX = {}
FEEEX["zh"] = """<div class="feex">
        <div class="sec-head">
          <div><span class="num">费用怎么算</span><h2 style="margin-top:10px">三档常见情形，先自己对一遍</h2></div>
          <p class="note">月费由四件事决定：纳税人身份、票据量、主体数量、有没有出口。下面是最常见的三种组合，对不上，打电话把你的数说一下，我们按你的数算。</p>
        </div>
        <table class="cal feex-t">
          <thead><tr><th>情形</th><th>你的数</th><th>月费落位 / 另外要算的</th></tr></thead>
          <tbody>
            <tr><td>贸易公司 · 小规模纳税人</td><td>月开票 40 张左右，无进出口</td><td><b>¥300–500</b><br>年报 ¥300–600；小规模一般不另收汇算</td></tr>
            <tr><td>制造企业 · 一般纳税人</td><td>月票据约 120 张，两条产品线</td><td><b>¥800–1,500</b><br>汇算 ¥1,000–3,000；有研发另计 ¥2,000–6,000</td></tr>
            <tr><td>外贸出口 · 一般纳税人</td><td>年出口 800 万，每月单证约 25 套</td><td><b>¥1,500–2,500</b><br>退税申报 ¥300–800/票，或按退税额 0.8–1.5%</td></tr>
          </tbody>
        </table>
        <p class="feex-n">以上为不含税报价区间，实际按体检结果定。开票超份数、补账、外勤另计，明细见下表。</p>
      </div>"""
FEEEX["en"] = """<div class="feex">
        <div class="sec-head">
          <div><span class="num">How the fee is built</span><h2 style="margin-top:10px">Three common cases, check your own numbers</h2></div>
          <p class="note">Four things set the monthly fee: taxpayer status, document volume, number of entities and whether you export. Below are the three most common combinations. If yours does not match, call with your figures and we will quote against them.</p>
        </div>
        <table class="cal feex-t">
          <thead><tr><th>Situation</th><th>Your numbers</th><th>Where the monthly fee lands / extras</th></tr></thead>
          <tbody>
            <tr><td>Trading company · small-scale taxpayer</td><td>About 40 invoices a month, no imports or exports</td><td><b>¥300–500</b><br>Annual report ¥300–600; no separate settlement fee at this scale</td></tr>
            <tr><td>Manufacturer · general taxpayer</td><td>About 120 documents a month, two product lines</td><td><b>¥800–1,500</b><br>Settlement ¥1,000–3,000; R&amp;D claim ¥2,000–6,000 if applicable</td></tr>
            <tr><td>Exporter · general taxpayer</td><td>¥8m exports a year, about 25 document sets a month</td><td><b>¥1,500–2,500</b><br>Refund filing ¥300–800 per set, or 0.8–1.5% of the refund</td></tr>
          </tbody>
        </table>
        <p class="feex-n">Ranges exclude tax and are set after the diagnostic. Excess invoicing, backlog work and site visits are charged separately, as listed below.</p>
      </div>"""

BYLINE = {}
BYLINE["zh"] = '<div class="byline"><span>编写：子午财税团队</span><span>最近更新：2026 年 12 月</span><span>口径：苏州工业园区</span></div>'
BYLINE["en"] = '<div class="byline"><span>Written by the Meridian tax team</span><span>Last updated December 2026</span><span>Basis: Suzhou Industrial Park practice</span></div>'

REL = {}
REL["zh"] = """<div class="rel">
        <span class="k">接着看</span>
        <a href="{p}services/"><b>服务清单</b><span>设立到退出，五个阶段各做什么</span></a>
        <a href="{p}#pricing"><b>费用怎么算</b><span>三档常见情形，先对一遍你的数</span></a>
        <a href="{p}about/"><b>执业与边界</b><span>谁做账、谁复核、我们不接什么</span></a>
      </div>"""
REL["en"] = """<div class="rel">
        <span class="k">Next</span>
        <a href="{p}en/services/"><b>Service list</b><span>Formation to exit, five stages</span></a>
        <a href="{p}en/#pricing"><b>How the fee is built</b><span>Three common cases to check against</span></a>
        <a href="{p}en/about/"><b>Practice and limits</b><span>Who prepares, who reviews, what we decline</span></a>
      </div>"""

def crumb(page, lang, prefix):
    if page == "home":
        return ""
    nm = CRUMB_NAME[page][0 if lang == "zh" else 1]
    home = "首页" if lang == "zh" else "Home"
    return ('<nav class="crumb" aria-label="breadcrumb"><div class="wrap">'
            '<a href="%s">%s</a><i>/</i><b>%s</b></div></nav>\n'
            % (url_for("home", lang, prefix), home, nm))


def mbar(lang):
    if lang == "zh":
        return ('<div class="mbar"><a class="p" href="tel:+8617625018006">打电话</a>'
                '<a href="mailto:service@ziwugroup.com">发邮件</a></div>\n')
    return ('<div class="mbar"><a class="p" href="tel:+8617625018006">Call</a>'
            '<a href="mailto:service@ziwugroup.com">Email</a></div>\n')


def main():
    global DATA
    if not os.path.exists(SINGLE):
        sys.exit("缺少 _src/single.html")
    DATA = {lang: parts(dump(lang)) for lang in LANGS}
    ids_by_page = {lang: {p: ids_of(DATA[lang][2][p]) for p in PAGES} for lang in LANGS}

    css = slice_between(open(SINGLE, encoding="utf-8").read(), "<style>", "</style>")[7:] + EXTRA_CSS
    os.makedirs(os.path.join(HERE, "assets"), exist_ok=True)
    open(os.path.join(HERE, "assets", "site.css"), "w", encoding="utf-8").write(css)
    open(os.path.join(HERE, "assets", "site.js"), "w", encoding="utf-8").write(JS)

    written = 0
    for lang in LANGS:
        header_raw, footer_raw, views = DATA[lang]
        for page in PAGES:
            prefix = prefix_for(page, lang)
            header = mark_active(swap_lang_button(header_raw, page, lang, prefix), page)
            if lang == "en":
                header = re.sub(r'(<button[^>]*id="burger"[^>]*>)\s*菜单\s*(</button>)', r'\1Menu\2', header)
            header = fix_links(header, page, lang, prefix, ids_by_page[lang])
            footer = fix_links(footer_raw, page, lang, prefix, ids_by_page[lang])
            body = fix_links(views[page], page, lang, prefix, ids_by_page[lang])
            header, footer, body = strip_i18n(header), strip_i18n(footer), strip_i18n(body)
            body = body.replace('class="col open"', 'class="col"')
            if 'class="sv-index"' in body:
                i = body.find('class="sv-index"')
                j = body.find("</aside>", i)
                body = body[:i] + body[i:j].replace(' class="on"', "") + body[j:]
            body = (body.replace("<!--CAL-->", CAL[lang]).replace("<!--PREP-->", PREP[lang])
                        .replace("<!--FEEEX-->", FEEEX[lang])
                        .replace("<!--BYLINE-->", BYLINE[lang])
                        .replace("<!--REL-->", REL[lang].replace("{p}", prefix)))

            doc = (
                '<!DOCTYPE html>\n<html lang="%s">\n<head>\n%s</head>\n<body class="pg-%s">\n'
                "%s\n%s<main id=\"top\">\n%s\n</main>\n%s\n%s"
                '<script src="%sassets/site.js" defer></script>\n</body>\n</html>\n'
            ) % ("zh-CN" if lang == "zh" else "en", head_for(page, lang, prefix), page,
                 header, crumb(page, lang, prefix), body, footer, mbar(lang), prefix)

            out_dir = os.path.join(HERE, page_dir(page, lang).rstrip("/") or ".")
            os.makedirs(out_dir, exist_ok=True)
            open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8").write(doc)
            written += 1

    urls = []
    for page in PAGES:
        for lang in LANGS:
            urls.append("  <url><loc>%s</loc><changefreq>monthly</changefreq>"
                        '<xhtml:link rel="alternate" hreflang="zh-CN" href="%s"/>'
                        '<xhtml:link rel="alternate" hreflang="en" href="%s"/>'
                        '<xhtml:link rel="alternate" hreflang="x-default" href="%s"/></url>'
                        % (canonical(page, lang), canonical(page, "zh"), canonical(page, "en"), canonical(page, "zh")))
    open(os.path.join(HERE, "sitemap.xml"), "w", encoding="utf-8").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(urls) + "\n</urlset>\n")
    open(os.path.join(HERE, "robots.txt"), "w", encoding="utf-8").write(
        "User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % BASE)
    open(os.path.join(HERE, "404.html"), "w", encoding="utf-8").write(NOTFOUND)
    open(os.path.join(HERE, ".nojekyll"), "w").write("")
    print("pages written:", written)


JS = r"""
(function () {
  var links = document.getElementById('navLinks');
  var burger = document.getElementById('burger');
  if (burger && links) {
    burger.addEventListener('click', function () {
      links.classList.toggle('open');
      var en = document.documentElement.lang === 'en';
      burger.textContent = links.classList.contains('open') ? (en ? 'Close' : '关闭') : (en ? 'Menu' : '菜单');
    });
  }
  // 移动端：先展开「服务」子菜单再进页面
  var narrow = window.matchMedia('(max-width:960px)');
  document.querySelectorAll('.navlinks .drop > a').forEach(function (a) {
    a.addEventListener('click', function (e) {
      var drop = a.parentElement;
      if (narrow.matches && !drop.classList.contains('open')) {
        e.preventDefault();
        drop.classList.add('open');
      }
    });
  });
  document.querySelectorAll('#navLinks a').forEach(function (a) {
    a.addEventListener('click', function () {
      if (links && !narrow.matches) links.classList.remove('open');
    });
  });
  // FAQ 手风琴
  document.addEventListener('click', function (e) {
    var q = e.target.closest && e.target.closest('.faq-q');
    if (!q) return;
    var item = q.parentElement, wasOpen = item.classList.contains('open');
    document.querySelectorAll('.faq-item').forEach(function (i) { i.classList.remove('open'); });
    if (!wasOpen) item.classList.add('open');
  });
  // 服务页左侧阶段导航跟随
  var idx = document.getElementById('svIndex');
  if (idx) {
    var stages = [].slice.call(document.querySelectorAll('#svList .stage'));
    var marks = [].slice.call(idx.querySelectorAll('a'));
    var tick = function () {
      var cur = stages.length ? stages[0].id : '';
      stages.forEach(function (st) { if (st.getBoundingClientRect().top <= 160) cur = st.id; });
      marks.forEach(function (a) { a.classList.toggle('on', a.getAttribute('href') === '#' + cur); });
    };
    window.addEventListener('scroll', tick, { passive: true });
    tick();
  }
})();
"""

NOTFOUND = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>页面不存在｜子午企业服务</title>
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
<main style="max-width:720px;margin:18vh auto;padding:0 28px">
<p style="font-family:var(--en);font-size:12px;letter-spacing:.24em;color:var(--grey-2)">404</p>
<h1 style="font-family:var(--serif);font-size:34px;letter-spacing:.06em;margin:18px 0 14px">这一页不在子午线上</h1>
<p style="color:var(--grey);line-height:1.9">链接可能已经调整。回到首页，或直接打电话 <a href="tel:+8617625018006" style="color:var(--red)">+86 176 2501 8006</a>。</p>
<p style="margin-top:28px"><a id="home" href="/" style="color:var(--red)">返回首页 →</a></p>
</main>
<script>
(function () {
  if (location.pathname.indexOf('/ziwugroup/') === 0) {
    var a = document.getElementById('home');
    if (a) { a.href = '/ziwugroup/'; a.textContent = '返回首页（预览）→'; }
  }
})();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()