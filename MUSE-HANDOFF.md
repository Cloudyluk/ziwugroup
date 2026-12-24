# 子午企业服务官网 · 接手说明（给 Muse / 其他 AI 协作者）

本文件是交接说明，供外部 AI 代理（如 Meta Muse）读取后直接接手本仓库的改动。读完后按「开工顺序」执行，不要跳过验证步骤。

---

## 1. 项目是什么

苏州一家代理记账公司（子午企业服务 / Meridian Corporate Services (Suzhou) Co., Ltd.）的中英双语官网，纯静态站，无后端、无框架、无 npm。

- 仓库：`https://github.com/Cloudyluk/ziwugroup`（public，主分支 `main`）
- 线上目标：Cloudflare Pages，项目名 `ziwugroup`，发布目录 `dist/`
- 目标域名：`ziwugroup.com`（尚未接入，`canonical`/`hreflang`/`og` 已全部指向该域名，不要擅自改动）
- 客户群：苏州、无锡、常州、上海的一般纳税人私营企业，年营收 300–5000 万，有实际经营场所、社保 3 人以上
- 语言：中文根路径 + 英文 `/en/` 子目录

## 2. 工程结构（改动前必须看懂）

```
build.py              # 唯一生成器（约 1050 行，Python 标准库，无第三方依赖）
_src/single.html      # 唯一文案与结构源（六视图 + 中英两套 I18N 字典）
_src/seal.svg         # 印章，PDF 抬头用
_src/make_doc_pdf.py  # 生成 A4 交件清单 PDF（中英各一页）
_src/_headers         # Cloudflare Pages 响应头
_src/dump-zh.html     # 由 Chrome 抓取的已执行 JS 的 DOM（构建输入，gitignore）
_src/dump-en.html
assets/               # OG 图、交货清单 PDF
dist/                 # 构建产物，12 个页面，直接发布，不要手改
```

生成原理：`build.py` 把 `_src/dump-*.html` 按 `<div|section id="v-xxx">` 切成六个视图（v-home、v-services、v-legal、v-guides、v-about、v-privacy），把 `#hash` 链接改写成真实页面 URL，输出 12 页；共用 `assets/site.css`、`assets/site.js`。

文案注入：`single.html` 里放 HTML 注释占位（`<!--CAL-->`、`<!--PREP-->`、`<!--FEEEX-->`、`<!--SLA-->`、`<!--DOCS-->`、`<!--FORM-->`、`<!--BYLINE-->`、`<!--REL-->`），常量定义在 `build.py`，`main()` 里按 replace 链注入。

## 3. 开工顺序

```bash
git clone https://github.com/Cloudyluk/ziwugroup.git
cd ziwugroup
python3 build.py            # 输出到 dist/，读现成的 dump，不需要浏览器
cd dist && python3 -m http.server 8791
```

两种情况区别很大，别搞错：

- **只改 `build.py` 里的常量（文案、表格、价目、SLA）** → `python3 build.py` 即可。
- **改 `_src/single.html` 的 DOM 或 CSS** → 必须 `python3 build.py --rebuild-dumps`，这一步需要无头 Chrome。`build.py` 顶部的 `CHROME` 写死为 macOS 路径 `/Applications/Google Chrome.app/...`，在 Linux 上要改成 `google-chrome` 或 `chromium-browser`，否则会失败。

验收标准（每次交付前自查）：`python3 build.py` 无报错；`dist/` 下 12 个 `index.html`；站内链接断链 0；中英各页标题/描述与 `META` 一致。

## 4. 视觉规范（硬约束）

- 配色变量：墨 `#1C2A31`、墨2 `#2C3D45`、朱砂 `#A2312C`、朱砂2 `#8A2723`、骨白 `#F7F4ED`、纸 `#FFFDF8`、石灰 `#6E7B80`、灰2 `#93A0A5`、线 `#DCD5C7`、线2 `#EDE7DA`
- 三条铁律：**篆字只进印章、朱砂只给印章、印面留白不少于十分之一**
- 印章是唯一品牌标识，不要把它做成页头主标，不要额外生成图形标志
- 字体走 `https://miaoda.feishu.cn/fonts/css2?...`（Noto Serif SC / Noto Sans SC / Spectral / Inter），不要换成 Google Fonts 原域
- 数字一律 `¥` + 千分位，区间用 en dash `–`（不是连字符）

## 5. 口径（改文案时必须保持）

- 出表时点：**资料齐备后 3 个工作日内出表，且不晚于当月申报截止日**
- 资料节奏：每月 1 日发清单、3 日截止、4 日点名缺件；申报在截止前 3 个工作日完成
- 回复：18:00 前当日回，之后次日上午回
- 终止交接：10 个工作日内交付完毕
- 法定保管年限：凭证与账簿 30 年、年度财务报表永久、纳税申报表 10 年
- 纸质档案：含原始凭证，按月装订成册，电子档同步，**每年寄还客户一次**
- 术语固定译法：交件 deliverable、服务标准 service standards、申报 filing、汇算 annual settlement、函调 enquiry、进项 input tax

## 6. 禁止写回的表述（此前已明确删除，不要复活）

- 首页「一人对接，另一人复核……不是转接台」
- 「每月 5 号出表」「24 小时回复」「每笔账都落在子午线上」
- 把「不接个体户 / 建筑 / 劳务派遣」写成负面清单（须正面表述客群）
- 关于页 `ab.hw2` / `tm.note2`（「接电话的是主办，不是转接台」）保持现状，不要扩写

## 7. 不要碰的东西

- `BASE` 常量、所有 `canonical` / `hreflang` / `og:url`（域名未定，改动会导致 SEO 错乱）
- `dist/` 里的文件（一律改源再构建）
- `_headers` 的缓存与安全策略
- `make_doc_pdf.py` 的版式（已定稿为一页 A4，超出即不合格；文案可改，页数不可变）
- `HANDOFF.md`、`README.md`（如确需更新，改动后说明原因）

## 8. 尚未确定、不要自行编造的信息

- 代理记账许可证编号（页脚 `ft.lic` 占位）
- ICP 备案号
- 团队实名与照片、客户证言、微信二维码
- 补账单价区间
- 纸质档案固定寄送月份
- 两主体月费是否折扣

遇到这些，留占位或保持现状，并在交付说明里列出来，不要用合理猜测填充。

## 9. 提交与交付

- 分支：直接提交到 `main`，一个改动一个 commit，信息用英文，形如 `docs: ...` / `fix: ...` / `build: ...`
- 提交前确认 `git status` 只有预期文件；`_src/dump-*.html`、`_probe.html`、`_src/analytics_token.txt` 已在 `.gitignore`
- 交付说明写清：改了哪些文件、构建是否通过、有没有新增待确认项

## 10. 本次任务（由委派方填写）

> 待填：本次要改的页面、要新增的内容、验收标准。

---

联系方式（对外统一）：`service@ziwugroup.com`，电话 +86 176 2501 8006，工作日 09:00–18:00（北京时间）。
