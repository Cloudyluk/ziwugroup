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
BASE = "https://www.ziwugroup.com"

LANGS = ["zh", "en"]
PAGES = ["home", "services", "legal", "guides", "about", "privacy"]

META = {
    "home": {
        "zh": ("子午企业服务",
               "子午企业服务（苏州）有限公司。代理记账、出口退税、汇算清缴、合同审查、商标、专利。"),
        "en": ("Meridian Corporate Services",
               "Meridian Corporate Services (Suzhou) Co., Ltd. Bookkeeping, export refunds, annual settlement, contracts, trademarks, patents."),
    },
    "services": {
        "zh": ("服务项目｜子午企业服务",
               "设立、存续、变更与升级、退出、专项服务。"),
        "en": ("Services | Meridian",
               "Services by stage: set-up, monthly bookkeeping, export tax refund, annual filing, changes and deregistration, plus add-on projects."),
    },
    "legal": {
        "zh": ("法律与知识产权｜子午企业服务",
               "合同审查、应收账款催收、用工制度、商标注册与专利著作权登记，与财税事项在同一张时间表上推进。"),
        "en": ("Legal & IP | Meridian",
               "Contract review, receivables, employment policies, trademark and patent filing, scheduled together with your accounting calendar."),
    },
    "guides": {
        "zh": ("办事指南｜子午企业服务",
               "四篇办事指南：出口退税全流程、研发费用加计扣除、发票与税负、公司注销，写清材料、时点与常见卡点。"),
        "en": ("Guides | Meridian",
               "Four practical guides: export tax refund, R&D super-deduction, invoicing and tax burden, company deregistration."),
    },
    "about": {
        "zh": ("关于我们｜子午企业服务",
               "子午企业服务（苏州）有限公司的主体信息、做事方式、人员分工与业务边界，以及我们不做哪些客户。"),
        "en": ("About | Meridian",
               "Company name, how we work, who does what, and the engagements we do not take."),
    },
    "privacy": {
        "zh": ("隐私与条款｜子午企业服务",
               "我们收集哪些资料、用于什么、存在哪里、谁能看到，以及服务条款与责任边界。"),
        "en": ("Privacy & Terms | Meridian",
               "What we collect, why, where it is stored, who can see it, and the terms of engagement."),
    },
}

NAV_CLASS = {"home": "nav-home", "services": "nav-services", "legal": "nav-legal", "guides": "nav-guides", "about": "nav-about"}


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
           "url": BASE, "email": "service@ziwugroup.com", "telephone": "+86-176-2530-9818",
           "address": {"@type": "PostalAddress", "streetAddress": "扬富路 11 号 W02 幢 9 楼 901-133 室",
                       "addressLocality": "苏州", "addressRegion": "江苏", "postalCode": "215000",
                       "addressCountry": "CN"},
           "areaServed": ["苏州", "无锡", "常州", "上海"], }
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
        '<meta property="og:image" content="%s/assets/og-image%s.png">\n'
        '<meta property="og:image:width" content="1200">\n'
        '<meta property="og:image:height" content="630">\n'
        '<meta property="og:image:alt" content="%s">\n'
        '<meta name="twitter:card" content="summary_large_image">\n'
        "%s%s"
        '<link rel="preconnect" href="https://miaoda.feishu.cn" crossorigin>\n'
        '<link rel="stylesheet" href="%sassets/site.css">\n'
        '<link rel="icon" href="data:image/svg+xml,%3Csvg%20viewBox%3D%220%200%20200%20200%22%20xmlns%3D%22http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg%22%20aria-hidden%3D%22true%22%3E%3Crect%20width%3D%22200%22%20height%3D%22200%22%20rx%3D%222.4%22%20fill%3D%22%23A2312C%22%3E%3C%2Frect%3E%3Crect%20x%3D%2213.0%22%20y%3D%2213.0%22%20width%3D%22174.0%22%20height%3D%22174.0%22%20fill%3D%22none%22%20stroke%3D%22%23FFFFFF%22%20stroke-opacity%3D%220.45%22%20stroke-width%3D%223.2%22%3E%3C%2Frect%3E%3Cpath%20d%3D%22M389%20787H407Q531%20787%20560%20758Q591%20730%20591%20678V657Q591%20582%20530%20560Q501%20549%20440%20549Q422%20544%20422%20534Q446%20429%20446%20367Q447%20367%20447%20363Q563%20368%20572%20380Q595%20392%20607%20429Q611%20442%20614%20512Q623%20528%20637%20528Q660%20523%20660%20507Q660%20400%20625%20365Q604%20341%20583%20333Q567%20325%20522%20321Q478%20317%20451%20317L448%20316V306Q448%2023%20292%20-233Q284%20-241%20273%20-241Q253%20-241%20250%20-217Q250%20-208%20279%20-163Q401%2067%20401%20299V316Q314%20316%20241%20332Q196%20349%20174%20395Q160%20423%20160%20507Q160%20521%20180%20526H188Q200%20526%20206%20508Q209%20428%20215%20418Q227%20389%20253%20378Q270%20370%20342%20366Q353%20364%20400%20363Q400%20402%20381%20502Q372%20536%20372%20538Q364%20549%20354%20549Q243%20549%20218%20600Q203%20627%20203%20669Q203%20746%20256%20770Q289%20787%20389%20787ZM250%20669Q250%20616%20277%20606Q308%20595%20367%20595Q375%20595%20398%20580Q413%20596%20454%20596Q517%20596%20536%20619Q545%20635%20545%20666Q545%20718%20521%20727Q493%20740%20415%20740H384Q287%20740%20265%20721Q250%20710%20250%20669Z%22%20fill%3D%22%23FFFFFF%22%20transform%3D%22translate%2872.741%2C76.150%29%20scale%280.06648%2C-0.06648%29%22%20stroke%3D%22%23FFFFFF%22%20stroke-width%3D%2256.3%22%3E%3C%2Fpath%3E%3Cpath%20d%3D%22M409%20769H411Q427%20769%20434%20749Q435%20743%20435%20739V678Q510%20678%20612%20629Q656%20606%20706%20565Q722%20552%20722%20540Q717%20515%20699%20515H694Q685%20515%20667%20533Q589%20601%20476%20624Q452%20628%20435%20629V391H751Q771%20391%20777%20375Q779%20372%20779%20368V363Q775%20340%20751%20340H435V-190Q435%20-213%20421%20-219Q414%20-222%20410%20-222Q393%20-222%20386%20-203Q385%20-196%20385%20-193V340H72Q50%20340%2043%20355Q41%20361%2041%20363V368Q45%20391%2068%20391H385V628Q344%20628%20263%20594Q224%20576%20164%20532Q139%20506%20126%20506Q105%20506%20101%20532Q101%20547%20132%20569Q190%20614%20236%20637Q329%20677%20385%20677V739Q385%20761%20403%20768Z%22%20fill%3D%22%23FFFFFF%22%20transform%3D%22translate%2872.741%2C161.183%29%20scale%280.06648%2C-0.06648%29%22%20stroke%3D%22%23FFFFFF%22%20stroke-width%3D%2256.3%22%3E%3C%2Fpath%3E%3C%2Fsvg%3E">\n'
    ) % (
        html.escape(title, quote=True), html.escape(desc, quote=True),
        canonical(page, lang), zh_url, en_url, zh_url,
        "子午企业服务 ZIWU / MERIDIAN" if lang == "zh" else "Meridian Corporate Services ZIWU / MERIDIAN",
        html.escape(title, quote=True), html.escape(desc, quote=True),
        canonical(page, lang),
        "zh_CN" if lang == "zh" else "en_US",
        BASE, "" if lang == "zh" else "-en",
        html.escape(og_alt, quote=True),
        ld, ANALYTICS, prefix,
        "%3Csvg%20viewBox%3D%220%200%20200%20200%22%20xmlns%3D%22http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg%22%20aria-hidden%3D%22true%22%3E%3Crect%20width%3D%22200%22%20height%3D%22200%22%20rx%3D%222.4%22%20fill%3D%22%23A2312C%22%3E%3C%2Frect%3E%3Crect%20x%3D%2213.0%22%20y%3D%2213.0%22%20width%3D%22174.0%22%20height%3D%22174.0%22%20fill%3D%22none%22%20stroke%3D%22%23FFFFFF%22%20stroke-opacity%3D%220.45%22%20stroke-width%3D%223.2%22%3E%3C%2Frect%3E%3Cpath%20d%3D%22M389%20787H407Q531%20787%20560%20758Q591%20730%20591%20678V657Q591%20582%20530%20560Q501%20549%20440%20549Q422%20544%20422%20534Q446%20429%20446%20367Q447%20367%20447%20363Q563%20368%20572%20380Q595%20392%20607%20429Q611%20442%20614%20512Q623%20528%20637%20528Q660%20523%20660%20507Q660%20400%20625%20365Q604%20341%20583%20333Q567%20325%20522%20321Q478%20317%20451%20317L448%20316V306Q448%2023%20292%20-233Q284%20-241%20273%20-241Q253%20-241%20250%20-217Q250%20-208%20279%20-163Q401%2067%20401%20299V316Q314%20316%20241%20332Q196%20349%20174%20395Q160%20423%20160%20507Q160%20521%20180%20526H188Q200%20526%20206%20508Q209%20428%20215%20418Q227%20389%20253%20378Q270%20370%20342%20366Q353%20364%20400%20363Q400%20402%20381%20502Q372%20536%20372%20538Q364%20549%20354%20549Q243%20549%20218%20600Q203%20627%20203%20669Q203%20746%20256%20770Q289%20787%20389%20787ZM250%20669Q250%20616%20277%20606Q308%20595%20367%20595Q375%20595%20398%20580Q413%20596%20454%20596Q517%20596%20536%20619Q545%20635%20545%20666Q545%20718%20521%20727Q493%20740%20415%20740H384Q287%20740%20265%20721Q250%20710%20250%20669Z%22%20fill%3D%22%23FFFFFF%22%20transform%3D%22translate%2872.741%2C76.150%29%20scale%280.06648%2C-0.06648%29%22%20stroke%3D%22%23FFFFFF%22%20stroke-width%3D%2256.3%22%3E%3C%2Fpath%3E%3Cpath%20d%3D%22M409%20769H411Q427%20769%20434%20749Q435%20743%20435%20739V678Q510%20678%20612%20629Q656%20606%20706%20565Q722%20552%20722%20540Q717%20515%20699%20515H694Q685%20515%20667%20533Q589%20601%20476%20624Q452%20628%20435%20629V391H751Q771%20391%20777%20375Q779%20372%20779%20368V363Q775%20340%20751%20340H435V-190Q435%20-213%20421%20-219Q414%20-222%20410%20-222Q393%20-222%20386%20-203Q385%20-196%20385%20-193V340H72Q50%20340%2043%20355Q41%20361%2041%20363V368Q45%20391%2068%20391H385V628Q344%20628%20263%20594Q224%20576%20164%20532Q139%20506%20126%20506Q105%20506%20101%20532Q101%20547%20132%20569Q190%20614%20236%20637Q329%20677%20385%20677V739Q385%20761%20403%20768Z%22%20fill%3D%22%23FFFFFF%22%20transform%3D%22translate%2872.741%2C161.183%29%20scale%280.06648%2C-0.06648%29%22%20stroke%3D%22%23FFFFFF%22%20stroke-width%3D%2256.3%22%3E%3C%2Fpath%3E%3C%2Fsvg%3E",
    )


# ---- 无 cookie 访问统计（Cloudflare Web Analytics） ----
# token 来源优先级：环境变量 CF_BEACON_TOKEN > _src/analytics_token.txt
def _beacon():
    tok = os.environ.get("CF_BEACON_TOKEN", "").strip()
    if not tok:
        fp = os.path.join(HERE, "_src", "analytics_token.txt")
        if os.path.exists(fp):
            tok = io.open(fp, encoding="utf-8").read().strip()
    if not re.match(r"^[A-Za-z0-9]{16,}$", tok or ""):
        return ""
    return ('<script defer src="https://static.cloudflareinsights.com/beacon.min.js" '
            'data-cf-beacon=\'{"token":"%s","spa":false}\'></script>\n' % tok)


ANALYTICS = _beacon()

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
.price .feex .feex-n{color:rgba(247,244,237,.55)}
.fcalc{margin:28px 0 34px;padding:20px 22px;border:1px solid rgba(237,231,218,.14)}
.fcalc .k{display:block;font-family:var(--serif);font-size:13px;letter-spacing:.08em;color:#F7F4ED;margin-bottom:14px}
.fcalc ol{list-style:none;margin:0;padding:0;counter-reset:c;display:grid;gap:11px}
.fcalc li{display:grid;grid-template-columns:124px 1fr;gap:16px;font-size:12.5px;line-height:1.8;counter-increment:c}
.fcalc li b{font-weight:400;font-family:var(--serif);font-size:13px;color:#F7F4ED}
.fcalc li b::before{content:counter(c,decimal-leading-zero) " · ";font-family:var(--en-sans);font-size:10.5px;color:#E5B3AF;letter-spacing:.1em}
.fcalc li span{color:rgba(247,244,237,.58)}
.feex-sub{margin-top:56px;padding-top:36px;border-top:1px solid rgba(237,231,218,.1)}
.feex-sub h3{font-family:var(--serif);font-size:19px;font-weight:400;color:#F7F4ED;letter-spacing:.04em;margin-bottom:8px}
.feex-sub .note{font-size:12px;color:rgba(247,244,237,.5);line-height:1.9;max-width:720px}
.feex-t2 td:nth-child(1){width:22%}.feex-t2 td:nth-child(2){width:46%}.feex-t2 td:nth-child(3){width:32%}
.feex-t2 td:nth-child(2){font-size:12px;line-height:1.9}
@media(max-width:760px){.price .feex .cal tr{border-bottom-color:rgba(237,231,218,.12)}
  .feex-t td:nth-child(1),.feex-t td:nth-child(2),.feex-t td:nth-child(3){width:100%}
  .feex-t td:nth-child(3) b{font-size:17px;margin:6px 0 4px}
  .fcalc{padding:16px 16px}
  .fcalc li{grid-template-columns:1fr;gap:2px}
  .feex-t2 td:nth-child(1),.feex-t2 td:nth-child(2),.feex-t2 td:nth-child(3){width:100%}
  .sla .sla-t td:nth-child(1),.sla .sla-t td:nth-child(2),.sla .sla-t td:nth-child(3){width:100%}
  .rel a{padding:13px 0}
  .byline{gap:4px 14px;font-size:11px}}

.gd-card:last-child{grid-column:1/-1}
.gd-card:last-child ul{display:grid;grid-template-columns:1fr 1fr;gap:10px 26px}
@media(max-width:880px){.gd-card:last-child ul{grid-template-columns:1fr}}
.docs-dl{display:inline-block;margin-top:10px;font-family:var(--sans);font-size:12.5px;letter-spacing:.06em;color:var(--red);border-bottom:1px solid var(--red);padding-bottom:1px;text-decoration:none}
.docs-dl:hover{color:var(--red-2);border-color:var(--red-2)}
/* ---- 交件清单 ---- */
.docs{margin-top:10px}
.dxg{margin-top:38px}
.dxg:first-of-type{margin-top:26px}
.dxg-t{font-family:var(--en-sans);font-size:10.5px;letter-spacing:.26em;text-transform:uppercase;color:var(--red);padding-bottom:10px;border-bottom:1px solid var(--ink)}
.dxi{display:grid;grid-template-columns:160px minmax(0,1fr) 148px 208px;gap:18px;padding:15px 0 16px;border-bottom:1px solid var(--line);align-items:start}
.dxi-h{font-family:var(--serif);font-size:14.5px;letter-spacing:.05em;color:var(--ink);line-height:1.6}
.dxi-b{font-size:12.8px;line-height:1.95;color:var(--ink-2)}
.dxi-t{font-size:11.5px;letter-spacing:.04em;color:var(--grey);line-height:1.8}
.dxi-c{font-size:11.5px;line-height:1.85;color:var(--grey-2);padding-left:14px;border-left:2px solid var(--line-2)}
@media(max-width:1080px){.dxi{grid-template-columns:150px minmax(0,1fr) 110px}.dxi-c{grid-column:1/-1;padding-left:0;border-left:0;padding-top:2px}.dxi-c:before{content:"↳ ";color:var(--grey-2)}}
@media(max-width:640px){.dxi{grid-template-columns:1fr;gap:6px;padding:16px 0}.dxi-h{font-size:15px}.dxi-t{font-size:11px;color:var(--red)}}

.docs-n{margin-top:26px;padding:16px 18px;background:var(--bone);border-left:2px solid var(--red);font-size:12px;line-height:2;color:var(--ink-2)}
.docs-n b{display:block;font-family:var(--serif);font-size:13px;color:var(--ink);margin-bottom:6px;letter-spacing:.04em}
/* ---- 联系表单 ---- */
.ct-note{margin-top:22px;max-width:380px;font-size:12.5px;line-height:1.95;color:var(--grey);border-left:2px solid var(--line);padding-left:14px}

.cform{margin-top:28px;display:grid;gap:14px}
.cf-t{font-family:var(--serif);font-size:14px;color:var(--ink);letter-spacing:.04em}
.cf-l{display:grid;gap:7px;font-size:11.5px;letter-spacing:.12em;color:var(--grey);font-family:var(--en-sans);text-transform:uppercase}
.cf-l input,.cf-l select,.cf-l textarea{font-family:var(--sans);font-size:13.5px;color:var(--ink);background:var(--paper);border:1px solid var(--line);padding:11px 13px;letter-spacing:0;outline:none;width:100%;border-radius:0;-webkit-appearance:none;appearance:none}
.cf-l select{background-image:linear-gradient(45deg,transparent 50%,var(--grey) 50%),linear-gradient(135deg,var(--grey) 50%,transparent 50%);background-position:calc(100% - 18px) 19px,calc(100% - 13px) 19px;background-size:5px 5px,5px 5px;background-repeat:no-repeat;padding-:34px}
.cf-l textarea{resize:vertical;line-height:1.8}
.cf-l input:focus,.cf-l select:focus,.cf-l textarea:focus{border-color:var(--red)}
.cf-2{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.cf-btn{justify-self:start;margin-top:4px;font-family:var(--sans);font-size:13px;letter-spacing:.1em;color:var(--paper);background:var(--ink);border:1px solid var(--ink);padding:13px 24px;cursor:pointer;transition:background .2s}
.cf-btn:hover{background:var(--red);border-color:var(--red)}
.cf-n{font-size:11.5px;color:var(--grey);line-height:1.9}
@media(max-width:560px){.cf-2{grid-template-columns:1fr}}

/* ---- 服务标准 ---- */
.sla{margin-top:64px;padding-top:40px;border-top:1px solid var(--line)}
.sla .sla-t th:nth-child(1),.sla .sla-t td:nth-child(1){width:21%}
.sla .sla-t th:nth-child(2),.sla .sla-t td:nth-child(2){width:45%}
.sla .sla-t th:nth-child(3),.sla .sla-t td:nth-child(3){width:34%}
.sla .sla-t td:nth-child(1){font-family:var(--serif);font-size:13.5px;color:var(--ink);letter-spacing:.04em;padding-:20px}
.sla .sla-t td:nth-child(2){color:var(--ink-2);font-family:var(--sans);font-size:13px;line-height:1.85;padding-:26px;letter-spacing:0}
.sla .sla-t td:nth-child(3){font-size:12px;color:var(--grey);line-height:1.8}
.sla-n{margin-top:16px;font-size:12.5px;color:var(--grey);line-height:1.95;max-width:860px}
.sla-n b{color:var(--ink);font-weight:600}

/* ---- 署名 / 相关页面 ---- */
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
.navlinks a.on::after{:0}
.faq-a{overflow:hidden}
@media(max-width:420px){.nav-in{gap:10px}.nav-{gap:12px}.lang{font-size:12px;padding:6px 9px}.brand-txt b{font-size:15px}}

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
  .mbar{display:flex;position:fixed;left:0;:0;bottom:0;z-index:70;gap:10px;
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
          <p class="note">苏州工业园区口径。遇法定节假日顺延。</p>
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
          <div><span class="num">Filing calendar</span><h2 style="margin-top:10px">Filing calendar</h2></div>
          <p class="note">Suzhou Industrial Park practice. Public holidays shift deadlines.</p>
        </div>
        <table class="cal">
          <thead><tr><th>Item</th><th>Deadline</th><th>Notes</th></tr></thead>
          <tbody>
            <tr><td>VAT and surcharges (general taxpayer)</td><td>By the 15th of the next month</td><td>Verify input invoices promptly</td></tr>
            <tr><td>VAT (small-scale taxpayer)</td><td>By the 15th after quarter end</td><td>Per tax registration</td></tr>
            <tr><td>Corporate income tax prepayment</td><td>By the 15th after quarter end</td><td>Same period as VAT</td></tr>
            <tr><td>Payroll individual income tax</td><td>By the 15th of the next month</td><td>Add new hires promptly</td></tr>
            <tr><td>Social insurance and housing fund changes</td><td>Within the next month's window</td><td>Cross-month back payment offline</td></tr>
            <tr><td>Annual corporate income tax settlement</td><td>By 31 May of the next year</td><td>Prepare one month early</td></tr>
            <tr><td>Annual business registration report</td><td>By 30 June each year</td><td>Late filing: abnormal operations list</td></tr>
            <tr><td>Export tax refund filing</td><td>No fixed monthly deadline</td><td>File when documents complete</td></tr>
          </tbody>
        </table>
      </div>"""

PREP = {}
PREP["zh"] = """<div class="prep">
          <span class="k">第一次接触，带这三样</span>
          <ol>
            <li><b>营业执照</b><span>拍照就行，不用带原件。</span></li>
            <li><b>最近三个月申报表</b><span>或者账套备份，能看出做什么行业、票怎么开。</span></li>
            <li><b>对公账户流水</b><span>看收付节奏，比听描述准。</span></li>
          </ol>
          <p class="hint">手上没有也不要紧，先说清情况，我们判断要不要往下走。</p>
        </div>"""
PREP["en"] = """<div class="prep">
          <span class="k">Documents for first meeting</span>
          <ol>
            <li><b>Business licence</b><span></span></li>
            <li><b>Last three months of filings</b><span></span></li>
            <li><b>Bank statement</b><span></span></li>
          </ol>
          <p class="hint"></p>
        </div>"""


FEEEX = {}
FEEEX["zh"] = ""
FEEEX["en"] = ""

SLA = {}
SLA["zh"] = """<div class="sla" id="sla">
        <div class="sec-head">
          <div><span class="num">服务标准</span><h2 style="margin-top:10px">写下来才算标准</h2></div>
          <p class="note">“及时响应、专业高效”不是标准。下面十一条都带具体天数、具体交付物，也都留痕，季度沟通时逐条对。</p>
        </div>
        <table class="cal sla-t">
          <thead><tr><th>事项</th><th>我们的承诺</th><th>你怎么核对</th></tr></thead>
          <tbody>
            <tr><td>交件提醒</td><td>每月 1 日发当月清单与截止日（3 日）；4 日还没到的，逐项点名</td><td>清单与提醒记录在共享目录里，随时可查</td></tr>
            <tr><td>申报</td><td>申报期内不压最后一天：截止前 3 个工作日完成提交</td><td>申报回执</td></tr>
            <tr><td>出表</td><td>资料齐备后 3 个工作日内出月报与三张报表。资料交得早，表就出得早；交得晚则顺延，但不会晚于当月申报截止日</td><td>出表日在你交齐资料后 3 个工作日内，与申报截止日对得起来</td></tr>
            <tr><td>申报前确认</td><td>提交前把应纳税额、关键调整、异常项发你确认；未回复的按上期口径处理并留痕</td><td>确认消息留在双方沟通记录里</td></tr>
            <tr><td>回复</td><td>工作日 18:00 前收到的当日回；之后收到的次日上午回。当天答不清的，直接给结论时间</td><td>电话、邮件、微信记录都在，不靠回忆</td></tr>
            <tr><td>出错更正</td><td>发现差错 2 个工作日内出更正方案；涉及申报的，当月申报期内完成更正</td><td>更正说明书面留档，写清原因与处理</td></tr>
            <tr><td>人员变动</td><td>更换主办会计，提前 5 个工作日书面通知，交接清单双方签字</td><td>交接单给你一份，名字和日期都在上面</td></tr>
            <tr><td>终止与交接</td><td>结束合作后 10 个工作日内交付：账套备份、纸质凭证、申报记录清单、账号交接清单</td><td>交接单列明件数与介质，签收即完成</td></tr>
            <tr><td>政策与口径</td><td>影响你申报或税负的变化，3 个工作日内书面告知</td><td>，你可以自己核</td></tr>
            <tr><td>年度排期</td><td>汇算、工商年报、退税年度节点，提前 30 天启动，给待办清单</td><td>年初给一次全年排期表</td></tr>
            <tr><td>外勤与取件</td><td>苏州工业园区内上门取件，提前一个工作日约；园区外按次报价，路费实报</td><td>取件签收单，写清件数与日期</td></tr>
          </tbody>
        </table>
        <p class="sla-n"><b>责任划分</b>因我方原因造成的滞纳金、罚款由我方承担；因资料迟延、信息不实造成的由你方承担。这一条写进委托合同，不只在网页上写着好看。</p>
        <p class="sla-n">标准以上面的天数与交付物为准；遇法定节假日与税务机关系统调整，顺延并在事前告知。</p>
      </div>"""
SLA["en"] = """<div class="sla" id="sla">
        <div class="sec-head">
          <div><span class="num">Service standards</span><h2 style="margin-top:10px"></h2></div>
          <p class="note"></p>
        </div>
        <table class="cal sla-t">
          <thead><tr><th>Item</th><th>Standard</th><th>Record</th></tr></thead>
          <tbody>
            <tr><td>Document reminder</td><td>Checklist on the 1st, cutoff 3rd, reminder 4th</td><td>Checklist, reminder records</td></tr>
            <tr><td>Filing</td><td>Filed 3 working days before deadline</td><td>Filing receipts</td></tr>
            <tr><td>Reporting</td><td>Within 3 working days of complete documents</td><td></td></tr>
            <tr><td>Pre-filing confirmation</td><td>Tax payable, adjustments, exceptions confirmed before filing</td><td>Confirmation record</td></tr>
            <tr><td>Response</td><td>Before 18:00 same day; after, next morning</td><td></td></tr>
            <tr><td>Correction</td><td>Correction plan within 2 working days</td><td>Correction note</td></tr>
            <tr><td>Staff changes</td><td>5 working days' written notice</td><td>Handover list</td></tr>
            <tr><td>End of engagement</td><td>Within 10 working days: ledgers, vouchers, lists</td><td></td></tr>
            <tr><td>Rules and practice</td><td>Policy changes notified within 3 working days</td><td></td></tr>
            <tr><td>Annual calendar</td><td>Annual items start 30 days ahead</td><td>Annual calendar</td></tr>
            <tr><td>Collection visits</td><td>One working day's notice in SIP</td><td></td></tr>
          </tbody>
        </table>
        <p class="sla-n"><b>Responsibility</b> Penalties caused by us are borne by us; those from late or inaccurate documents by the client.</p>
        <p class="sla-n">Public holidays shift deadlines.</p>
      </div>"""

DOCS_DATA = {
 "zh": ("从开户到退出，每一件都给你一张纸",
        "下面按环节列：提交资料、什么时候交、你拿什么核。签合同时它作为附件；每次交付按它对件，件数不对当场说。",
        [
  ("设立与开户", [
    ("执照与章程", "营业执照、公司章程、股东会决议", "核名后 3–5 个工作日", ""),
    ("五枚印章", "公章、财务章、法人章、发票章、合同章", "执照后 1–2 个工作日", "当场把每枚章盖在回执空白处比对，留存印模"),
    ("银行基本户", "基本户信息、印鉴卡、网银 U 盾", "预约后 1–3 个工作日", "登录网银看账户状态与支付限额，U 盾密码当场改"),
    ("税务登记", "纳税人识别号、税种核定", "开户后 5 个工作日内", ""),
    ("发票资质", "票种核定、电子发票额度", "与税务登记同批", ""),
    ("社保与公积金", "社保账户、公积金账户", "首名员工入职前", ""),
    ("收口件", "《开户与登记完成清单》", "全部办结当日", "对着这张纸逐项打勾，双方签字"),
  ]),
  ("每月", [
    ("月度报表", "资产负债表、利润表", "资料齐备后 3 个工作日内", ""),
    ("申报与完税", "纳税申报表、完税凭证", "申报当日", ""),
    ("银行调节", "银行存款余额调节表", "与报表同批", ""),
    ("单据回销", "单据回销清单", "交件后 3 个工作日", "缺件清单直接当待办，不用你回忆"),
    ("发票台账", "开票、认证、作废、红冲台账", "每月", ""),
  ]),
  ("每季", [
    ("季度申报", "季度申报回执、预缴表", "季度终了 15 日内", ""),
    ("季度沟通", "一页纸：税负率、毛利率、异常项、下季要动的三件事", "季度终了 20 日内", "上季写的动作，这季看是否落地"),
  ]),
  ("每年", [
    ("汇算清缴", "年度财务报表、汇算清缴申报表", "次年 5 月 31 日前", ""),
    ("备查资料", "备查资料清单、归集表", "随汇算交付", ""),
    ("工商年报", "年报回执", "6 月 30 日前", ""),
    ("社保年检", "社保、公积金年度申报回执", "按当地时限", ""),
    ("纸质档案", "原始凭证按月装订，附记账凭证、账册、报表、目录", "每年寄还一次", ""),
  ]),
  ("出口业务", [
    ("退税申报", "退税申报汇总表、明细表", "每批次申报后", ""),
    ("单证备案", "报关单、进项发票、装箱单、提单、收汇凭证", "申报同时", ""),
    ("函调", "函调答复稿", "收到函调后 5 个工作日内", ""),
    ("退税款", "到账凭证、比对表", "到账后 3 个工作日", ""),
  ]),
  ("变更", [
    ("工商变更", "变更核准通知书、新营业执照", "核准后 1–2 个工作日", ""),
    ("三方同步", "税务、银行变更回执", "变更后 5 个工作日内", ""),
    ("股权事项", "完税凭证、股东名册", "与变更同期", ""),
  ]),
  ("退出", [
    ("清税", "清税证明", "注销申请前", ""),
    ("注销", "注销核准通知书", "核准后", ""),
    ("账户销户", "银行、社保、公积金销户回执", "执照注销后", ""),
    ("印章缴销", "印章缴销回执", "与销户同批", ""),
    ("账套移交", "账套备份、移交清单。凭证与账簿保存 30 年，申报表 10 年。", "最后一次交接", ""),
  ]),
  ("专项", [
    ("汇算专项", "纳税调整明细、研发加计归集表", "交付时", ""),
    ("稽查应对", "说明材料、补税测算表、陈述申辩稿", "约定期限内", "每个事实点挂着证据编号"),
    ("融资与投标", "资料包", "按对方截止日倒排", ""),
    ("商标与专利", "受理通知书、证书、缴费凭证", "受理后 / 授权后", ""),
    ("合同审查", "批注稿、风险要点一页纸", "约定时限内", ""),
  ]),
 ]),
 "en": ("Deliverables",
        "",
        [
  ("Set-up and account opening", [
    ("Licence and articles", "Licence, articles, shareholder resolution", "3–5 working days after name approval", ""),
    ("Five seals", "Company name, finance, legal representative, invoice, contract seals", "1–2 working days after the licence", ""),
    ("Bank account", "Account details, specimen card, online banking token", "1–3 working days after booking", ""),
    ("Tax registration", "Taxpayer ID, tax types", "Within 5 working days of account opening", ""),
    ("Invoice capability", "Invoice types, e-invoice quota", "Same batch as tax registration", ""),
    ("Social insurance and housing fund", "Social insurance account, housing fund account", "Before the first hire", ""),
    ("Closing sheet", "Set-up checklist", "On the day everything is done", ""),
  ]),
  ("Monthly", [
    ("Monthly statements", "Balance sheet, income statement", "Within 3 working days of complete documents", ""),
    ("Filings and payment", "Tax returns, payment receipts", "On the filing day", ""),
    ("Bank reconciliation", "Bank reconciliation statement", "Same batch as statements", ""),
    ("Document return sheet", "Document return list", "3 working days after hand-over", ""),
    ("Invoice ledger", "Issued, verified, voided, red-flushed invoices", "Monthly", ""),
  ]),
  ("Quarterly", [
    ("Quarterly filing", "Quarterly receipts, prepayment form", "Within 15 days of quarter end", ""),
    ("Quarterly meeting", "Tax burden, gross margin, open items", "Within 20 days of quarter end", ""),
  ]),
  ("Annual", [
    ("Annual settlement", "Annual statements, CIT return", "By 31 May of the following year", ""),
    ("Supporting file", "Retention list, schedules", "Delivered with the settlement", ""),
    ("Annual report", "Annual filing receipt", "By 30 June", ""),
    ("Social insurance review", "Annual social insurance, housing fund filings", "Per local deadlines", ""),
    ("Paper archive", "Source documents bound monthly, with vouchers, ledgers, statements, index", "Returned once a year", ""),
  ]),
  ("Export", [
    ("Refund filing", "Refund summary, detail schedules", "After each batch", ""),
    ("Document filing", "Declarations, input invoices, packing lists, bills of lading, FX receipts", "At filing", ""),
    ("Enquiry response", "Draft response", "Within 5 working days of the enquiry", ""),
    ("Refund receipt", "Credit advice, comparison sheet", "3 working days after receipt", ""),
  ]),
  ("Changes", [
    ("Registration change", "Approval notice, new licence", "1–2 working days after approval", ""),
    ("Three-way sync", "Tax and bank change receipts", "Within 5 working days", ""),
    ("Equity", "Tax payment certificate, shareholder register", "Same period", ""),
  ]),
  ("Exit", [
    ("Tax clearance", "Tax clearance certificate", "Before applying to deregister", ""),
    ("Deregistration", "Deregistration approval notice", "After approval", ""),
    ("Account closure", "Bank, social insurance, housing fund closure receipts", "After the licence is cancelled", ""),
    ("Seal surrender", "Seal surrender receipt", "Same batch", ""),
    ("Records hand-over", "File backup, hand-over list. Vouchers and ledgers 30 years, returns 10 years.", "Final hand-over", ""),
  ]),
  ("Project work", [
    ("Annual settlement project", "Adjustment schedule, R&D schedule", "On delivery", ""),
    ("Tax audit support", "Memo, tax calculation, statement of defence", "Within the agreed period", ""),
    ("Financing and tenders", "Document pack", "Working back from their deadline", ""),
    ("Trademarks and patents", "Filing receipt, certificate, fee receipts", "After filing / grant", ""),
    ("Contract review", "Marked-up draft", "Within the agreed time", ""),
  ]),
 ]),
}

def doc_section(lang):
    title, lead, groups = DOCS_DATA[lang]
    out = ['<div class="docs" id="docs">',
           '  <div class="sec-head" style="border-top:1px solid var(--line);padding-top:38px">',
           '    <div><span class="num">%s</span><h2 style="margin-top:10px">%s</h2></div>' % (
               "交付清单" if lang == "zh" else "Deliverables", title),
           '    <p class="note">%s <a class="docs-dl" href="{p}assets/deliverables-checklist.pdf" download>%s</a></p>' % (
               lead, "下载 PDF" if lang == "zh" else "Download PDF"),
           '  </div>']
    for gt, rows in groups:
        out.append('  <div class="dxg"><div class="dxg-t">%s</div>' % gt)
        for h, b, t, c in rows:
            out.append('    <div class="dxi"><div class="dxi-h">%s</div><div class="dxi-b">%s</div>'
                       '<div class="dxi-t">%s</div><div class="dxi-c">%s</div></div>' % (h, b, t, c))
        out.append('  </div>')
    out.append('  <p class="docs-n"><b>%s</b>%s</p>' % (
        "原件寄还后怎么存" if lang == "zh" else "Originals",
        DOCS_NOTE[lang]))
    out.append('</div>')
    return "\n".join(out)

DOCS_NOTE = {
 "zh": "原件寄还后请妥善保存：装订册按年度、月份顺序放进干燥的档案柜，避免拆册、散页、受潮。我们同步留有扫描件，查账、审计、税务核查时可随时调取；但扫描件只能作为参考，不能替代原件——原件遗失会影响税前扣除与稽查举证的责任认定。需要复印或调取时可联系我方。",
 "en": "Keep originals by year and month. Scanned copies retained by us.",
}
DOCS = {k: doc_section(k) for k in ("zh", "en")}

FORM = {}
FORM["zh"] = """<form class="cform" id="cform" autocomplete="off">
          <span class="cf-t">先说清这几项，我们好判断要不要接</span>
          <label class="cf-l">公司名称<input name="co" type="text" placeholder="苏州××贸易有限公司" required></label>
          <div class="cf-2">
            <label class="cf-l">所属行业<select name="ind"><option>出口贸易</option><option>跨境电商</option><option>生产制造</option><option>进口内销</option><option>服务与技术</option><option>还没确定</option></select></label>
            <label class="cf-l">纳税人身份<select name="tax"><option>小规模纳税人</option><option>一般纳税人</option><option>尚未做税务登记</option></select></label>
          </div>
          <div class="cf-2">
            <label class="cf-l">每月票量<select name="vol"><option>50 张以内</option><option>50–200 张</option><option>200 张以上</option></select></label>
            <label class="cf-l">主体数量<select name="ent"><option>1 家</option><option>2 家</option><option>3 家以上</option></select></label>
          </div>
          <label class="cf-l">最想先解决的一件事<textarea name="q" rows="3" placeholder="例：换所接手，历史账有半年没补；退税卡在函调；两个主体想合并看数"></textarea></label>
          <button type="submit" class="cf-btn">发送邮件</button>
          <p class="cf-n">点一下会打开你的邮件客户端，正文已按上面填好，你确认后发出即可。不习惯用邮件，直接打上面的电话。</p>
        </form>"""
FORM["en"] = """<form class="cform" id="cform" autocomplete="off">
          <span class="cf-t">Enquiry</span>
          <label class="cf-l">Company name<input name="co" type="text" placeholder="Suzhou ... Trading Co., Ltd." required></label>
          <div class="cf-2">
            <label class="cf-l">Industry<select name="ind"><option>Export trading</option><option>Cross-border e-commerce</option><option>Manufacturing</option><option>Import and domestic sales</option><option>Services and technology</option><option>Not sure yet</option></select></label>
            <label class="cf-l">Taxpayer status<select name="tax"><option>Small-scale</option><option>General taxpayer</option><option>Not yet registered</option></select></label>
          </div>
          <div class="cf-2">
            <label class="cf-l">Documents per month<select name="vol"><option>Under 50</option><option>50–200</option><option>Over 200</option></select></label>
            <label class="cf-l">Entities<select name="ent"><option>One</option><option>Two</option><option>Three or more</option></select></label>
          </div>
          <label class="cf-l">Matter<textarea name="q" rows="3" placeholder="e.g. taking over from another firm with six months unfiled; refund stuck in an enquiry; two entities need consolidated reporting"></textarea></label>
          <button type="submit" class="cf-btn">Send email</button>
          <p class="cf-n"></p>
        </form>"""

BYLINE = {}
BYLINE["zh"] = '<div class="byline"><span>子午企业服务</span><span>最近更新：2026 年 12 月</span><span>苏州工业园区</span></div>'
BYLINE["en"] = '<div class="byline"><span>Meridian Corporate Services</span><span>Updated December 2026</span><span>Suzhou Industrial Park</span></div>'

REL = {}
REL["zh"] = """<div class="rel">
        <span class="k">相关页面</span>
        <a href="{p}services/"><b>服务清单</b><span>设立到退出，五个阶段各做什么</span></a>
        <a href="{p}services/#docs"><b>交件清单</b><span>从开户到退出，每一件提交资料、怎么核</span></a>
        <a href="{p}services/#sla"><b>服务标准</b><span>十一条带天数的承诺，附记录</span></a>
        <a href="{p}about/"><b>执业与边界</b><span>谁做账、谁复核、我们不接什么</span></a>
      </div>"""
REL["en"] = """<div class="rel">
        <span class="k">Next</span>
        <a href="{p}en/services/"><b>Service list</b><span>Set-up, running, change, exit, project work</span></a>
        <a href="{p}en/services/#docs"><b>Deliverables</b><span>Deliverables and checks</span></a>
        <a href="{p}en/services/#sla"><b>Service standards</b><span>Standards and deadlines</span></a>
        <a href="{p}en/about/"><b>Practice and limits</b><span>Division of work, scope</span></a>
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
        return ('<div class="mbar"><a class="p" href="tel:+8617625309818">打电话</a>'
                '<a href="mailto:service@ziwugroup.com">发邮件</a></div>\n')
    return ('<div class="mbar"><a class="p" href="tel:+8617625309818">Call</a>'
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
                        .replace("<!--SLA-->", SLA[lang])
                        .replace("<!--FORM-->", FORM[lang])
                        .replace("<!--DOCS-->", DOCS[lang].replace("{p}", prefix))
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
<title>页面不存在｜子午企业服务 · Page not found</title>
<meta name="robots" content="noindex">
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
<main style="max-width:760px;margin:16vh auto;padding:0 28px">
<p style="font-family:var(--en);font-size:12px;letter-spacing:.24em;color:var(--grey-2)">404</p>
<h1 class="n404-zh" style="font-family:var(--serif);font-size:32px;letter-spacing:.06em;margin:18px 0 12px">这一页不在子午线上</h1>
<p class="n404-zh" style="color:var(--grey);line-height:1.9">链接可能已经调整。回到首页，或者直接打电话 <a href="tel:+8617625309818" style="color:var(--red)">+86 176 2530 9818</a>。</p>
<p class="n404-zh" style="margin-top:26px"><a id="home" href="/" style="color:var(--red)">返回首页 →</a></p>

<h1 class="n404-en" style="font-family:var(--serif);font-size:30px;letter-spacing:.02em;margin:18px 0 12px">This page is not on the meridian</h1>
<p class="n404-en" style="color:var(--grey);line-height:1.9">The link may have moved. Go back to the home page, or call <a href="tel:+8617625309818" style="color:var(--red)">+86 176 2530 9818</a>.</p>
<p class="n404-en" style="margin-top:26px"><a id="home-en" href="/en/" style="color:var(--red)">Back to home →</a></p>
<hr style="margin:34px 0;border:0;border-top:1px solid var(--line)">
<p style="font-size:11.5px;color:var(--grey-2);letter-spacing:.06em">子午企业服务（苏州）有限公司 · Meridian Corporate Services (Suzhou) Co., Ltd.<br>service@ziwugroup.com</p>
</main>
<script>
(function () {
  var en = location.pathname.indexOf('/en/') > -1;
  document.documentElement.lang = en ? 'en' : 'zh-CN';
  var zh = document.querySelectorAll('.n404-zh'), e1 = document.querySelectorAll('.n404-en');
  for (var i = 0; i < zh.length; i++) zh[i].style.display = en ? 'none' : '';
  for (var j = 0; j < e1.length; j++) e1[j].style.display = en ? '' : 'none';
  if (location.pathname.indexOf('/ziwugroup/') === 0) {
    var a = document.getElementById(en ? 'home-en' : 'home');
    if (a) { a.href = '/ziwugroup/' + (en ? 'en/' : ''); }
  }
})();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()