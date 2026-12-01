# Growatt 官网结构（后台 + 前台）

## 1. 站点家族

- 每个语言一个独立站：`en.growatt.com`、`vn.growatt.com`、… 同一套代码，**后台结构完全同构**，只是域名、语言和登录态不同。
- 后台：`https://<lang>.growatt.com/admin`（Vue SPA，hash 路由），登录后 localStorage 写入 32 位 `token`。
- API：`POST https://<lang>.growatt.com/api.php<path>`，JSON body，请求头 `token: <token>`；返回 `{code, msg, data}` 或 `{rows, total}`；`code:-1 / Session timeout` 表示登录过期。
- 前台：服务端渲染（HTML 里直接有内容），无需登录即可探测：`/<lang>.growatt.com/products`、`/products/<code>`、`/solutions`、`/solutions/<code>`、`/download`、`/support`…

**更新模式**：以 en 后台为内容源 → 提取英文 → 翻译 → 回填到目标语言站后台同名字段（人工复制，或以后用 `*/save` 接口写入；本 skill 只读 en，不写任何站）。

## 2. 后台侧栏模块 → 路由 → API 前缀

| 侧栏 | 后台路由（`#/…`） | API 前缀 | 说明 |
|---|---|---|---|
| 统计 | `/` | `home` | 首页数据 |
| 内页Banner | `/index` (Banner / Index) | `banner`, `page_banner`, `index_datas`, `index_solutions`, `index_support` | 首页/内页 Banner、首页模块 |
| 下载 | `/download/*` | `download_classify`, `download_file` | 规格书/手册附件，挂在产品或分类下 |
| 问答 | `/faq/*` | `faq_classify`, `faq_list` | 站点级 FAQ（产品级 FAQ 在 product_list.info 的 product_faqs） |
| **Product** → 产品分类 / 产品列表 | `/product/class`, `/product/index` | `product_group`, `product_list` | 见 §3 |
| **解决方案** → 分类 / 解决方案 | `/solution/class`, `/solution/index` | `page_solution.*` | 见 §4 |
| Warranty | `/warranty` | `warranty` | 质保条款 |
| Community | `/community/*` | `community.*`（brochures / webinars / paper / video / roadshow） | 投资者社区资料 |
| 导航 | `/nav/*` | `page_nav`, `page_footer` | 顶部导航、底部链接 |
| 关于我们（module1–6 / A/B/C） | `/about/*` | `about_story*`, `about_culture*`, `about_approaches*` | 公司介绍各区块 |
| 联系 / 经销商 / 供应商 / 服务网点 | `/contact/*`、`/distributor/*`、`/financial/*`、`/service/*` | `contact_*`, `distributor_*`, `financial_*`, `service_center_*` | 地址、留言、经销商列表 |
| 新闻 / 报告 / 招聘 | `/news/*`, `/report/*`, `/recruit/*` | `news_*`, `report_*`, `recruit_*` | 内容列表 |
| 投资者关系 | `/investor/*` | `investor.*` | 公告、财报、路演 |
| Support / Training | `/support/*`, `/training/*` | `support_module`, `training_*`, `system_config/support_*`, `system_config/training_*` | 支持页模块、培训资料 |
| 系统设置 | `/setting/*`, `/system/*` | `base_config`, `system_config`, `system_menu`, `admin_user`, `admin_role`, `redirect_url` | 站点 SEO、邮箱、菜单、管理员 |

完整端点清单（306 个）见 [api_endpoints.md](api_endpoints.md)。

## 3. Product 模块数据模型（已验证）

```
product_group（分类）: id, name, sort, status
product_list（产品）  : id, product_name, product_code(=前台 slug), group_name, status(开关)
product_list/info     : product_label2[{label,url}]（为空回退 product_label，字符串或数组）
                       introduce_title / introduce_introduction（介绍标题、简述）
                       pro_attr[{name, value[]}]（产品属性：分组 → 条目）
                       pro_info[{color_title, title, description}]（图文亮点）
                       product_faqs[{q, a}]
                       supported_devices[{name,url}] / supported_platform[{name,url}]
```
前台：`/products` 列表卡（h6 标题 + `/products/<code>` 链接），详情页附件来自 download_file。

## 4. 解决方案模块数据模型（已验证，三级）

```
page_solution.classify   解决方案分类树（两级：Energy Storage → Commercial & Industrial Storage System）
page_solution.cluster    解决方案行：classify_name / classify_code(=前台 /solutions/<code>) / seo_title / seo_keywords /
                         seo_description / banner_title / desc；child[] = 一级类型
   └ 一级类型 (cluster2): id, name, description(JSON 字串数组 = 类型「编辑」弹窗里的"描述"每条), icon, sort
page_solution            二级模块：title, subtitle, data1[](信息型 = "描述"每条), type(1 数据展示 2 信息 3 系统图),
                         pic1_url / pic2_url / video_url, products(系统图关联产品 id), cluster2_id, sort
```
关系：`cluster.classify_id` → 分类 id；`page_solution.classify_id` → 分类 id，`cluster2_id` → 一级类型 id。
接口忽略分页筛选返回全量，必须自行按 id 过滤。

## 5. 探测新模块的方法

1. 后台页面 F12 或直接读 JS：`/admin/static/js/app.<hash>.js` 里有路由表 `{path,name,component:()=>n.e("chunk-xxx")}` 和 chunk→hash 映射。
2. 下载对应 `chunk-xxx.<hash>.js`，抓 `url:"/xxx/yyy"`，即该页面全部接口。
3. 用 `admin_api.py post --path <path> --body '{...}'` 试 `index`（page/limit）和 `info`（id），看字段。
4. 工具：`scripts/map_admin_api.py` 一次把整站路由 + 端点导出。
