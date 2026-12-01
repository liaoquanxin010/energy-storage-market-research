# -*- coding: utf-8 -*-
"""解决方案 英越对照 XML 生成器。
  python build_solution_xml.py --data solution_ci_storage.json --out draft_solution_ci.xml [--audit]
词典：SOL_VI（英文 → 越南语），按原文精确匹配（空白归一化）。
"""
import argparse, html, json, re, sys, io, urllib.request

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")


def esc(s): return html.escape((s or "").strip(), quote=False)
def norm(s): return re.sub(r"\s+", " ", (s or "").strip())


SOL_VI = {
    # ---- 解决方案本级 ----
    "Commercial & Industrial Storage System": "Hệ thống lưu trữ năng lượng thương mại & công nghiệp",
    "Commercial and Industrial Energy Storage System": "Hệ thống lưu trữ năng lượng thương mại và công nghiệp",
    "commercial, industrial, energy storage system": "thương mại, công nghiệp, hệ thống lưu trữ năng lượng",
    "Boost your business efficiency with Growatt’s commercial and industrial storage systems. Our advanced energy storage solutions help reduce operational costs, improve energy security, and support sustainable practices for large-scale enterprises.":
        "Nâng cao hiệu quả kinh doanh với các hệ thống lưu trữ thương mại và công nghiệp của Growatt. Các giải pháp lưu trữ năng lượng tiên tiến của chúng tôi giúp giảm chi phí vận hành, cải thiện an ninh năng lượng và hỗ trợ các hoạt động bền vững cho doanh nghiệp quy mô lớn.",
    # ---- 一级类型 ----
    "Multiple Applications": "Đa dạng ứng dụng",
    "Maximize Self-consumption": "Tối đa hóa tự tiêu thụ",
    "Time of Use": "Khung giờ giá điện (TOU)",
    "Demand Charge": "Phí nhu cầu điện (Demand Charge)",
    "Backup Power": "Nguồn dự phòng",
    "Grid Support": "Hỗ trợ lưới điện",
    "Micro-grid": "Vi lưới",
    "Diverse Solutions": "Đa dạng giải pháp",
    "DC Coupling Solution": "Giải pháp ghép nối DC",
    "AC Coupling Solution": "Giải pháp ghép nối AC",
    "PV+Storage System+Diesel Generator Solution": "Giải pháp PV + Hệ thống lưu trữ + Máy phát diesel",
    "Advantages": "Ưu điểm",
    "Extreme Safety and Reliability": "An toàn & độ tin cậy vượt trội",
    "Smart Management": "Quản lý thông minh",
    "Whole System Service": "Dịch vụ toàn hệ thống",
    # ---- 二级模块标题 ----
    "All-In-One DC-Coupling Solution": "Giải pháp ghép nối DC All-in-One",
    "AC-Coupling Solution": "Giải pháp ghép nối AC",
    "PV+Storage+Diesel Generator Solution": "Giải pháp PV + Hệ thống lưu trữ + Máy phát diesel",
    "DIAGRAM OF COMMERCIAL AND INDUSTRIAL ENERGY STORAGE SYSTEM": "SƠ ĐỒ HỆ THỐNG LƯU TRỮ NĂNG LƯỢNG THƯƠNG MẠI VÀ CÔNG NGHIỆP",
    # ---- 模块描述 ----
    "Storing the surplus solar power into the battery during the day and using it at night, which maximizes the solar energy self-consumption rate.":
        "Lưu phần điện mặt trời dư thừa vào pin vào ban ngày và sử dụng vào ban đêm, giúp tối đa hóa tỷ lệ tự tiêu thụ điện mặt trời.",
    "Charge the battery at off-peak tariff and use it at peak tariff to reduce the electricity bill.":
        "Sạc pin vào giờ giá thấp và sử dụng vào giờ giá cao để giảm hóa đơn tiền điện.",
    "The battery will discharge to offset portions of the load consumption beyond the power demand threshold to reduce the electricity bill.":
        "Pin sẽ xả để bù đắp phần tiêu thụ tải vượt ngưỡng công suất nhu cầu, nhằm giảm hóa đơn tiền điện.",
    "Respond to the demand of power grid  and obtain compensation benefits.":
        "Đáp ứng nhu cầu của lưới điện và nhận các khoản bồi thường.",
    "Collaborating with diverse energy sources to ensure uninterrupted 24/7 power supply in off-grid scenarios.":
        "Phối hợp với nhiều nguồn năng lượng đa dạng để đảm bảo nguồn điện liên tục 24/7 trong các kịch bản ngoài lưới.",
    "Maximizer self-consumption": "Tối đa hóa tự tiêu thụ",
    "Multiple work modes for smart energy management": "Nhiều chế độ hoạt động để quản lý năng lượng thông minh",
    "Support backup power funciton": "Hỗ trợ nguồn dự phòng",
    "Integrated into existing solar system": "Tích hợp vào hệ thống điện mặt trời hiện có",
    "Enhance the solar self-consumption": "Nâng cao tỷ lệ tự tiêu thụ điện mặt trời",
    "Emergency backup power": "Nguồn dự phòng khẩn cấp",
    "Maximize the utilization of clean energy": "Tối đa hóa việc sử dụng năng lượng sạch",
    "Minimize the operational frequency of diesel generators to mitigate environmental pollution":
        "Giảm thiểu tần suất vận hành máy phát diesel nhằm giảm ô nhiễm môi trường",
    "Ensure a consistent 24/7 power supply for primary loads": "Đảm bảo nguồn điện ổn định 24/7 cho các tải chính",
    "Ultra safety and multiple-level protection": "An toàn tuyệt đối và bảo vệ nhiều cấp",
    "Intelligent monitoring of battery operation and reliable temperature regulation":
        "Giám sát thông minh hoạt động pin và điều chỉnh nhiệt độ đáng tin cậy",
    "7*24 monitoring, online smart service": "Giám sát 7*24, dịch vụ thông minh trực tuyến",
    "Remote firmware upgrade, diagnosis and configuration": "Nâng cấp firmware, chẩn đoán và cấu hình từ xa",
    "Online smart cloud service for smart maintenance": "Dịch vụ đám mây thông minh trực tuyến cho bảo trì thông minh",
    "Whole system solution": "Giải pháp toàn hệ thống",
    "Whole system guarantee": "Bảo đảm toàn hệ thống",
    "All Growatt C&I ESS solutions feature a built-in backup port, enabling a seamless transition to backup operation within just 10 ms. During grid outages, PV and battery power work together to maintain a reliable power supply, ensuring uninterrupted operation of critical loads and enhancing overall system resilience.":
        "Tất cả các giải pháp ESS C&I của Growatt đều có cổng dự phòng tích hợp, cho phép chuyển sang chế độ dự phòng liền mạch chỉ trong 10 ms. Khi lưới điện mất điện, điện mặt trời và pin cùng nhau duy trì nguồn cấp đáng tin cậy, đảm bảo các tải quan trọng vận hành không gián đoạn và nâng cao khả năng phục hồi tổng thể của hệ thống.",
}

TYPE_LABEL = {1: "数据展示型", 2: "信息型", 3: "系统图型"}


def lookup(s):
    s = (s or "").strip()
    if s in SOL_VI:
        return SOL_VI[s]
    k = norm(s)
    for kk, v in SOL_VI.items():
        if norm(kk) == k:
            return v
    return s


def collect(data):
    """所有需翻译的英文 → [(where, en)]"""
    out = []
    row = data["cluster_row"]
    for k in ("classify_name", "seo_title", "seo_keywords", "seo_description", "banner_title", "desc"):
        if (row.get(k) or "").strip():
            out.append((f"解决方案/{k}", row[k]))
    for t in data["types"]:
        out.append((f"类型{t['id']}/name", t["name"]))
        for d in json.loads(t.get("description") or "[]"):
            out.append((f"类型{t['id']}/description", d))
    for m in data["modules"]:
        r = m["mod_row"]
        for d in (m["mod_info"].get("data1") or []):
            if d.strip():
                out.append((f"模块{r['id']}/data1", d))
        if (r.get("subtitle") or "").strip():
            out.append((f"模块{r['id']}/subtitle", r["subtitle"]))
    return out


def table(rows):
    return ("<table><colgroup><col width=\"230\"/><col width=\"300\"/><col width=\"300\"/></colgroup>"
            "<thead><tr><th background-color=\"light-gray\"><p>后台位置 / 字段</p></th>"
            "<th background-color=\"light-gray\"><p>English</p></th>"
            "<th background-color=\"light-gray\"><p>Tiếng Việt</p></th></tr></thead><tbody>"
            + "".join("<tr><td vertical-align=\"top\"><p>" + a + "</p></td><td vertical-align=\"top\">" + b + "</td><td vertical-align=\"top\">" + c + "</td></tr>" for a, b, c in rows)
            + "</tbody></table>")


def r(where, en, vi=None):
    return (f"<b>{esc(where)}</b>", f"<p>{esc(en)}</p>", f"<p>{esc(lookup(en) if vi is None else vi)}</p>")


KEEP = set()


def build(data, products):
    row = data["cluster_row"]
    out = [f"<h2>0. 解决方案本级：{esc(row['classify_name'])}</h2>",
           "<p>后台位置：解决方案 → 该行（分类名称 / 链接）→ 行尾「编辑」（SEO 三项）。</p>"]
    rows = [r("分类名称", row["classify_name"]), r("链接（classify_code，不译）", row.get("classify_code") or row.get("code") or "", row.get("classify_code") or row.get("code") or "")]
    for k, lab in (("seo_title", "SEO 标题"), ("seo_keywords", "SEO 关键词"), ("seo_description", "SEO 描述"), ("banner_title", "Banner 标题"), ("desc", "描述")):
        if (row.get(k) or "").strip():
            rows.append(r(lab, row[k]))
    out.append(table(rows))

    cn = ["一", "二", "三", "四", "五", "六"]
    mods_by_type = {}
    for m in data["modules"]:
        mods_by_type.setdefault(m["mod_row"]["cluster2_id"], []).append(m)
    tname = {t["id"]: t["name"] for t in data["types"]}

    for i, t in enumerate(data["types"], 1):
        out.append(f"<h2>{cn[i-1]}、{esc(t['name'])}（后台 id {t['id']}，排序 {t['sort']}）</h2>")
        out.append("<p>后台位置：解决方案 → 该行下方「类型」表格 → 「编辑」弹窗 → 类型名称 / 描述（每条一行）；其下模块在类型行「详情」→ 模块列表中编辑。排序数字越大越靠前。</p>")
        rows = [r("类型名称", t["name"])]
        for j, d in enumerate(json.loads(t.get("description") or "[]"), 1):
            rows.append(r(f"描述 {j}", d))
        out.append(table(rows))

        tmods = sorted(mods_by_type.get(t["id"], []), key=lambda x: x["mod_row"]["sort"], reverse=True)
        for j, m in enumerate(tmods, 1):
            mr, mi = m["mod_row"], m["mod_info"]
            out.append(f"<h3>{i}.{j} {esc(mr['title'])}（模块类型：{TYPE_LABEL.get(mr['type'], mr['type'])} ｜ 后台 id {mr['id']}，排序 {mr['sort']}）</h3>")
            rows = [r("模块标题", mr["title"])]
            if (mi.get("subtitle") or "").strip():
                rows.append(r("副标题", mi["subtitle"]))
            for k, d in enumerate(mi.get("data1") or [], 1):
                if d.strip():
                    rows.append(r(f"描述 {k}", d))
            pv = mi.get("products") or mr.get("products") or ""
            if isinstance(pv, list):
                pv = ",".join((x.get("id") or x.get("product_id") or x.get("name")) if isinstance(x, dict) else str(x) for x in pv)
            pids = [p for p in pv.split(",") if str(p).strip()]
            if pids:
                names = "；".join(products.get(p, f"(id {p})") for p in pids)
                rows.append(("<b>关联产品（系统图标注，型号不译）</b>", f"<p>{esc(names)}</p>", f"<p>{esc(names)}</p>"))
            out.append(table(rows))
            if pids or mr["type"] == 3:
                out.append("<p>系统图模块：前台显示 pic1_url 图片，图片本身需另做越南语版。</p>")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", default="draft_solution_ci.xml")
    ap.add_argument("--audit", action="store_true")
    a = ap.parse_args()
    data = json.load(open(a.data, encoding="utf-8"))
    if a.audit:
        miss = [(w, s) for w, s in collect(data) if lookup(s) == s.strip()]
        print("UNMAPPED:", len(miss))
        for w, s in miss:
            print(f"  [{w}] {s[:120]}")
        return
    # 关联产品名（在线拉取失败时用内置兜底映射）
    FALLBACK_PRODUCTS = {"87": "MIN 2500-6000TL-XH", "88": "MOD 3000-10000TL3-XH",
                         "52": "ARK XH Battery", "89": "APX HV Battery"}
    products = dict(FALLBACK_PRODUCTS)
    try:
        tok = open(os.path.join(os.path.expanduser("~"), ".growatt_admin_token")).read().strip()
        req = urllib.request.Request("https://en.growatt.com/api.php/product_list/index",
                                     data=json.dumps({"page": 1, "limit": 300}).encode(),
                                     headers={"token": tok, "Content-Type": "application/json;charset=UTF-8", "User-Agent": "Mozilla/5.0"})
        online = {str(x["id"]): x.get("product_name", "") for x in json.loads(urllib.request.urlopen(req, timeout=30).read()).get("rows", [])}
        products.update(online)
    except Exception as e:
        print("online product fetch failed, use fallback:", type(e).__name__)
    xml = build(data, products)
    open(a.out, "w", encoding="utf-8").write(xml)
    print("saved", a.out, len(xml))


if __name__ == "__main__":
    main()
