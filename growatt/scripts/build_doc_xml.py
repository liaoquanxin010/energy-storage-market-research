#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
产品 details.json（admin_api.py info 产出）→ 飞书三列对照表 XML。
  python build_doc_xml.py --details details.json --start 32 --out draft.xml
  python build_doc_xml.py --details details.json --audit      # 列出词典未覆盖的英文
词典 ../references/glossary_vi.json（CAT_VI, LABEL_VI, GROUP_VI, VALUE_VI, INFO_T_VI, INFO_D_VI, INTRO_TITLE_VI,
INTRO_VI, FAQ_Q_VI, FAQ_A_VI, PLATFORM_VI, KEEP_VI）。空字段不输出；标签 product_label2 为空回退 product_label。
"""
import argparse, html, json, os, re, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
GLOSSARY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "references", "glossary_vi.json")
KEEP_AS_IS = re.compile(r"^(IP\s?\d+|[\d.,]+\s?(kW|kWh|V|Vac|Vdc|A|Ah|%|°C|℃)\S*|[\d\s\-/~–.]+(kW|kWh|Vac|Vdc|A)*)$")
KEEP = set()


def esc(s): return html.escape((s or "").strip(), quote=False)
def br(s): return esc(s).replace("\n", "<br/>")
def norm(s): return re.sub(r"\s+", " ", (s or "").strip())


def lookup(dic, s):
    s = (s or "").strip()
    if not s:
        return ""
    if s in dic:
        return dic[s]
    key = norm(s)
    for k in dic:
        if norm(k) == key:
            return dic[k]
    return s


def keep(s):
    return norm(s) in KEEP or bool(KEEP_AS_IS.match(norm(s)))


def labels_of(data):
    l2 = [(t.get("label") or "").strip() for t in (data.get("product_label2") or []) if isinstance(t, dict) and (t.get("label") or "").strip()]
    if l2:
        return l2
    pl = data.get("product_label")
    if isinstance(pl, str):
        return [x.strip() for x in re.split(r"[,，|｜;；/]+", pl) if x.strip()]
    return [x.strip() for x in (pl or []) if isinstance(x, str) and x.strip()]


def named(data, key):
    return [(t.get("name") or "").strip() for t in (data.get(key) or []) if isinstance(t, dict) and (t.get("name") or "").strip()]


def strings_of(data):
    out = []
    for g in data.get("pro_attr") or []:
        if (g.get("name") or "").strip():
            out.append(("GROUP_VI", g["name"]))
        for v in g.get("value") or []:
            if (v or "").strip():
                out.append(("VALUE_VI", v))
    for b in data.get("pro_info") or []:
        if (b.get("color_title") or b.get("title") or "").strip():
            out.append(("INFO_T_VI", b.get("color_title") or b.get("title")))
        if (b.get("description") or "").strip():
            out.append(("INFO_D_VI", b["description"]))
    for f in data.get("product_faqs") or []:
        for k, d in (("q", "FAQ_Q_VI"), ("a", "FAQ_A_VI")):
            if (f.get(k) or "").strip():
                out.append((d, f[k]))
    if (data.get("introduce_title") or "").strip():
        out.append(("INTRO_TITLE_VI", data["introduce_title"]))
    if (data.get("introduce_introduction") or "").strip():
        out.append(("INTRO_VI", data["introduce_introduction"]))
    return out


def audit(d, G):
    issues = []
    for x in d:
        data = x["info"]["data"]; f = x.get("folder") or x.get("id")
        cat = (x.get("row") or {}).get("group_name")
        if cat and lookup(G["CAT_VI"], cat) == cat.strip() and not keep(cat):
            issues.append((f, "CAT_VI", cat))
        for l in labels_of(data):
            if lookup(G["LABEL_VI"], l) == l and not keep(l):
                issues.append((f, "LABEL_VI", l))
        for dic, s in strings_of(data):
            if lookup(G[dic], s) == s.strip() and not keep(s):
                issues.append((f, dic, s))
    print("UNMAPPED:", len(issues) if issues else 0)
    for f, w, s in issues:
        print(f"  [{f} / {w}] {norm(s)[:110]}")
    return 1 if issues else 0


def build(d, G, start):
    out = []
    for idx, x in enumerate(d, start):
        data = x["info"]["data"]; row = x.get("row") or {}
        cat = (row.get("group_name") or "").strip()
        labels = labels_of(data)
        devices, platforms = named(data, "supported_devices"), named(data, "supported_platform")
        intro_t = (data.get("introduce_title") or "").strip()
        intro = (data.get("introduce_introduction") or "").strip()
        rows = []

        def r3(label, en, vi):
            rows.append("<tr>" f"<td vertical-align=\"top\"><p><b>{esc(label)}</b></p></td>"
                        f"<td vertical-align=\"top\">{en}</td><td vertical-align=\"top\">{vi}</td></tr>")

        r3("产品名称 / Tên sản phẩm", f"<p>{esc(data['product_name'])}</p>", f"<p>{esc(data['product_name'])}</p>")
        r3("Code / Mã Code (slug)", f"<p>{esc(data['product_code'])}</p>", f"<p>{esc(data['product_code'])}</p>")
        if cat:
            r3("所属分类 / Danh mục", f"<p>{esc(cat)}</p>", f"<p>{esc(lookup(G['CAT_VI'], cat))}</p>")
        if labels:
            r3("产品标签 / Nhãn sản phẩm", f"<p>{esc(' ｜ '.join(labels))}</p>", f"<p>{esc(' ｜ '.join(lookup(G['LABEL_VI'], l) for l in labels))}</p>")
        if intro_t:
            r3("介绍标题 / Tiêu đề giới thiệu", f"<p>{esc(intro_t)}</p>", f"<p>{esc(lookup(G['INTRO_TITLE_VI'], intro_t))}</p>")
        if intro:
            r3("产品介绍简述 / Mô tả giới thiệu", f"<p>{br(intro)}</p>", f"<p>{br(lookup(G['INTRO_VI'], intro))}</p>")
        if data.get("pro_attr"):
            def attr(side):
                parts = ["<ul>"]
                for g in data["pro_attr"]:
                    gn = (g.get("name") or "").strip()
                    vals = [v for v in (g.get("value") or []) if (v or "").strip()]
                    gname = gn if side == "en" else lookup(G["GROUP_VI"], gn)
                    parts.append(f"<li><b>{esc(gname)}</b>" if gname else "<li>")
                    if vals:
                        parts.append("<ul>" + "".join(f"<li>{esc(v if side == 'en' else lookup(G['VALUE_VI'], v))}</li>" for v in vals) + "</ul>")
                    parts.append("</li>")
                parts.append("</ul>")
                return "".join(parts)
            r3("产品属性 / Thuộc tính", attr("en"), attr("vi"))
        if data.get("pro_info"):
            def info(side):
                parts = ["<ol>"]
                for b in data["pro_info"]:
                    t = (b.get("color_title") or b.get("title") or "").strip()
                    ds = (b.get("description") or "").strip()
                    if side == "vi":
                        t, ds = lookup(G["INFO_T_VI"], t), lookup(G["INFO_D_VI"], ds)
                    parts.append(f"<li><b>{esc(t)}</b>" + (f"<br/>{br(ds)}" if ds else "") + "</li>")
                parts.append("</ol>")
                return "".join(parts)
            r3("图文亮点 / Điểm nổi bật", info("en"), info("vi"))
        if devices:
            r3("关联设备 / Thiết bị hỗ trợ", "<ul>" + "".join(f"<li>{esc(n)}</li>" for n in devices) + "</ul>", "<ul>" + "".join(f"<li>{esc(n)}</li>" for n in devices) + "</ul>")
        if platforms:
            r3("关联平台 / Nền tảng hỗ trợ", "<ul>" + "".join(f"<li>{esc(n)}</li>" for n in platforms) + "</ul>", "<ul>" + "".join(f"<li>{esc(lookup(G['PLATFORM_VI'], n))}</li>" for n in platforms) + "</ul>")
        if data.get("product_faqs"):
            def faq(side):
                parts = ["<ol>"]
                for f in data["product_faqs"]:
                    q, a = (f.get("q") or "").strip(), (f.get("a") or "").strip()
                    if side == "vi":
                        q, a = lookup(G["FAQ_Q_VI"], q), lookup(G["FAQ_A_VI"], a)
                    parts.append(f"<li><b>{esc(q)}</b><br/>{br(a)}</li>")
                parts.append("</ol>")
                return "".join(parts)
            r3("常见问题 / Câu hỏi thường gặp", faq("en"), faq("vi"))

        out.append(f"<h2>{idx}. {esc(x.get('folder') or data['product_name'])}</h2>")
        out.append("<table><colgroup><col width=\"150\"/><col width=\"335\"/><col width=\"335\"/></colgroup>"
                   "<thead><tr><th background-color=\"light-gray\"><p>字段</p></th>"
                   "<th background-color=\"light-gray\"><p>English</p></th>"
                   "<th background-color=\"light-gray\"><p>Tiếng Việt</p></th></tr></thead>"
                   "<tbody>" + "".join(rows) + "</tbody></table>")
        out.append("<p></p>")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--details", required=True); ap.add_argument("--glossary", default=GLOSSARY)
    ap.add_argument("--start", type=int, default=1); ap.add_argument("--out", default="draft.xml")
    ap.add_argument("--audit", action="store_true")
    a = ap.parse_args()
    d = json.load(open(a.details, encoding="utf-8"))
    G = json.load(open(a.glossary, encoding="utf-8"))
    KEEP.update(norm(x) for x in G.get("KEEP_VI", []))
    if a.audit:
        sys.exit(audit(d, G))
    xml = build(d, G, a.start)
    open(a.out, "w", encoding="utf-8").write(xml)
    print("saved", a.out, "sections", len(d), "chars", len(xml))


if __name__ == "__main__":
    main()
