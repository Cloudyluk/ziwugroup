# 子午企业服务官网 · 交接与协作说明

给接手的同学（以及他的 AI 助手）：这份文件是唯一需要先读的东西。读完你应该能独立构建、修改、验证、上线，而不会把已有的东西改坏。

- 主体：子午企业服务（苏州）有限公司 / Meridian Corporate Services (Suzhou) Co., Ltd.
- 站点：中文 `https://ziwugroup.com/`，英文 `https://ziwugroup.com/en/`（正式域名尚未注册，全站 canonical/hreflang/OG 已按它写死）
- 当前预览：`https://cloudyluk.github.io/ziwugroup/`、`https://cloudyluk.github.io/ziwugroup/en/`
- 仓库：`github.com/Cloudyluk/ziwugroup`（public，main 分支即线上）
- 最近提交：`963b9b6`

## 1. 一句话架构

**所有文案与页面结构只存在于 `_src/single.html` 这一个文件里**（它是个带全部六个视图 + 中英双语字典的单页原型）。`build.py` 用无头 Chrome 渲染这个单文件，按视图切块，再拼成 12 个静态页输出到 **`dist/`**（部署只发布这一层）。

```
build.py                 # 生成器：切页、注入常量、写 head/SEO、输出到 dist/
_src/single.html         # 唯一文案源（改文案只改这里）
_src/seal.svg            # 印章 SVG（PDF 抬头用）
_src/make_doc_pdf.py     # 生成「交件清单」一页 A4 PDF（中/英）
assets/                  # 源素材：og 图、交件清单 PDF（构建时拷进 dist）
_src/_headers            # Cloudflare Pages 响应头（构建时拷进 dist）
dist/assets/site.css     # 全站样式（生成物：single.html 样式 + EXTRA_CSS）
dist/assets/site.js      # 交互（生成物）
dist/index.html …        # 中文六页（生成物）
dist/en/…                # 英文六页（生成物）
dist/sitemap.xml robots.txt 404.html .nojekyll _headers   # 生成物
```

**红线：不要直接改 `dist/` 里生成出来的 `.html`。** 下一次构建会把你的修改覆盖掉，而且线上和源稿会永久分叉。要改文案 → 改 `_src/single.html`；要改样式 → 改 `_src/single.html` 里的样式或 `build.py` 的 `EXTRA_CSS`；要改 SEO/页面清单 → 改 `build.py` 的 `META`/`PAGES`。

## 2. 构建

```bash
cd <仓库根>
python3 build.py --rebuild-dumps   # 改了 single.html 的结构/样式后必须带这个参数
python3 build.py                   # 只改了 build.py 里的常量时用这个
# 输出：pages written: 12
```

`--rebuild-dumps` 会用无头 Chrome（`/Applications/Google Chrome.app/...`）把 `single.html` 执行完 JS 的 DOM 抓成 `_src/dump-zh.html` / `_src/dump-en.html` 再切片。所以：改中文和英文的文案都在同一个 `single.html` 里改，两套 I18N 字典都在文件尾部。

注意：`single.html` 里存在**两套 I18N 字典**（早期带空格的键值对，和后面 `Object.assign(I18N.zh, {...})` 紧凑块）。改键前先 `grep` 确认唯一命中，否则会出现「改了不生效」。

重新生成 PDF：`python3 _src/make_doc_pdf.py`（数据直接读 `build.py` 的 `DOCS_DATA`，网页与 PDF 永远同源）。

## 3. 内容口径（不要自行改动的事实）

- 电话 `+86 176 2501 8006`，邮箱 `service@ziwugroup.com`，工作时间周一至周五 09:00–18:00（北京时间）
- 地址：江苏省苏州市工业园区扬富路 11 号 W02 幢 9 楼 901-133 室，215000
- 月费三档（单一主体）：小规模 ¥300–500/月起、一般纳税人 ¥800–1,500/月起、外贸出口 ¥1,500–2,500/月起；两主体 ¥1,100–2,000
- 时点口径（已定稿，多处引用，改动要全局同步）：
  - 每月 1 日发清单、3 日截止收单、4 日点名缺件
  - 申报在截止前 3 个工作日完成
  - **出表：资料齐备后 3 个工作日内，且不晚于当月申报截止日；资料交得早出表早，交得晚顺延**
  - 回复：18:00 前当日回，之后次日上午回
  - 终止交接：10 个工作日内交付
  - 政策口径变化：3 个工作日内书面告知
- 法定保管年限：凭证与账簿 30 年、年度财务报表永久、纳税申报表 10 年
- 纸质档案：原始凭证按月装订成册，每年集中寄还客户一次

## 4. 已明确删除、不得写回的表述

- 首页「一人对接，另一人复核。你打电话过去，接电话的是做你账的那个人，不是转接台。」
- 「每月 5 号出表」「24 小时回复」「每笔账都落在子午线上」
- 把图形标当主标使用
- 用负面清单写法列「不接个体户 / 建筑 / 劳务派遣」（要写就写正面客群：一般纳税人、有实际经营场所、社保≥3 人、年营收 300–5000 万）

## 5. 视觉规范（不要另起一套）

- 配色：墨 `#1C2A31`、墨2 `#2C3D45`、朱砂 `#A2312C`、朱砂2 `#8A2723`、骨白 `#F7F4ED`、纸 `#FFFDF8`、石灰 `#6E7B80`、石灰2 `#93A0A5`、线 `#DCD5C7`、线2 `#EDE7DA`
- CSS 变量：`--ink --ink-2 --red --red-2 --bone --paper --grey --grey-2 --line --line-2 --serif --sans --en --en-sans`
- 三条铁律：篆体字只出现在印章里；朱砂色只给印章和少量强调；印面留白不少于 1/10
- 字体走 `https://miaoda.feishu.cn/fonts/css2?...`（Noto Serif SC / Noto Sans SC / Spectral / Inter），不要换 CDN
- 数字格式：`¥` + 千分位，区间用 en dash `–`（不是 `-`）

## 6. 验证与上线

```bash
cd dist && python3 -m http.server 8791 # 本地预览 :8791
# 截图检查（1440 宽全文）
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new \
  --screenshot=/tmp/x.png --window-size=1440,4000 http://127.0.0.1:8791/guides/index.html
# 窄屏必须用站点目录下的 _probe.html 读 scrollWidth，不要靠截图判断（Chrome 有最小窗口宽度）
```

上线（Cloudflare Pages，output directory = `dist`，build command 留空）：`git add -A` → commit → `git push origin main` → 等 GitHub Pages 构建（`gh api repos/Cloudyluk/ziwugroup/pages --jq .status` 到 `built`，约 1–2 分钟）→ `curl` 线上页面 grep 关键串确认。

## 7. 协作方式（不同的人负责不同的部分）

**不要在 main 上直接改。** 每人一个分支，改完提 PR 或让 owner 合并：

```bash
git checkout -b partner/<主题>       # 例：partner/english-copy、partner/seo
# 改、构建、本地验证
git commit -m "guides: add X card"
git push -u origin partner/<主题>
```

这样做的好处：两边改动互不覆盖，owner 可以先看 diff 再合并。

**分工建议（按文件减少冲突）**：`_src/single.html` 是单文件，两个人同时改最容易冲突。分法是按区域分，不按页分——例如一方只管「指南页 `.gd` 卡片 + 其 I18N 词条」，另一方只管「服务页/费用/交件清单（`build.py` 的 `DOCS_DATA`、`FEEEX`、`SLA`）」。git 能自动合并不相邻的段落，撞在同一段才需要人工选。

**提交信息规范**：`区域: 一句话`，例 `guides: add enquiry-response card`、`docs: fix retention period`。

## 8. 已知待补（owner 决定，不要自行编造）

- 代理记账许可证编号（页脚 `ft.lic` 占位）
- ICP 备案号
- 团队实名与照片、客户证言、微信二维码
- 补账单价
- 无 cookie 统计的 Cloudflare beacon token（代码钩子已在 `build.py` 的 `_beacon()`，填 `_src/analytics_token.txt` 即生效）

## 9. 给接手方 AI 的开工提示词

把下面这段连同仓库一起给它，能省掉大半试错：

> 这是一个静态企业官网项目（子午企业服务，苏州代理记账公司），仓库根目录下有 `HANDOFF.md`，请先完整读它，再读 `build.py` 和 `_src/single.html`。
>
> 硬约束：① 所有文案只改 `_src/single.html`，绝不直接改生成的 html，改完必须 `python3 build.py --rebuild-dumps`；② 不要改动 `HANDOFF.md` 第 4 节列出的已删除表述，也不要把第 8 节的待补项自行编造填充；③ 不要改配色、字体来源和印章规范；④ 中英文文案必须同步改，改完两边都要检查；⑤ 改动请提交到 `partner/<主题>` 分支，不要直接 push main；⑥ 每次改完用本地 `http.server` + 无头 Chrome 截图目视确认，再报告改了什么。
>
> 本轮我要改的是：<在这里写清楚你要他改哪一部分、改到什么程度>。

## 10. 交接包内容

压缩包内为不含 `.git` 的源码快照，可直接解压给另一台机器使用；需要协作时以 GitHub 仓库为准（压缩包只是备份，不要用它覆盖仓库）。