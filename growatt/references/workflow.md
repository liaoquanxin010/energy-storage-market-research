# 详细工作流与故障排查（growatt-website-update）

## 流程 A：产品批次

| 步 | 命令 | 产物 |
|---|---|---|
| 1 解析 | `python scripts/parse_ppt.py "<pptx>" --out ppt.json [--slides 10-12]` | TXT/RED 坐标；整页截图则 Read 图片人工列清单 |
| 2 去重 | `lark-cli docs +fetch --doc <doc-token> --scope outline --max-depth 2 --as user -q ".data.document.content"` | 已有型号列表 |
| 3 后台 | `python scripts/admin_api.py find-token` → `search --query "ALP"` → `info --ids 203,212 --out details_b3.json` | details json |
| 4 线上 | `python scripts/probe_vn.py cards` / `probe --slugs a,b` / `match --names "A,B"` | 归类表 |
| 5 翻译 | `python scripts/build_doc_xml.py --details details_b3.json --audit` → 改 `references/glossary_vi.json` → 再 audit 到 `ALL MAPPED` | — |
| 6 飞书 | `build_doc_xml.py --details ... --start <末节+1> --out draft.xml` → `docs +update --command append` → 核对 outline → 改标题计数 | 飞书新节 |
| 7 md | 在"一·补"末节后插入新节；待确认项追加"三" | 对照指导 |
| 8 交付 | `present_files` 飞书 URL + md | — |

`page_solution`/`product_list` 接口返回 `Session timeout` → 重新 `find-token`。

## 流程 B：解决方案页

```powershell
python scripts/fetch_solution.py list
python scripts/fetch_solution.py pull --classify 36 --out solution_ci.json
python scripts/build_solution_xml.py --data solution_ci.json --audit
#  编辑 scripts/build_solution_xml.py 顶部 SOL_VI：英文原文 → 越南语（键必须是后台原文，含双空格等）
python scripts/build_solution_xml.py --data solution_ci.json --out draft.xml
#  拼标题 + 说明 + 目录 → docs +create
```

- 模块数量核对：后台"详情 → 模块列表"行数 = json `modules` 长度；C&I Storage 为 3 类型 / 13 模块（6+3+4，第 13 个是系统图型）。
- 字段对应：解决方案行 → `classify_name` / `classify_code` / `seo_title` / `seo_keywords` / `seo_description`；一级类型 → `name` + `description`(JSON 字串数组)；模块 → `title` / `subtitle` / `data1[]` / `products`。
- 已有方案译文：C&I Storage System 全套在 `build_solution_xml.py` 的 `SOL_VI`；其他方案（Residential / Off-Grid / PV / EV / GroHome）复用同名条目，新增的继续追加到 SOL_VI。

## 对照指导 md 新节模板

```markdown
---

## 一·补N、<来源>核对结论

核对基准：`https://vn.growatt.com/products` 前台产品卡 + 按后台 slug 直连详情页探测。

### C. 线上无此产品 → 新增上传（n 个，文档第 x–y 节）
| # | 产品 | 后台 Code | 所属分类（en 后台） | 备注 |
|---|---|---|---|---|

### A. 线上已有 → 不重复上传（n 个）
### 红框去除项
**合计（本批）：C 类 n 个；A 类 n 个；红框 n 个。**
```

## 故障排查

| 现象 | 处理 |
|---|---|
| token 全 dead | 用户重新登录主 Chrome 后台 → `find-token` |
| 找不到候选 | 确认 Chrome Default profile；`$env:GROWATT_LDB_DIR` 指向 leveldb |
| 接口 404 | 从 `admin/static/js/chunk-*.js` 取真实路径，别猜 |
| `probe` 全 ERR | 网络/代理；脚本已关 ssl 校验 |
| lark-cli 权限错误 | 引导用户在连接器切换到有权限账号 |
| 追加后节号重复 | 未按 outline 设 `--start`；`block_delete` 后重追加 |
| `I/O operation on closed file` | import admin_api 后又包装了 sys.stdout，去掉重复包装 |
| `.user_skills` 为空 | 应用重置清空了 skill，按 SKILL.md 重建 |
