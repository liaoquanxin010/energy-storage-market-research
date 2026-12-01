#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Growatt 官网后台（默认 en.growatt.com/admin，其他语言站加 --base https://xx.growatt.com）数据直连工具。

  python admin_api.py find-token [--scan-only]   # 从本机 Chrome 登录态找可用 token，缓存到 ~/.growatt_admin_token[_<lang>]
  python admin_api.py list   [--out list.json]    # 产品列表（id / 名称 / code / 分类 / 状态）
  python admin_api.py search --query "ALP"        # 在产品列表里模糊搜
  python admin_api.py info   --ids 203,212 --out details.json
  python admin_api.py post   --path /page_solution.cluster/index --body '{"page":1,"limit":100}'   # 任意接口探测（路径查 references/api_endpoints.md）

API：POST https://<lang>.growatt.com/api.php<path>，请求头 token=<后台登录令牌>，JSON body。
返回 Session timeout 时重新 find-token。只调 index/info 只读接口，不用 save/del。
"""
import argparse, glob, json, os, re, shutil, sys, tempfile, io
import urllib.request, urllib.error

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
# 其他语言站：python admin_api.py post --base https://th.growatt.com --path ... 或设环境变量 GROWATT_ADMIN_BASE
DEFAULT_SITE = "https://en.growatt.com"
SITE = os.environ.get("GROWATT_ADMIN_BASE", "").rstrip("/") or DEFAULT_SITE


def api_base(site=None):
    s = (site or SITE).rstrip("/")
    return s + ("/api.php" if not s.endswith("/api.php") else "")


def token_cache(site=None):
    host = re.sub(r"^https?://", "", (site or SITE)).split("/")[0].split(".")[0]
    return os.path.join(os.path.expanduser("~"), ".growatt_admin_token" if host == "en" else f".growatt_admin_token_{host}")


TOKEN_CACHE = token_cache()
LEVELDB = os.environ.get("GROWATT_LDB_DIR") or os.path.join(
    os.environ.get("LOCALAPPDATA", ""), r"Google\Chrome\User Data\Default\Local Storage\leveldb")
HEX32 = re.compile(rb"(?<![0-9a-f])[0-9a-f]{32}(?![0-9a-f])")


def post(path, payload, token, site=None):
    req = urllib.request.Request(api_base(site) + path, data=json.dumps(payload).encode(), headers={
        "token": token, "Content-Type": "application/json;charset=UTF-8", "User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def token_alive(token, site=None):
    try:
        d = post("/product_list/index", {"page": 1, "limit": 1}, token, site)
        return bool(d.get("rows"))
    except Exception:
        return False


def scan_candidates(site=None):
    # 只读复制 leveldb（Chrome 运行中文件被锁），扫描目标站 origin / token 键附近的 32 位 hex
    origin = re.escape(("_https://" + re.sub(r"^https?://", "", (site or SITE)).split("/")[0]).encode())
    tmp = tempfile.mkdtemp(prefix="chrome_ldb_")
    cands = []
    try:
        for f in glob.glob(os.path.join(LEVELDB, "*")):
            if not os.path.isfile(f):
                continue
            try:
                shutil.copy2(f, tmp)
            except Exception:
                continue
        for f in glob.glob(os.path.join(tmp, "*")):
            data = open(f, "rb").read()
            for m in re.finditer(origin + rb"|token", data):
                s, e = max(0, m.start() - 600), min(len(data), m.end() + 600)
                for h in HEX32.findall(data[s:e]):
                    cands.append(h.decode())
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return list(dict.fromkeys(cands))


def find_token(scan_only=False, site=None):
    cache = token_cache(site)
    cands = scan_candidates(site)
    if scan_only:
        for c in cands:
            print(c, "alive" if token_alive(c, site) else "dead")
        print("candidates:", len(cands))
        return None
    for c in cands:
        if token_alive(c, site):
            open(cache, "w").write(c)
            print("token OK:", c[:6] + "..." + c[-4:], "(cached to", cache + ")")
            return c
    print("No live token found. 请确认主 Chrome 已登录", site or SITE, "/admin 后重试。")
    sys.exit(2)


def get_token(site=None):
    cache = token_cache(site)
    if os.path.exists(cache):
        t = open(cache).read().strip()
        if token_alive(t, site):
            return t
    return find_token(site=site)


def norm(s):
    return re.sub(r"[^a-z0-9]+", "", (s or "").lower())


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    base = argparse.ArgumentParser(add_help=False)
    base.add_argument("--base", default=None, help="站点，如 https://th.growatt.com（默认 en）")
    p = sub.add_parser("find-token", parents=[base]); p.add_argument("--scan-only", action="store_true")
    p = sub.add_parser("list", parents=[base]); p.add_argument("--out")
    p = sub.add_parser("info", parents=[base]); p.add_argument("--ids", required=True); p.add_argument("--out", default="admin_product_details.json")
    p = sub.add_parser("search", parents=[base]); p.add_argument("--query", required=True)
    p = sub.add_parser("post", parents=[base]); p.add_argument("--path", required=True); p.add_argument("--body", default="{}"); p.add_argument("--out")
    a = ap.parse_args()
    site = a.base

    if a.cmd == "find-token":
        find_token(a.scan_only, site); return
    tok = get_token(site)

    if a.cmd == "post":
        d = post(a.path, json.loads(a.body), tok, site)
        s = json.dumps(d, ensure_ascii=False, indent=2)
        if a.out:
            open(a.out, "w", encoding="utf-8").write(s); print("saved", a.out, len(s))
        else:
            print(s[:6000])
        return

    lst = post("/product_list/index", {"page": 1, "limit": 300}, tok, site)
    rows = lst.get("rows") or []
    if a.cmd == "list":
        if a.out:
            json.dump(rows, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        for r in rows:
            print(f"{r['id']:>4} | {r.get('group_name',''):<24} | {r.get('product_name',''):<48} | {r.get('product_code','')} | status={r.get('status')}")
        print("total:", len(rows))
    elif a.cmd == "search":
        q = norm(a.query)
        for r in rows:
            n = r.get("product_name", "") + " " + r.get("product_code", "")
            if q in norm(n):
                print(f"{r['id']:>4} | {r.get('group_name',''):<24} | {r.get('product_name',''):<48} | {r.get('product_code','')}")
    elif a.cmd == "info":
        byid = {r["id"]: r for r in rows}
        out = []
        for sid in [int(x) for x in a.ids.split(",") if x.strip()]:
            row = byid.get(sid)
            if not row:
                print(sid, "NOT IN LIST"); continue
            info = post("/product_list/info", {"id": sid}, tok, site)
            out.append({"folder": row.get("product_name"), "id": sid, "code": row.get("product_code"), "row": row, "info": info})
            d = info.get("data") or {}
            print(f"{row.get('product_name')} | id={sid} | code={row.get('product_code')} | label2={len(d.get('product_label2') or [])} "
                  f"attr={len(d.get('pro_attr') or [])} info={len(d.get('pro_info') or [])} faqs={len(d.get('product_faqs') or [])} intro={bool(d.get('introduce_introduction'))}")
        json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print("saved", a.out)


if __name__ == "__main__":
    main()
