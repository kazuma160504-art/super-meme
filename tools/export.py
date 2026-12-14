"""ダッシュボードのデータ（ArtifactData の out_dir に保存した JSON）から、暗号化した data.enc.json を作る。

使い方: python3 tools/export.py <out_dir>
- keys.json（公開鍵）で暗号化する。パスワードや秘密鍵はここには無い（森さんの端末だけで使う）
- メールアドレス・電話番号は消してから暗号化する
- 中身が前回と同じなら書き換えない
- 平文の data.json があれば消す
"""
import base64
import glob
import hashlib
import json
import os
import re
import sys
from datetime import datetime, timezone

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE = re.compile(r"(?<!\d)0\d{1,4}-\d{1,4}-\d{3,4}(?!\d)")
INFO = b"super-meme v1"


def b64e(b):
    return base64.b64encode(b).decode()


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
        doc = {k: v for k, v in doc.items() if not k.startswith("__")}
        doc["id"] = os.path.splitext(os.path.basename(path))[0]
        rows.append(scrub(doc))
    return rows


def encrypt(pub_raw, plaintext):
    pub = ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), pub_raw)
    eph = ec.generate_private_key(ec.SECP256R1())
    shared = eph.exchange(ec.ECDH(), pub)
    key = HKDF(algorithm=hashes.SHA256(), length=32, salt=b"\x00" * 32, info=INFO).derive(shared)
    iv = os.urandom(12)
    ct = AESGCM(key).encrypt(iv, plaintext, None)
    epk = eph.public_key().public_bytes(Encoding.X962, PublicFormat.UncompressedPoint)
    return {"v": 1, "epk": b64e(epk), "iv": b64e(iv), "ct": b64e(ct)}


def main():
    src = sys.argv[1]
    keys_path = os.path.join(ROOT, "keys.json")
    out = os.path.join(ROOT, "data.enc.json")
    plain = os.path.join(ROOT, "data.json")
    if os.path.exists(plain):
        os.remove(plain)
        print("平文の data.json を消しました")
    if not os.path.exists(keys_path):
        print("keys.json（鍵）がまだありません。書き出しは中止しました。")
        return
    with open(keys_path, encoding="utf-8") as f:
        keys = json.load(f)
    data = {
        "channels": load(src, "channels"),
        "tasks": load(src, "tasks"),
        "revenues": load(src, "revenues"),
        "museInbox": load(src, "museInbox"),
        "meta": {d["id"]: d for d in load(src, "meta")},
    }
    for i, m in enumerate(sorted(data["museInbox"], key=lambda d: d.get("processedAt", ""))):
        m["id"] = "m%d" % (i + 1)
        m.pop("fileId", None)  # Drive のファイルIDは入れない
        m.pop("skipped", None)  # 「反映できず」の記録は公開ページに出さない（12/14 森さんの依頼）
    if not data["channels"]:
        sys.exit("channels が空です。書き出しを中止しました。")
    body = json.dumps(data, ensure_ascii=False, sort_keys=True)
    h = hashlib.sha256((keys["pub"] + body).encode()).hexdigest()
    if os.path.exists(out):
        with open(out, encoding="utf-8") as f:
            if json.load(f).get("h") == h:
                print("変化なし")
                return
    data["exportedAt"] = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    enc = encrypt(base64.b64decode(keys["pub"]), json.dumps(data, ensure_ascii=False).encode())
    enc["h"] = h
    with open(out, "w", encoding="utf-8") as f:
        json.dump(enc, f)
    print("data.enc.json を更新しました")


if __name__ == "__main__":
    main()
