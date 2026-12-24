# 子午企业服务官网 · ziwugroup.com

多页静态站点。中文在根目录，英文在 `/en/` 下，共用 `assets/site.css` 与 `assets/site.js`。

## 结构

```
index.html              首页（中文）
services/index.html     服务清单（五阶段 + 月报样张 + 加购）
legal/index.html        法律与知识产权
guides/index.html       办事指南
about/index.html        关于（主体/做法/团队/法律与知产/边界/隐私指针）
privacy/index.html      隐私与条款
en/…                    以上六页的英文版
assets/site.css         全站样式（由单文件版抽出）
assets/site.js          导航、服务子菜单、FAQ、阶段导航跟随
assets/og-image.png     社交分享图 1200×630
_src/single.html        旧的单文件版（备份，页面不再更新）
build.py                多页生成器（从 _src/single.html 生成全部页面）
sitemap.xml robots.txt 404.html .nojekyll
```

## 改内容的方式

页面的**文案与结构**改 `_src/single.html`（六个视图 + I18N 词条在里面），然后：

```bash
cd ~/ziwugroup_site/src
python3 build.py --rebuild-dumps   # 改了文案/结构时用这个
# 或 python3 build.py              # 只改了 head / 链接规则时
```

`build.py` 用无头 Chrome 把执行完 JS 的 DOM 抓下来（`_src/dump-zh.html`、`_src/dump-en.html`），按视图切片，再把 `#hash` 链接换成真实页面 URL，输出 12 个页面。

## 本地预览

```bash
cd ~/ziwugroup_site/src && python3 -m http.server 8791
# http://127.0.0.1:8791/      中文
# http://127.0.0.1:8791/en/   英文
```

## 上线

推 main 即自动构建（GitHub Pages，branch main / path `/`）。

```bash
export https_proxy=http://127.0.0.1:1082 http_proxy=http://127.0.0.1:1082
cd ~/ziwugroup_site/src
git add -A && git -c user.name="Cloudyluk" -c user.email="sale@jsbluewater.com" commit -m "…" && git push
gh api repos/Cloudyluk/ziwugroup/pages --jq .status   # 到 built
```

预览：https://cloudyluk.github.io/ziwugroup/

## 换域名时要改的地方

站点里所有绝对地址都来自 `build.py` 顶部的 `BASE = "https://www.ziwugroup.com"`（canonical、hreflang、og:url、sitemap 都用它）。域名定下来改这一行，重跑 `python3 build.py` 即可。

## 待补

1. **示例数据**：首页与案例区的四个场景数字仍是行业示范值，需换真实脱敏数据。
2. **资质编号**：页脚"代理记账许可证书编号：待补充"；ICP 备案号未放（备案下来再加）。
3. **英文版月报样张**：`/en/services/` 里的月度经营简报样张目前是中文图，英文站需要单独出一版英文图。
4. **域名**：ziwugroup.com 未注册，Cloudflare Pages 未接；现跑在 GitHub Pages 项目子路径。