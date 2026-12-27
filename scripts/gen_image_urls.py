#!/usr/bin/env python3
"""images/ 配下の画像を走査して IMAGE_URLS.md（URL一覧）を生成する。

note記事由来の画像は images/.processed.json の記事情報と突き合わせ、記事ごとに章立てする。
それ以外（icon/ など）は「その他」としてまとめる。
"""
import json
import os
import re
from collections import defaultdict

REPO = "tech-streamline/oneup-engineer-assets"
BRANCH = "main"
RAW_BASE = f"https://raw.githubusercontent.com/{REPO}/{BRANCH}"
CREATOR = os.environ.get("NOTE_CREATOR", "oneup_engineer")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMAGES_DIR = os.path.join(ROOT, "images")
MANIFEST = os.path.join(IMAGES_DIR, ".processed.json")
OUTPUT = os.path.join(ROOT, "IMAGE_URLS.md")

EXTS = (".jpg", ".jpeg", ".png", ".gif", ".webp")
# thumbnail_<key>.<ext> / <key>_body<n>.<ext>
NOTE_RE = re.compile(r"^(?:thumbnail_(?P<k1>n[0-9a-f]+)|(?P<k2>n[0-9a-f]+)_body(?P<n>\d+))\.")


def sort_key(name):
    """thumbnail を先頭に、body は数値順に並べる。"""
    m = NOTE_RE.match(name)
    if not m:
        return (2, 0, name)
    if m.group("k1"):
        return (0, 0, name)
    return (1, int(m.group("n")), name)


def main():
    manifest = {}
    if os.path.exists(MANIFEST):
        with open(MANIFEST, encoding="utf-8") as f:
            manifest = json.load(f)

    by_article = defaultdict(list)  # key -> [(relpath, filename)]
    others = []
    for dirpath, _dirnames, filenames in os.walk(IMAGES_DIR):
        for fn in filenames:
            if not fn.lower().endswith(EXTS):
                continue
            rel = os.path.relpath(os.path.join(dirpath, fn), ROOT).replace(os.sep, "/")
            m = NOTE_RE.match(fn)
            key = (m.group("k1") or m.group("k2")) if m else None
            if key and key in manifest:
                by_article[key].append((rel, fn))
            else:
                others.append((rel, fn))

    lines = [
        "# 画像URL一覧",
        "",
        f"`{REPO}` の `{BRANCH}` ブランチにある画像の直リンク一覧。",
        "",
        "> このファイルは `scripts/gen_image_urls.py` で自動生成される。手で編集しない。",
        "",
    ]

    # 記事は新しい日付順
    ordered = sorted(
        by_article.items(),
        key=lambda kv: (manifest[kv[0]]["date"], kv[0]),
        reverse=True,
    )
    for key, files in ordered:
        info = manifest[key]
        lines += [
            f"## {info['date']}｜{info['title']}",
            "",
            f"記事: <https://note.com/{CREATOR}/n/{key}>",
            "",
            "| ファイル | URL |",
            "| --- | --- |",
        ]
        for rel, fn in sorted(files, key=lambda t: sort_key(t[1])):
            label = "サムネイル" if fn.startswith("thumbnail_") else fn.split("_body")[-1].split(".")[0] + "枚目"
            lines.append(f"| {label} (`{fn}`) | {RAW_BASE}/{rel} |")
        lines.append("")

    if others:
        lines += ["## その他（アイコン等）", "", "| ファイル | URL |", "| --- | --- |"]
        for rel, fn in sorted(others):
            lines.append(f"| `{rel.replace('images/', '')}` | {RAW_BASE}/{rel} |")
        lines.append("")

    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    total = sum(len(v) for v in by_article.values()) + len(others)
    print(f"IMAGE_URLS.md を生成（記事 {len(by_article)} 件 / 画像 {total} 枚）")


if __name__ == "__main__":
    main()
