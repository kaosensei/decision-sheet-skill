#!/usr/bin/env python3
"""把 sheet.json 套進 template.html，輸出 index.html 到同一個資料夾。

用法：python3 build.py <sheet資料夾>
資料夾內要有 sheet.json；圖片放 img/，sheet.json 用相對路徑 img/xxx.png 指它。
只做檢查與組裝，不發佈。檢查失敗時印出所有問題並以 exit 1 結束。
"""
import html
import json
import pathlib
import re
import sys

TEMPLATE = pathlib.Path(__file__).resolve().parent.parent / "assets" / "template.html"
KINDS = {"現況", "參考", "方向"}
IMG_EXT = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
ID_RE = re.compile(r"^[A-Za-z0-9_-]+$")


def check(sheet, base):
    errs = []
    def img_ok(src, where):
        p = base / src
        if src.startswith(("http:", "https:", "/")):
            errs.append(f"{where}: 圖片要用相對路徑（遠端圖片在 artifact 裡不會載入）：{src}")
        elif p.suffix.lower() not in IMG_EXT:
            errs.append(f"{where}: 圖片格式只收 png/jpg/webp/gif：{src}")
        elif not p.is_file():
            errs.append(f"{where}: 找不到圖片 {p}")
        elif p.stat().st_size > 1_500_000:
            errs.append(f"{where}: 圖片超過 1.5 MB，先縮圖：{src}")

    for k in ("title", "groups", "decisions"):
        if k not in sheet:
            errs.append(f"缺少頂層欄位 {k}")
    if errs:
        return errs
    gids = {g["id"] for g in sheet["groups"]}
    seen = set()
    for d in sheet["decisions"]:
        did = d.get("id", "?")
        w = f"[{did}]"
        if not ID_RE.match(did):
            errs.append(f"{w} id 只能用英數、- 和 _（它是存檔的 key）")
        if did in seen:
            errs.append(f"{w} id 重複")
        seen.add(did)
        if d.get("group") not in gids:
            errs.append(f"{w} group {d.get('group')} 不在 groups 裡")
        if not d.get("title"):
            errs.append(f"{w} 缺 title")
        opts = d.get("options", [])
        if not d.get("resolved"):
            if len(opts) < 2:
                errs.append(f"{w} 至少要 2 個選項")
            keys = [o.get("key") for o in opts]
            if len(set(keys)) != len(keys) or "other" in keys:
                errs.append(f"{w} 選項 key 重複或用了保留字 other")
            recs = [o for o in opts if o.get("recommended")]
            if len(recs) != 1:
                errs.append(f"{w} 要剛好 1 個 recommended 選項（目前 {len(recs)} 個）")
        for o in opts:
            if o.get("img"):
                img_ok(o["img"]["src"], f"{w} 選項 {o.get('key')}")
        for f in d.get("figures", []):
            if f.get("kind") not in KINDS:
                errs.append(f"{w} 圖的 kind 要是 現況／參考／方向：{f.get('kind')}")
            if f.get("kind") in ("現況", "參考") and not f.get("source"):
                errs.append(f"{w} 現況與參考圖要寫 source（截自哪裡）")
            img_ok(f["src"], f"{w} 圖")
        dg = d.get("diagram")
        if dg:
            svg = dg.get("svg", "")
            if not svg.lstrip().startswith("<svg") or "<script" in svg.lower() or "<foreignobject" in svg.lower():
                errs.append(f"{w} diagram.svg 要是純 <svg>，不能含 script 或 foreignObject")
            if "viewBox" not in svg:
                errs.append(f"{w} diagram.svg 要有 viewBox，才能隨寬度縮放")
    return errs


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    base = pathlib.Path(sys.argv[1]).resolve()
    sheet = json.loads((base / "sheet.json").read_text(encoding="utf-8"))
    errs = check(sheet, base)
    if errs:
        print("sheet.json 有問題：", *errs, sep="\n- ")
        sys.exit(1)
    data = json.dumps(sheet, ensure_ascii=False).replace("<", "\\u003c")
    page = TEMPLATE.read_text(encoding="utf-8")
    page = page.replace("__TITLE__", html.escape(sheet["title"]), 1)
    page = page.replace("/*__SHEET__*/null", data, 1)
    (base / "index.html").write_text(page, encoding="utf-8")
    imgs = sorted({f["src"] for d in sheet["decisions"] for f in d.get("figures", [])}
                  | {o["img"]["src"] for d in sheet["decisions"] for o in d.get("options", []) if o.get("img")})
    print(f"OK：{len(sheet['decisions'])} 題、{len(imgs)} 張圖 → {base / 'index.html'}")
    bare = [d["id"] for d in sheet["decisions"] if not d.get("resolved") and not d.get("diagram")
            and not d.get("figures") and not any(o.get("img") for o in d.get("options", []))]
    if bare:
        print(f"沒有圖的題目（{len(bare)}）：{', '.join(bare)}。逐題確認：研究時看過的範例、現有畫面、脈絡圖都配不上才留白。")
    print("publish_files 要帶的檔案：index.html" + "".join(f", {s}" for s in imgs))


if __name__ == "__main__":
    main()
