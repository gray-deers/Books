#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Report completeness statistics for translation units.

For each unit (or all units) compare the translated Markdown against the
extracted English source text: word ratio, section headings, tail, and
suspicious lines that look like untranslated English prose.

Usage:  python3 _build/check_translation.py [unit ...]
"""
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PDF = ROOT.parent / "theartofexploitdev.pdf"
SRC_DIR = Path("/tmp/opencode/taoxd/src")
TRANS = ROOT / "_src_dev" / "translation"

RANGES = {
    "front": (1, 15),
    **{f"{i:02d}": (s, e) for i, (s, e) in enumerate([
        (18, 31), (32, 67), (68, 77), (78, 93), (94, 115), (116, 127), (128, 149),
        (150, 159), (160, 185), (186, 209), (210, 233), (234, 241), (242, 267),
        (268, 291), (292, 311), (312, 333), (334, 353), (354, 365), (366, 387),
        (388, 409), (410, 427), (428, 451), (452, 459), (460, 473), (474, 491),
        (492, 513), (514, 535), (536, 559), (560, 583), (584, 605), (606, 625),
        (626, 647), (648, 657), (658, 675)], 1)},
    "appendix-a": (676, 681), "appendix-b": (682, 687), "appendix-c": (688, 695),
    "appendix-d": (696, 701), "appendix-e": (702, 705),
}

FA_RE = re.compile(r"[\u0600-\u06FF]")


def source_text(unit):
    p = SRC_DIR / f"{unit}.txt"
    if p.is_file():
        return p.read_text(encoding="utf-8", errors="replace")
    s, e = RANGES[unit]
    out = subprocess.run(["pdftotext", "-f", str(s), "-l", str(e), "-layout", str(PDF), "-"],
                         capture_output=True, text=True, check=True).stdout
    SRC_DIR.mkdir(parents=True, exist_ok=True)
    p.write_text(out, encoding="utf-8")
    return out


def check(unit):
    md = TRANS / f"{unit}.md"
    src = source_text(unit)
    src_words = len(src.split())
    if not md.is_file():
        return {"unit": unit, "status": "MISSING", "src_words": src_words}
    text = md.read_text(encoding="utf-8")
    words = len(text.split())
    heads = re.findall(r"^#{2,3} .+$", text, re.M)
    title = text.splitlines()[0] if text.strip() else ""
    # English prose heuristic: lines inside paragraphs (not code fences) with many Latin words and no Persian
    in_code = False
    suspects = []
    for ln in text.splitlines():
        if ln.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code or not ln.strip() or ln.lstrip().startswith(("|", ">", "#", "-", "*")) and FA_RE.search(ln):
            continue
        if ln.lstrip().startswith(("|", "#", ">", "-")) and not FA_RE.search(ln):
            continue
        if FA_RE.search(ln):
            continue
        latin = len(re.findall(r"[A-Za-z]{2,}", ln))
        if len(ln.split()) >= 9 and latin >= 7:
            suspects.append(ln.strip()[:110])
    return {
        "unit": unit, "status": "ok", "title": title[:70], "md_words": words,
        "src_words": src_words, "ratio": round(words / max(1, src_words), 2),
        "h2": sum(1 for h in heads if h.startswith("## ")),
        "h3": sum(1 for h in heads if h.startswith("### ")),
        "code_fences": text.count("```") // 2,
        "tables": len(re.findall(r"^\|.*\|\s*$", text, re.M)),
        "callouts": len(re.findall(r"^> \*\*(?:نکته|هشدار|مهم|توجه|ترفند)", text, re.M)),
        "captions": len(re.findall(r"^\*\*(?:شکل|جدول|لیستینگ|نمودار)\b", text, re.M)),
        "suspects": suspects[:3],
    }


def main():
    units = sys.argv[1:] or list(RANGES)
    for u in units:
        r = check(u)
        if r["status"] == "MISSING":
            print(f"{u:12s} MISSING (src {r['src_words']} words)")
            continue
        print(f"{u:12s} {r['md_words']:6d}w / src {r['src_words']:5d}w  ratio {r['ratio']:.2f}  "
              f"h2={r['h2']} h3={r['h3']} code={r['code_fences']} tbl={r['tables']} "
              f"call={r['callouts']} cap={r['captions']}  | {r['title']}")
        for s in r["suspects"]:
            print(f"             SUSPECT: {s}")


if __name__ == "__main__":
    main()
