# 子午企业服务官网 · 接手说明（给 Muse / 其他 AI 协作者）

本文件是交接说明，供外部 AI 代理（如 Meta Muse）读取后直接接手本仓库的改动。读完后按「开工顺序」执行，不要跳过验证步骤。

---

## 0. 当前实际情况（截至 2026-12-24，请以此为准）

**已经好的：**

- 代码完整可用。`main` 最新提交 `d2393ea`，工作区干净，`python3 build.py` 跑通，输出 12 个页面，本地静态服务预览正常。
- 内容已定稿的部分：12 页中英双语结构、七篇指南、十一条服务标准、八段交件清单、费用示例与价目、法定保管年限、出表口径。
- 两份一页 A4 交件清单 PDF 已生成并入库：`assets/deliverables-checklist.pdf`（303KB）、`assets/deliverables-checklist-en.pdf`（131KB），服务页有下载入口。
- 全站联系邮箱已统一为 `service@ziwugroup.com`（31 处 / 13 个文件 / 24 个 mailto）。

**还没好的（都是配置与外部依赖，不是代码问题）：**

1. **没有可访问的线上站。** Cloudflare Pages 项目 `ziwugroup` 尚未创建，`ziwugroup.pages.dev` 不可访问。
2. **旧的 GitHub Pages 地址已经作废。** `cloudyluk.github.io/ziwugroup/` 现在返回的是 GitHub 用 `README.md` 渲染出的一页说明（因为重构后根目录没有 `index.html`、也没有 `.nojekyll`），**不是本站，不要把它当预览**。
3. **域名 `ziwugroup.com` 线上不存在。** 当前没有 NS、MX、TXT 任何记录，即域名未注册或未接入 DNS。站内所有 `canonical`、`hreflang`、`og:url` 都指向这个还不存在的域名，这是既定安排，不要改。
4. **邮箱 `service@ziwugroup.com` 收不到信。** Google Workspace 开户卡在域名所有权验证，且注册时的电话验证被 Google 判定为高风险而反复失败，这条路线已暂停。邮箱方案待定（倾向国内企业邮或 Cloudflare Email Routing）。
5. **访问统计未启用。** `build.py` 里有 `_beacon()` 钩子，但没有 token（无 `_src/analytics_token.txt`，也没有 `CF_BEACON_TOKEN`），所以产物里根本没有统计代码，**这不影响页面正常显示**。

**因此，接手时的现实约束：**

- 你无法看到"线上效果"，只能在 `dist/` 起本地服务自测（`cd dist && python3 -m http.server 8791`），或用无头浏览器截图。
- 不要为了让线上地址能访问而擅自改仓库结构、把产物挪回根目录、或加 GitHub Action 发 `gh-pages`。发布方式是已定决策：Cloudflare Pages 取 `dist/`。
- 不要注册、购买、解析任何域名，也不要尝试登录任何 Google、GitHub、Cloudflare 账号。域名与托管由委派方本人处理。
- 涉及邮箱地址的改动保持 `service@ziwugroup.com` 不变，即使它现在收不到信；换成别的地址会造成全站不一致。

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
