#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
后台「解决方案」模块数据拉取（en.growatt.com/admin → 解决方案）。
  python fetch_solution.py list                         # 解决方案树（含二级子方案），打印 id / name / code
  python fetch_solution.py pull --classify 36 --out solution_ci.json
      → 落盘 {cluster_row: 解决方案行(含 SEO), types: 一级类型(含 description 列表), modules: [{type, mod_row, mod_info(含 data1)}]}

接口（POST，头 token）：
  /page_solution.classify/index      解决方案分类树
  /page_solution.cluster/index       解决方案列表（忽略筛选，返回全部；按 classify_id 过滤；child = 一级类型）
  /page_solution.cluster2/info       一级类型详情 {id}
  /page_solution/index               模块列表（忽略筛选，返回全部；按 classify_id 过滤；cluster2_id = 所属类型）
  /page_solution/info                模块详情 {id}：title / subtitle / data1[] / products / pic1_url / video_url / type(1 数据展示 2 信息 3 系统图)
"""
import argparse, json, os, sys, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import admin_api as A  # 模块内已设置 utf-8 stdout，勿再次包装


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    p = sub.add_parser("pull"); p.add_argument("--classify", type=int, required=True); p.add_argument("--out", default="solution.json")
    a = ap.parse_args()
    tok = A.get_token()

    if a.cmd == "list":
        d = A.post("/page_solution.classify/index", {"page": 1, "limit": 100}, tok)
        for r in d.get("rows", []):
            print(f"{r['id']:>4} L{r['level']} {r['name']}  [{r['code']}]")
            for c in r.get("child") or []:
                print(f"     {c['id']:>4} L{c['level']} {c['name']}  [{c['code']}]")
        return

    cid = a.classify
    rows = A.post("/page_solution.cluster/index", {"page": 1, "limit": 100}, tok).get("rows") or []
    row = next((r for r in rows if r.get("classify_id") == cid), None)
    if not row:
        print("classify_id 不存在，可选：", sorted({r.get("classify_id") for r in rows})); sys.exit(1)
    types = sorted(row.get("child") or [], key=lambda x: x.get("sort", 0), reverse=True)
    mods = [m for m in A.post("/page_solution/index", {"page": 1, "limit": 200}, tok).get("rows") or [] if m.get("classify_id") == cid]
    details = []
    for t in types:
        for m in sorted([m for m in mods if m.get("cluster2_id") == t["id"]], key=lambda x: x.get("sort", 0), reverse=True):
            info = A.post("/page_solution/info", {"id": m["id"]}, tok)
            details.append({"type": t, "mod_row": m, "mod_info": info.get("data") or {}})
            print(f"type {t['id']} {t['name']:<22} | mod {m['id']} type={m['type']} sort={m['sort']} {m['title']}")
    json.dump({"cluster_row": row, "types": types, "modules": details}, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("saved", a.out, "| types", len(types), "| modules", len(details))


if __name__ == "__main__":
    main()
