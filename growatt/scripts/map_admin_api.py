#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
从 Growatt 某语言站后台的 app.js + 全部 chunk 提取路由表与 API 端点（后台改版后重新跑一次即可）。
  python map_admin_api.py [--base https://en.growatt.com] [--out api_map.json]
然后人工把结果整理进 references/api_endpoints.md / site-structure.md。
"""
import argparse, json, re, sys, io, urllib.request, ssl
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
H = {"User-Agent": "Mozilla/5.0"}


def get(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=60, context=ctx) as r:
        return r.read().decode("utf-8", "ignore")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="https://en.growatt.com")
    ap.add_argument("--out", default="api_map.json")
    a = ap.parse_args()
    idx = get(a.base + "/admin/")
    app_src = next((s for s in re.findall(r'<script[^>]+src="([^"]+)"', idx) if "app." in s), None)
    if not app_src:
        sys.exit("app.js not found")
    app = get(app_src if app_src.startswith("http") else a.base + "/admin/" + app_src.lstrip("/"))
    m = re.search(r'"static/js/"\+\(\{\}\[e\]\|\|e\)\+"\."\+(\{.*?\})\[e\]\+"\.js"', app)
    hashes = dict(re.findall(r'"(chunk-[0-9a-f]+)":"([0-9a-f]+)"', m.group(1))) if m else {}
    routes = [{"path": r.group(1), "name": r.group(2), "chunk": r.group(3), "title": r.group(4)} for r in
              re.finditer(r'\{path:"([^"]*)",name:"([^"]*)",component:\(\)=>n\.e\("(chunk-[0-9a-f]+)"\)[^}]*?meta:\{title:"([^"]*)"', app)]
    api = {}
    for c, h in hashes.items():
        try:
            js = get(f"{a.base}/admin/static/js/{c}.{h}.js")
        except Exception:
            continue
        urls = sorted(set(re.findall(r'url:"(/[^"]+)"', js)))
        if urls:
            api[c] = urls
    json.dump({"base": a.base, "routes": routes, "api_by_chunk": api}, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("chunks", len(hashes), "routes", len(routes), "chunks_with_api", len(api), "unique_endpoints", len({u for v in api.values() for u in v}), "->", a.out)


if __name__ == "__main__":
    main()
