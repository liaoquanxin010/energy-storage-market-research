#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
解析客户提交的 PPT：逐页输出文本、红框/红底形状（= 去除项）、备注。
  python parse_ppt.py "Product list in Vietnam.pptx" [--out ppt_products.json] [--slides 10-12]
红框判定：轮廓线或填充 R>180, G<120, B<120。整页截图时文字识别不到，需 Read 图片补齐。
"""
import argparse, io, json, sys
from pptx import Presentation
from pptx.util import Emu

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")


def cm(v):
    return round(Emu(v).cm, 1) if v is not None else None


def is_red(c):
    s = str(c or "")
    try:
        r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
        return r > 180 and g < 120 and b < 120
    except Exception:
        return False


def parse(path, slides=None):
    prs = Presentation(path)
    result = []
    for si, slide in enumerate(prs.slides, start=1):
        if slides and not (slides[0] <= si <= slides[1]):
            continue
        texts, reds = [], []
        for sh in slide.shapes:
            box = (cm(sh.left), cm(sh.top), cm(sh.width), cm(sh.height))
            t = " | ".join(p.text for p in sh.text_frame.paragraphs if p.text.strip()) if sh.has_text_frame else ""
            red = False
            try:
                red = bool(sh.line and sh.line.color and sh.line.color.type is not None and is_red(sh.line.color.rgb))
            except Exception:
                pass
            try:
                red = red or (sh.fill.type == 1 and is_red(sh.fill.fore_color.rgb))
            except Exception:
                pass
            if t:
                texts.append({"box": box, "text": t})
            if red:
                reds.append({"box": box, "text": t})
        notes = slide.notes_slide.notes_text_frame.text.strip() if slide.has_notes_slide else ""
        result.append({"slide": si, "texts": texts, "red": reds, "notes": notes})
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pptx"); ap.add_argument("--out"); ap.add_argument("--slides")
    a = ap.parse_args()
    rng = tuple(int(x) for x in a.slides.split("-")) if a.slides else None
    res = parse(a.pptx, rng)
    if a.out:
        json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    for s in res:
        print(f"\n===== Slide {s['slide']} =====")
        for t in s["texts"]:
            print(f"  TXT {t['box']} :: {t['text']}")
        for r in s["red"]:
            print(f"  RED {r['box']} :: {r['text']}")
        if s["notes"]:
            print("  NOTES ::", s["notes"][:300])


if __name__ == "__main__":
    main()
