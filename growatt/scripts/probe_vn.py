#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Growatt 官网前台存在性探测（默认越南站 vn.growatt.com；其他语言站加 --site https://xx.growatt.com）。服务端渲染，无需登录。
  python probe_vn.py cards                              # 枚举 /products 全部产品卡
  python probe_vn.py probe  --slugs alp-5.5l-b1,sem-xa-r  # 直连详情页：200=有 404=无（产品 slug / 解决方案 slug 均可，后者加 --path /solutions）
  python probe_vn.py match  --names "ALP 5.5L-B1,SEM-XA-R"
  python probe_vn.py cards --site https://th.growatt.com  # 别的语言站
也可用环境变量 GROWATT_FRONT_SITE 指定默认站。
"""
import argparse, os, re, ssl, sys, io, urllib.request, urllib.parse
import urllib.error

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
UA = {"User-Agent": "Mozilla/5.0"}
DEFAULT_SITE = "https://vn.growatt.com"


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30, context=ctx) as r:
        return r.status, r.read().decode("utf-8", "ignore")


def cards(path="/products", site=None):
    site = (site or os.environ.get("GROWATT_FRONT_SITE") or DEFAULT_SITE).rstrip("/")
    _, html = get(site + path)
    out = []
    q = chr(34)
    pat = r'<a[^>]+href=' + q + r'([^' + q + r']*?' + path + r'/([^"/?#]+))' + q + r'[^>]*>(.*?)</a>'
    for m in re.finditer(pat, html, re.S):
        href, slug, inner = m.group(1), m.group(2), m.group(3)
        t = re.search(r"<h6[^>]*>(.*?)</h6>", inner, re.S) or re.search(r"<h[1-5][^>]*>(.*?)</h[1-5]>", inner, re.S)
        title = re.sub(r"<[^>]+>", "", t.group(1)).strip() if t else ""
        if title and slug not in [o["slug"] for o in out]:
            out.append({"slug": slug, "title": title, "url": href})
    return out


def norm(s):
    return re.sub(r"[^a-z0-9]+", "", (s or "").lower())


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    base = argparse.ArgumentParser(add_help=False)
    base.add_argument("--site", default=None, help="前台站点，如 https://th.growatt.com（默认 vn）")
    p = sub.add_parser("cards", parents=[base]); p.add_argument("--path", default="/products")
    p = sub.add_parser("probe", parents=[base]); p.add_argument("--slugs", required=True); p.add_argument("--path", default="/products")
    p = sub.add_parser("match", parents=[base]); p.add_argument("--names", required=True)
    a = ap.parse_args()
    site = a.site
    if a.cmd == "cards":
        for c in cards(a.path, site):
            print(f"{c['slug']:<40} {c['title']}")
    elif a.cmd == "probe":
        host = (site or os.environ.get("GROWATT_FRONT_SITE") or DEFAULT_SITE).rstrip("/")
        for slug in [s.strip() for s in a.slugs.split(",") if s.strip()]:
            try:
                st, html = get(host + a.path + "/" + urllib.parse.quote(slug))
                title = re.search(r"<title>(.*?)</title>", html)
                print(f"{slug:<40} HTTP {st}  title={title.group(1).strip()[:70] if title else ''}")
            except urllib.error.HTTPError as e:
                print(f"{slug:<40} HTTP {e.code}")
            except Exception as e:
                print(f"{slug:<40} ERR {e}")
    elif a.cmd == "match":
        cs = cards(site=site)
        for n in [s.strip() for s in a.names.split(",") if s.strip()]:
            nn = norm(n)
            hit = [c for c in cs if norm(c["title"]) == nn] or [c for c in cs if nn and (nn in norm(c["title"]) or norm(c["title"]) in nn)]
            print(f"{n:<40} -> " + (" ｜ ".join(f"{h['title']} [{h['slug']}]" for h in hit) if hit else "（无同名卡）"))


if __name__ == "__main__":
    main()
