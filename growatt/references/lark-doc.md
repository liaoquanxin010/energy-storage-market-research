# 飞书文档操作（lark-cli docs）

文档 token 以本地对照记录为准；命令里 `--doc "<token>"` 填目标文档 token。
所有操作显式 `--as user`。编辑前必须先 fetch（实时协作）。

## 1. 读大纲（取末节编号）

```powershell
lark-cli docs +fetch --doc "<token>" --scope outline --max-depth 3 --as user -q ".data.document.content"
```

`<h2 id="...">31. SEM-XA-R</h2>` → 末节 31，新批 `--start 32`。

## 2. 追加（文末）

```powershell
lark-cli docs +update --doc "<token>" --command append --content "@C:\绝对路径\draft.xml" --as user
```

- `--content` 必须是 `"@绝对路径"`，禁止 Get-Content / 管道中转。
- 返回 `result: success` 且 `warnings: []` 才算成功。

## 3. 新建文档

```powershell
lark-cli docs +create --doc-format xml --content "@C:\绝对路径\doc.xml" --as user
```

XML 开头写 `<title>文档标题</title>`。返回 `document_id` / `url`，之后 `+fetch --scope outline` 核对章节数。

## 4. 改标题计数

```powershell
lark-cli docs +update --doc "<token>" --command str_replace --pattern "31 个新增产品" --content "37 个新增产品" --as user
```

`str_replace` 只替简单行内文本；表格/段落用 `block_replace --block-id`。

## 5. XML 规则

- 三列表格：`<table><colgroup><col width="150"/><col width="335"/><col width="335"/></colgroup>`，表头 `<th background-color="light-gray">`。
- `& < >` 必须转义（脚本已做）；换行 `\n` → `<br/>`；`<td>` 内可嵌 `<ul>/<ol>`。
- 每节：`<h2>` / `<h3>` + 表格 + `<p></p>` 空行。
- 不要 `overwrite`（丢评论和资源）。
