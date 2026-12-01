---
name: growatt-website-update
description: growatt-website-update skill —— Growatt 多语言官网（xx.growatt.com）资料更新流程。当客户/同事提交 PPT、截图或清单，需要核对某语言站线上内容、从 en 后台提取英文文案（产品 Product、解决方案 Solutions 或其他后台模块）、配目标语言译文、输出英外对照飞书文档和"上传/去除对照指导"时使用。触发场景：越南/其他语言官网更新、PPT 产品清单（含红框去除项）、英越对照稿、回填目标站后台、解决方案页（一级类型/二级模块）翻译、产品上线/隐藏核对、查后台某个页面对应哪个接口。输入通常是 "Product list in Vietnam.pptx"、后台截图、解决方案后台截图。
---

# growatt-website-update skill

把客户给的清单（PPT / 截图 / 指定的后台页面）变成：**飞书英外对照文档**（三列表：字段或后台位置 / English / 目标语言，供回填目标站后台）+ **本地《上传/去除对照指导》md**（四类处置结论）。用户不想逐个点开后台复制；要求产品一一对应、不漏不重、结构清晰能看出"哪里填哪里"。

当前落地站是越南语（vn）；目标语言和站点可换，见「多站点 / 多语言」。

## 网站结构（先读，决定走哪条路）

全站结构、数据模型、接口探测方法见 `references/site-structure.md`；306 个端点清单见 `references/api_endpoints.md`。要点：

- 每个语言一个独立站 `<lang>.growatt.com`，后台 `/admin` 同构：API `POST /api.php<path>` + 头 `token`。
- 侧栏模块 ↔ API 前缀：Product → `product_group / product_list`；解决方案 → `page_solution.*`；下载 → `download_classify / download_file`；FAQ → `faq_*`；案例 → `case_*`；Support/Training → `support_module / training_*`；Banner/首页 → `banner / index_*`；导航/页脚 → `page_nav / page_footer`；About → `about_*`；新闻/报告/招聘/投资者 → `news_* / report_* / recruit_* / investor.*`；联系/经销商/服务网点 → `contact_* / distributor_* / service_center_*`。
- 通用 CRUD 后缀：`index`（列表，常忽略筛选返回全量）/ `info`（详情 id）/ `save` / `del` / `set_sort` / `set_status`。本 skill 只调 index/info。
- 后台改版或要查新模块：`python scripts/map_admin_api.py --base https://<lang>.growatt.com --out api_map.json`，从 app.js 路由表 + chunk 里抽出该页全部 `url:"/…"`，不要猜路径。

## 多站点 / 多语言

- 换语言站（如 th / ph / id…）：改 `admin_api.py --base`、`probe_vn.py --base` 的域名即可，后台结构、接口路径相同；译文词典新建 `references/glossary_<lang>.json`（结构同 glossary_vi.json），脚本里 `KEEP_VI` / `SOL_VI` 对应改成 `_<lang>`，对照表列头改成该语言名。
- 换语言后翻译口径里的术语表需重新建立（越南语常用词只对越南语有效）。
- 不同后台架构的其他公司网站：流程（读 JS 包找接口 → 拉全量 → 本地过滤 → 词典翻译 → 三列对照 → 飞书）可直接复用，脚本里的 API 路径和字段名需按对方后台重写。

## 项目常量

- 对照飞书文档：按批次新建/追加；doc token 记录在本地对照指导，不写入仓库。
- 本地对照指导：`<项目目录>/越南网站产品上传去除对照指导.md`
- 本地资料根目录：`<本地资料根目录>`（只记录是否需挂文件，不上传）
- en 后台 `https://en.growatt.com/admin`（产品 `#/product/index`，解决方案 `#/solution/index`）；vn 前台 `https://vn.growatt.com/products`、`/solutions`
- 工作目录：用户当前项目目录；中间产物 `details_<批次>.json` / `solution_<名>.json` / `draft_*.xml`

## 流程 A：产品批次（PPT / 截图 → 新增产品）

1. **解析输入**：`scripts/parse_ppt.py "<pptx>"` 取文本 + 红框（红框 = 去除，不进翻译）；整页截图则 Read 图片。产出保留列表 / 红框列表。
2. **去重**：`lark-cli docs +fetch --scope outline` 对照已有 31 节；红框对照 md "二" 节。
3. **en 后台拉取**：`scripts/admin_api.py find-token` → `search --query` 定位 id（人工核对名称）→ `info --ids a,b --out details_x.json`。
4. **vn 线上核对**：`scripts/probe_vn.py cards` / `probe --slugs <en code>`（200 有 / 404 无，以此为准）/ `match --names` 辅助。归四类。
5. **翻译**：`scripts/build_doc_xml.py --details ... --audit` → 未覆盖条目写入 `references/glossary_vi.json`（原样保留的进 KEEP_VI）→ 到 `ALL MAPPED`。
6. **追加飞书**：`build_doc_xml.py --start <末节+1> --out draft.xml` → fetch 确认 → `docs +update --command append --content "@绝对路径"` → 核对 outline → `str_replace` 标题计数。命令见 references/lark-doc.md。
7. **更新对照指导 md**：新增"一·补N、<来源>核对结论"（C 类表 / A 类 / 红框 / 合计），待确认项追加到"三"。
8. **交付**：`present_files` 飞书链接 + md；回复 ≤8 行。

## 流程 B：解决方案页（后台「解决方案」→ 指定某个方案）

1. `scripts/fetch_solution.py list` 列出方案树，拿到目标 classify_id。
2. `scripts/fetch_solution.py pull --classify <id> --out solution_<名>.json` → 落盘 解决方案行（含 SEO）/ 一级类型（名称 + 描述列表）/ 二级模块（标题 / 副标题 / 描述列表 data1 / 关联产品）。模块总数应与后台"详情 → 模块列表"行数一致，先核对数量再翻。
3. `scripts/build_solution_xml.py --data solution_<名>.json --audit` → 把译文写进脚本顶部 `SOL_VI` 字典（英文精确原文 → 越南语）→ `UNMAPPED: 0`。
4. `build_solution_xml.py --data ... --out draft.xml` 生成正文；开头拼 `<title>` + 用法说明 + 目录后，`lark-cli docs +create --doc-format xml --content "@绝对路径"` 新建文档（用户要求"新的飞书文档"）；若用户要追加到旧文档则走流程 A 第 6 步。
5. 交付：飞书链接；说明类型数 / 模块数、哪些字段为空未列、系统图模块需另做越南语图片。

文档结构（流程 B 固定，**分组嵌套，禁止把二级模块平铺到一个 h2 下**）：0 解决方案本级（分类名称 / 链接 code / SEO 三项）→ 每个一级类型一个 h2（`一、`/`二、`/`三、`…，含类型后台 id、排序），类型表格（类型名称 + 描述 1..n）紧随其后；该类型名下的二级模块用 h3 挂在本 h2 之下，编号 `类型序号.模块序号`（如 1.1、1.2、2.1），模块表格（模块标题 / 副标题 / 描述 1..n；模块类型、后台 id、排序写在 h3 里，不再重复写"所属类型"——层级已体现归属）。目录必须能直观看出每个模块挂在哪个一级类型下；模块按 `sort` 降序排列。

## 流程 C：其他后台模块（下载 / FAQ / 案例 / Support / Banner / 关于我们…通用套路）

1. 在 `references/site-structure.md` §2 找到模块的 API 前缀；拿不准就 `map_admin_api.py` 重新导出，看该页 chunk 里的 `url:"/…"`。
2. `admin_api.py post --path /<前缀>/index --body '{"page":1,"limit":500}' --out raw_<模块>.json`；有层级的再 `/<前缀>/info --body '{"id":N}'` 取详情。列表常忽略筛选返回全量，本地按 classify_id / group_id 过滤。
3. 看 raw 字段，把"后台位置 → 字段 → 英文原文"整理成列表（空的字段不列）。
4. 翻译：复用 glossary_vi.json 词典 + 新建 `build_<模块>_xml.py`（仿 build_solution_xml.py：`XXX_VI` 字典 + `--audit` 到 UNMAPPED 0），三列表格：后台位置 / English / Tiếng Việt。
5. 新建或追加飞书文档（同流程 B 第 4 步）；交付时说明条数、空字段、需另做图片/文件的项。

## 四类口径（流程 A）

| 类 | 定义 | 处置 |
|---|---|---|
| A | vn 线上已有卡（slug 200） | 不动 |
| B | 线上有同族卡但缺附件 | 只补文件（仅记录） |
| C | 线上无卡（404） | **新增 → 提英文 + 越南语进文档** |
| D / 红框 | PPT 红框去除 | 线上有则后台隐藏（禁删文件）；无则记"无需处理" |

名称相近但 slug 不同的按 C 类处理，并写入待确认项。

## 翻译口径（用户已确认，勿改）

- 型号名、链接 code、规格参数（kW/kWh/Vac/Vdc/MPPT/IP/4G/RS485/CT 等）、设备名、邮箱、图片/视频文件名：**原样保留**。
- 分类、标签、属性、亮点、平台名、介绍、FAQ、解决方案的名称/描述/SEO：译越南语，地道简洁，不逐字直译；常用：battery→pin，inverter→biến tần，datalogger→bộ ghi dữ liệu，export limitation→giới hạn công suất xuất ra，self-consumption→tự tiêu thụ，backup power→nguồn dự phòng，grid support→hỗ trợ lưới điện，whole system→toàn hệ thống。
- 标点、数字、单位、换行与英文一致；后台为空的字段不输出；非空前缀标题保留。
- 上游英文拼写错误原样保留，译文按正确含义；同英文全项目同译法（先查 glossary / SOL_VI）。

## 已知坑

- 后台 token 存 Chrome localStorage 会过期：`find-token` 全 dead 时让用户在主 Chrome 重新登录 en 后台再试；不要把 token 写进 skill。
- 后台接口名要用 JS 包里的真实路径（`admin/static/js/chunk-*.js` 里 `url:"/xxx"`），不要猜；先查 `references/api_endpoints.md`，没有就跑 `scripts/map_admin_api.py`。`page_solution.*` 与 `product_list.*` 是两套。
- `page_solution.cluster/index`、`page_solution/index` 会忽略筛选参数返回全量，必须自己按 `classify_id` 过滤；模块所属类型字段是 `cluster2_id`。
- MCP chrome 连接器无登录态；只能 leveldb 取 token + API 直连。
- Windows 下 `lark-cli --content` 必须 `"@绝对路径"`，不要管道/Get-Content。
- 飞书文档实时协作：追加前重新 fetch；用 `append`，不用 `overwrite`。
- 关联产品名在线拉取（`product_list/index`）在 token 过期 / 302 重定向时会失败；`build_solution_xml.py` 内置 `FALLBACK_PRODUCTS` 兜底映射，拉取失败只在控制台打印 `online product fetch failed`，**不阻塞文档生成**。新方案出现新的关联产品 id 时，先把 `id → 产品名` 补进兜底 dict，否则文档里会显示 `(id N)`。
- 解决方案文档层级必须按一级类型分组嵌套（见「流程 B 文档结构」）；生成后先 fetch outline 核对：h2 = 一级类型，h3 = 该类型下模块，编号 `类型.序号`，不得出现全部模块平铺在一个 h2 下。
- 不要 import 旧项目目录的 `build_doc_xml_*.py`；import `admin_api` 后不要再包装 `sys.stdout`（会报 I/O closed）。
- skill 目录曾被应用重置清空过（2026-12-01），发现 `.user_skills` 为空时按本文件重建。
