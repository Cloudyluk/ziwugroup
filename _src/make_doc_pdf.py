#!/usr/bin/env python3
# 生成服务清单「交件清单」一页 A4 PDF（中/英），数据直接取 build.py 的 DOCS_DATA
# 用法：python3 _src/make_doc_pdf.py
import io, os, re, subprocess, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("b", os.path.join(ROOT, "build.py"))
b = importlib.util.module_from_spec(spec); spec.loader.exec_module(b)

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SEAL = os.path.join(ROOT, "_src", "seal.svg")  # 若不存在，降级为无印章

TXT = {
 "zh": dict(lang="zh-CN", brand="子午企业服务", sub="MERIDIAN CORPORATE SERVICES · SUZHOU",
            meta1="交件清单 / DELIVERABLES CHECKLIST", meta2="版本 V1.0 · 2026 年 12 月",
            meta3="适用：代理记账与专项服务委托",
            h1="从开户到退出，每一件都给你一张纸",
            tail="",
            th=["环节", "交到你手上的", "时点"],
            sign="签收与确认", s1="客户（签章）：", s2="承接方（签章）：", s3="经办人：", s4="日期：",
            s5="本次交付共", s6="册 / 件", note="备注：",
            foot="子午企业服务（苏州）有限公司 · service@ziwugroup.com · +86 176 2501 8006",
            pg="ziwugroup.com · V1.0"),
 "en": dict(lang="en", brand="Meridian Corporate Services", sub="ZIWU · SUZHOU, CHINA",
            meta1="DELIVERABLES CHECKLIST", meta2="Version V1.0 · December 2026",
            meta3="For bookkeeping and project engagements",
            h1="From formation to exit, every item on paper",
            tail="",
            th=["Part", "What you receive", "Timing"],
            sign="Acknowledgement", s1="Client (signature / seal):", s2="Meridian (signature / seal):",
            s3="Handled by:", s4="Date:", s5="Delivered this time", s6="volume(s) / item(s)", note="Notes:",
            foot="Meridian Corporate Services (Suzhou) Co., Ltd. · service@ziwugroup.com · +86 176 2501 8006",
            pg="ziwugroup.com/en · V1.0"),
}

CSS = """
@page{size:A4;margin:11mm 11mm 9mm}
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:"Songti SC","Noto Serif SC",serif;color:#1C2A31;font-size:7pt;line-height:1.42}
.top{display:flex;align-items:flex-start;gap:10px;border-bottom:1.4pt solid #1C2A31;padding-bottom:6px}
.seal{width:44px;height:44px;flex:none}.seal svg{width:100%;height:100%;display:block}
.brand{font-size:12pt;letter-spacing:.14em;font-weight:600}
.brand small{display:block;font-family:Helvetica,Arial,sans-serif;font-size:5.4pt;letter-spacing:.22em;color:#6E7B80;margin-top:2px;font-weight:400}
.meta{margin-left:auto;text-align:right;font-family:Helvetica,Arial,sans-serif;font-size:5.6pt;letter-spacing:.08em;color:#6E7B80;line-height:1.7}
h1{font-size:13.5pt;letter-spacing:.14em;margin:7px 0 2px}
.lead{font-size:6.4pt;color:#6E7B80;line-height:1.7;margin-bottom:7px;max-width:150mm}
table{width:100%;border-collapse:collapse}
th{font-family:Helvetica,Arial,sans-serif;font-size:5.4pt;letter-spacing:.16em;text-transform:uppercase;color:#6E7B80;text-align:left;border-bottom:.6pt solid #1C2A31;padding:3px 4px 3px 0;font-weight:400}
td{padding:1.5px 5px 1.5px 0;vertical-align:top;border-bottom:.4pt solid #E5DFD2}
tr.g td{background:#F2EEE4;color:#A2312C;font-family:Helvetica,Arial,sans-serif;font-size:5.4pt;letter-spacing:.18em;padding:1.9px 4px;border-bottom:.4pt solid #DCD5C7}
td.h{width:19%;font-weight:600}
td.t{width:26%;color:#6E7B80;font-size:6.6pt}
.sign{margin-top:9px;border:.6pt solid #1C2A31;padding:7px 9px}
.sign h4{font-size:8pt;letter-spacing:.1em;margin-bottom:5px}
.sign .ln{display:flex;gap:14px;font-size:7pt;color:#2C3D45;flex-wrap:wrap;align-items:flex-end}
.dot{border-bottom:.4pt solid #93A0A5;display:inline-block;min-width:30mm;height:9px}
body.lg-en{font-size:6.3pt;line-height:1.34}
body.lg-en td{padding:1.2px 5px 1.2px 0}
body.lg-en td.t{font-size:6.1pt}
.foot{margin-top:6px;font-family:Helvetica,Arial,sans-serif;font-size:5.2pt;color:#93A0A5;letter-spacing:.06em;display:flex;justify-content:space-between}
"""

def build(lang):
    t = TXT[lang]
    title, lead, groups = b.DOCS_DATA[lang]
    seal_svg = ""
    if os.path.exists(SEAL):
        m = re.search(r"<svg.*?</svg>", io.open(SEAL, encoding="utf-8").read(), re.S)
        seal_svg = m.group(0) if m else ""
    rows = []
    for gt, items in groups:
        rows.append('<tr class="g"><td colspan="3">%s</td></tr>' % gt)
        for h, body, tm, _c in items:
            rows.append('<tr><td class="h">%s</td><td>%s</td><td class="t">%s</td></tr>' % (h, body, tm))
    html = """<!DOCTYPE html><html lang="%s"><head><meta charset="utf-8"><title>%s · %s</title>
<style>%s</style></head><body class="lg-%s">
<div class="top">
  <div class="seal">%s</div>
  <div class="brand">%s<small>%s</small></div>
  <div class="meta">%s<br>%s<br>%s</div>
</div>
<h1>%s</h1>
<p class="lead">%s%s</p>
<table>
<thead><tr><th style="width:19%%">%s</th><th style="width:55%%">%s</th><th style="width:26%%">%s</th></tr></thead>
<tbody>%s</tbody></table>
<div class="sign">
  <h4>%s</h4>
  <div class="ln"><span>%s<i class="dot"></i></span><span>%s<i class="dot"></i></span><span>%s<i class="dot" style="min-width:16mm"></i></span></div>
  <div class="ln" style="margin-top:5px"><span>%s<i class="dot" style="min-width:30mm"></i></span><span>%s <i class="dot" style="min-width:12mm"></i> %s</span></div>
  <div class="ln" style="margin-top:5px"><span>%s<i class="dot" style="min-width:118mm"></i></span></div>
</div>
<div class="foot"><span>%s</span><span>%s</span></div>
</body></html>""" % (
        t["lang"], t["brand"], title, CSS, lang if lang!="zh" else "zh", seal_svg, t["brand"], t["sub"], t["meta1"], t["meta2"], t["meta3"],
        t["h1"], lead, t["tail"], t["th"][0], t["th"][1], t["th"][2], "\n".join(rows),
        t["sign"], t["s1"], t["s2"], t["s4"], t["s3"], t["s5"], t["s6"], t["note"], t["foot"], t["pg"])
    html = html.replace('class="dot" style="min-width:16mm"', 'class="dot" style="min-width:16mm"')
    tmp = "/tmp/ziwu_docs_%s.html" % lang
    io.open(tmp, "w", encoding="utf-8").write(html)
    out = os.path.join(ROOT, "assets", "deliverables-checklist%s.pdf" % ("" if lang == "zh" else "-en"))
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    "--print-to-pdf=" + out, "--virtual-time-budget=3000", "file://" + tmp],
                   check=True, capture_output=True)
    return out

if __name__ == "__main__":
    for lg in ("zh", "en"):
        p = build(lg)
        print(p, os.path.getsize(p) // 1024, "KB")