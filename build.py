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


def main():
    global DATA
    if not os.path.exists(SINGLE):
        sys.exit("缺少 _src/single.html")
    DATA = {lang: parts(dump(lang)) for lang in LANGS}
    ids_by_page = {lang: {p: ids_of(DATA[lang][2][p]) for p in PAGES} for lang in LANGS}

    css = slice_between(open(SINGLE, encoding="utf-8").read(), "<style>", "</style>")[7:]
    css += """
/* ---- multipage ---- */
a.lang{text-decoration:none;display:inline-flex}
.navlinks a.on::after{right:0}
.faq-a{overflow:hidden}
@media(max-width:420px){.nav-in{gap:10px}.nav-right{gap:12px}.lang{font-size:12px;padding:6px 9px}.brand-txt b{font-size:15px}}
"""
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

            doc = (
                '<!DOCTYPE html>\n<html lang="%s">\n<head>\n%s</head>\n<body class="pg-%s">\n'
                "%s\n<main id=\"top\">\n%s\n</main>\n%s\n"
                '<script src="%sassets/site.js" defer></script>\n</body>\n</html>\n'
            ) % ("zh-CN" if lang == "zh" else "en", head_for(page, lang, prefix), page,
                 header, body, footer, prefix)

            out_dir = os.path.join(HERE, page_dir(page, lang).rstrip("/") or ".")
            os.makedirs(out_dir, exist_ok=True)
            open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8").write(doc)
            written += 1

    # sitemap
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