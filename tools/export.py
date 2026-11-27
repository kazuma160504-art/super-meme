"""ダッシュボードのデータ（ArtifactData の out_dir に保存した JSON）から data.json を作る。

使い方: python3 tools/export.py <out_dir> data.json
- メールアドレス・電話番号は消す（公開ページのため）
- 中身が前回と同じなら data.json は書き換えない（書き出し時刻だけの更新はしない）
"""
import glob
import json
import os
import re
import sys
from datetime import datetime, timezone

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE = re.compile(r"(?<!\d)0\d{1,4}-\d{1,4}-\d{3,4}(?!\d)")


def scrub(v):
    if isinstance(v, str):
        return PHONE.sub("", EMAIL.sub("", v)).strip()
    if isinstance(v, list):
        return [scrub(x) for x in v]
    if isinstance(v, dict):
        return {k: scrub(x) for k, x in v.items()}
    return v


def load(src, name):
    rows = []
    for path in sorted(glob.glob(os.path.join(src, name, "*.json"))):
        with open(path, encoding="utf-8") as f:
            doc = json.load(f)
        doc = doc.get("data", doc) if isinstance(doc, dict) and "data" in doc and isinstance(doc["data"], dict) else doc
        doc = {k: v for k, v in doc.items() if not k.startswith("__")}
        doc["id"] = os.path.splitext(os.path.basename(path))[0]
        rows.append(scrub(doc))
    return rows


def main():
    src, out = sys.argv[1], sys.argv[2]
    data = {
        "channels": load(src, "channels"),
        "tasks": load(src, "tasks"),
        "revenues": load(src, "revenues"),
        "museInbox": load(src, "museInbox"),
        "meta": {d["id"]: d for d in load(src, "meta")},
    }
    # Drive のファイルIDは公開しない
    for i, m in enumerate(sorted(data["museInbox"], key=lambda d: d.get("processedAt", ""))):
        m["id"] = "m%d" % (i + 1)
        m.pop("fileId", None)
    if not data["channels"]:
        sys.exit("channels が空です。書き出しを中止しました。")
    old = None
    if os.path.exists(out):
        with open(out, encoding="utf-8") as f:
            old = json.load(f)
            old.pop("exportedAt", None)
    if old == data:
        print("変化なし")
        return
    data["exportedAt"] = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print("data.json を更新しました")


if __name__ == "__main__":
    main()
