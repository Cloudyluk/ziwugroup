# 子午企业服务 · 官网

子午企业服务（苏州）有限公司 / Meridian Corporate Services (Suzhou) Co., Ltd.
单文件官网，中英双语，无构建步骤。

## 结构

- `index.html` — 全部内容，CSS 与 JS 内联；六个视图靠 hash 路由切换
  - `#home` 首页（客群 / 服务 / 案例 / 流程 / 费用 / FAQ / 联系）
  - `#services` 服务清单、月度经营简报、加购专项
  - `#legal` 法律与知识产权
  - `#guides` 办事指南（退税 / 加计 / 发票 / 注销）
  - `#about` 关于（主体 / 做法 / 团队 / 边界 / 隐私）
  - `#privacy` 隐私与条款
  - 英文版在同名 hash 后加 `-en`，如 `#services-en`

## 本地预览

直接双击 `index.html`，或：

```bash
python3 -m http.server 8080
```

## 待补

- 代理记账许可证书编号
- 案例区四组数字（当前为行业示范值）
- 自有域名与备案信息
