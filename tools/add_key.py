"""setup.html で作ったコード（SMKEY1:…）から keys.json を作る。

使い方: python3 tools/add_key.py 'SMKEY1:....'
コードの中身は、公開鍵と「パスワードで鍵をかけた秘密鍵」だけ。パスワードは入っていない。
"""
import base64
import json
import os
import sys

from cryptography.hazmat.primitives.asymmetric import ec

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    code = "".join(sys.argv[1].split())
    assert code.startswith("SMKEY1:"), "SMKEY1: で始まるコードではありません"
    k = json.loads(base64.b64decode(code[len("SMKEY1:"):]))
    assert set(k) >= {"v", "iter", "salt", "iv", "wk", "pub"}, "項目が足りません"
    assert k["v"] == 1 and int(k["iter"]) >= 600000
    ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), base64.b64decode(k["pub"]))  # 形の確認
    assert len(base64.b64decode(k["salt"])) == 16 and len(base64.b64decode(k["iv"])) == 12
    keys = {x: k[x] for x in ("v", "iter", "salt", "iv", "wk", "pub")}
    with open(os.path.join(ROOT, "keys.json"), "w", encoding="utf-8") as f:
        json.dump(keys, f, indent=1)
    print("keys.json を作りました")


if __name__ == "__main__":
    main()
