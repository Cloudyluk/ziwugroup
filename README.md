# 子午企业服务官网 · ziwugroup.com

多页静态站点。中文在根目录，英文在 `/en/` 下，共用 `assets/site.css` 与 `assets/site.js`。

**产物全部生成在 `dist/`，部署只发布这一层**；仓库根目录只放源码（`build.py`、`_src/`、`assets/` 源素材），不会作为网页暴露。

## 结构

```
build.py                多页生成器（唯一构建入口）
_src/single.html        唯一文案源（六个视图 + 中英 I18N）
_src/seal.svg           印章 SVG（PDF 抬头用）
_src/make_doc_pdf.py    生成「交件清单」一页 A4 PDF（中/英）
_src/_headers           Cloudflare Pages 响应头（构建时拷进 dist）
assets/                 源素材：og 图两张、交件清单 PDF 两版
_probe.html             窄屏探针（已 gitignore）

dist/                   ← 构建产物，部署用
  index.html            首页（中文）
  services/index.html   服务清单（五阶段 + 月报样张 + 加购 + 交件清单 + 服务标准）
  legal/index.html      法律与知识产权
  guides/index.html     办事指南
  about/index.html      关于
  privacy/index.html    隐私与条款
  en/…                  以上六页的英文版
  assets/site.css       全站样式
  assets/site.js        导航、服务子菜单、FAQ、阶段导航跟随
  assets/*.png|*.pdf    分享图与交件清单
  sitemap.xml robots.txt 404.html .nojekyll _headers
```

## 改内容的方式

页面的**文案与结构**改 `_src/single.html`（六个视图 + I18N 词条在里面），然后：

```bash
cd ~/ziwugroup_site/src
python3 build.py --rebuild-dumps   # 改了文案/结构时用这个
# 或 python3 build.py              # 只改了 head / 链接规则时用这个
# 输出：pages written: 12
```

`build.py` 用无头 Chrome 把执行完 JS 的 DOM 抓下来（`_src/dump-zh.html`、`_src/dump-en.html`），按视图切片，再把 `#hash` 链接换成真实页面 URL，输出 12 个页面到 `dist/`，同时把 `assets/` 里的图与 PDF 拷进去、生成 `site.css`/`site.js`。

重新生成 PDF：`python3 _src/make_doc_pdf.py`（数据读 `build.py` 的 `DOCS_DATA`）。

**不要直接改 `dist/` 里的 html**，下次构建会覆盖。

## 本地预览

```bash
cd ~/ziwugroup_site/src/dist && python3 -m http.server 8791
# http://127.0.0.1:8791/      中文
# http://127.0.0.1:8791/en/   英文
```

## 上线（Cloudflare Pages）

- 项目：`ziwugroup`，连 `Cloudyluk/ziwugroup`，生产分支 `main`
- Framework preset：`None`
- Build command：**留空**（站点是本地 Python 构建，CF 容器跑不了无头 Chrome）
- Build output directory：`dist`

推 main 即触发部署；本地先 `python3 build.py` 再提交，CF 只负责发布 `dist/`。

```bash
export https_proxy=http://127.0.0.1:1082 http_proxy=http://127.0.0.1:1082
cd ~/ziwugroup_site/src
python3 build.py && git add -A && git -c user.name="Cloudyluk" -c user.email="sale@jsbluewater.com" commit -m "…" && git push
```

GitHub Pages 仍指向 main 根目录，而根目录已无 index.html，因此 **gh-pages 预览会 404**；预览统一改用 `ziwugroup.pages.dev`。

## 换域名时要改的地方

`build.py` 顶部 `BASE = "https://ziwugroup.com"`（canonical、hreflang、og:url、sitemap 都用它）。域名定下来改这一行，重跑 `python3 build.py`。另需同步 `_src/single.html` 的 JSON-LD `url` 与 `_src/make_doc_pdf.py` 的 PDF 页脚。

## 待补

1. **资质编号**：页脚"代理记账许可证书编号：待补充"；ICP 备案号未放（备案下来再加）。
2. **团队实名与照片、客户证言、微信二维码**。
3. **补账单价**。
4. **英文版月报样张**：`/en/services/` 里的月度经营简报样张目前是中文图，英文站需单独出一版。
5. **访问统计**：`build.py` 的 `_beacon()` 已就位，填 `_src/analytics_token.txt` 或环境变量 `CF_BEACON_TOKEN` 即生效。
