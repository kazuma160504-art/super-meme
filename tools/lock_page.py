"""ふつうの HTML ページを、super-meme と同じパスワードで開くページに変える。

使い方: python3 tools/lock_page.py <元のHTML> <出力HTML> [アイコンのパス]
- 中身は keys.json の公開鍵で暗号化する（パスワードと秘密鍵は森さんの端末にしかない）
- 同じサイト（kazuma160504-art.github.io）なら「この端末で覚える」も super-meme と共通
- メールアドレス・電話番号は消してから暗号化する
"""
import base64
import json
import os
import re
import sys

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE = re.compile(r"(?<!\d)0\d{1,4}-\d{1,4}-\d{3,4}(?!\d)")
INFO = b"super-meme v1"

PAGE = """<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex, nofollow, noarchive">
<meta name="referrer" content="no-referrer">
<meta name="color-scheme" content="light dark">
<title>収益化</title>
<link rel="apple-touch-icon" href="__ICON__">
<meta name="apple-mobile-web-app-title" content="収益化">
<meta name="apple-mobile-web-app-capable" content="yes">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Zen+Kaku+Gothic+New:wght@400;700&display=swap">
<style>
:root{--bg:#f1f4f0;--panel:#fbfcfa;--ink:#15231b;--ink2:#5f6e66;--line:#dce4de;--a:#1d6a46;--b:#0d3423;--gold:#e2b24c;--err:#c4473a;color-scheme:light}
@media (prefers-color-scheme:dark){:root{--bg:#0e1411;--panel:#151d18;--ink:#e6eee8;--ink2:#9aaaa1;--line:#25322b;--a:#1b5c3d;--b:#0a2619;--gold:#d9ad4e;--err:#e06a5c;color-scheme:dark}}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;min-height:100dvh;display:grid;place-items:center;padding:24px max(16px,env(safe-area-inset-right,0px)) 24px max(16px,env(safe-area-inset-left,0px));
 background:radial-gradient(90% 60% at 50% 0%,color-mix(in srgb,var(--gold) 14%,transparent),transparent 60%),var(--bg);color:var(--ink);
 font-family:"Zen Kaku Gothic New",-apple-system,"Hiragino Sans","Yu Gothic UI",system-ui,sans-serif;-webkit-font-smoothing:antialiased}
form{width:min(340px,100%);background:var(--panel);border:1px solid var(--line);border-radius:22px;padding:26px 22px 22px;display:flex;flex-direction:column;gap:14px;box-shadow:0 1px 2px rgba(15,45,30,.05),0 24px 48px -28px rgba(15,45,30,.45)}
.logo{width:64px;height:64px;border-radius:18px;align-self:center;box-shadow:0 10px 24px -12px rgba(15,45,30,.5)}
h1{font-size:20px;margin:0;text-align:center;letter-spacing:.06em}
input[type=password]{font:inherit;font-size:16px;padding:12px 14px;border:1px solid var(--line);border-radius:12px;background:var(--bg);color:var(--ink)}
input[type=password]:focus-visible{outline:2px solid var(--a);outline-offset:1px}
label.r{display:flex;gap:8px;align-items:center;font-size:14px;color:var(--ink2)}
button{font:inherit;font-size:16px;font-weight:700;letter-spacing:.1em;padding:12px;border:0;border-radius:12px;color:#fff;cursor:pointer;background:linear-gradient(155deg,var(--a),var(--b))}
button:focus-visible{outline:2px solid var(--gold);outline-offset:2px}
button:disabled{opacity:.6}
p{margin:0;font-size:13px;color:var(--ink2);text-align:center}
.err{color:var(--err)}
.u{position:absolute;left:-9999px}
</style></head>
<body>
<form id="f" autocomplete="on">
  <img class="logo" src="__ICON__" alt="" width="64" height="64">
  <h1>収益化</h1>
  <input class="u" type="text" name="username" autocomplete="username" value="super-meme" tabindex="-1" aria-hidden="true">
  <input id="pw" type="password" name="password" autocomplete="current-password" required aria-label="パスワード" placeholder="パスワード">
  <label class="r"><input id="rem" type="checkbox" checked>この端末で覚える</label>
  <button id="go" type="submit">開く</button>
  <p id="msg" role="status"></p>
</form>
<script>
const K = __KEYS__;
const E = __ENC__;
const b64 = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
const tob64 = (b) => { const a = new Uint8Array(b); let s = ""; for (const x of a) s += String.fromCharCode(x); return btoa(s); };
const NAME = "sm-key-" + K.salt.slice(0, 8);
const store = { get(){ try { return localStorage.getItem(NAME); } catch (e) { return null; } },
  set(v){ try { localStorage.setItem(NAME, v); } catch (e) {} }, del(){ try { localStorage.removeItem(NAME); } catch (e) {} } };
async function kekFrom(pw) {
  const k = await crypto.subtle.importKey("raw", new TextEncoder().encode(pw), "PBKDF2", false, ["deriveKey"]);
  return crypto.subtle.deriveKey({ name: "PBKDF2", salt: b64(K.salt), iterations: K.iter, hash: "SHA-256" }, k, { name: "AES-GCM", length: 256 }, true, ["decrypt"]);
}
async function open(kek) {
  const pkcs8 = await crypto.subtle.decrypt({ name: "AES-GCM", iv: b64(K.iv) }, kek, b64(K.wk));
  const priv = await crypto.subtle.importKey("pkcs8", pkcs8, { name: "ECDH", namedCurve: "P-256" }, false, ["deriveBits"]);
  const epk = await crypto.subtle.importKey("raw", b64(E.epk), { name: "ECDH", namedCurve: "P-256" }, false, []);
  const bits = await crypto.subtle.deriveBits({ name: "ECDH", public: epk }, priv, 256);
  const hk = await crypto.subtle.importKey("raw", bits, "HKDF", false, ["deriveKey"]);
  const aes = await crypto.subtle.deriveKey({ name: "HKDF", hash: "SHA-256", salt: new Uint8Array(32), info: new TextEncoder().encode("super-meme v1") }, hk, { name: "AES-GCM", length: 256 }, false, ["decrypt"]);
  const pt = await crypto.subtle.decrypt({ name: "AES-GCM", iv: b64(E.iv) }, aes, b64(E.ct));
  return new TextDecoder().decode(pt);
}
// 読み込みの途中で書き換えると効かないことがあるので、読み込みが終わってから中身を出す
function show(html) {
  const go = () => setTimeout(() => { document.open(); document.write(html); document.close(); }, 0);
  if (document.readyState === "complete") go(); else window.addEventListener("load", go, { once: true });
}
(async () => {
  const msg = document.getElementById("msg"), go = document.getElementById("go");
  const saved = store.get();
  if (saved) {
    go.disabled = true; msg.textContent = "開いています…";
    try { const kek = await crypto.subtle.importKey("raw", b64(saved), "AES-GCM", false, ["decrypt"]); show(await open(kek)); return; }
    catch (e) { store.del(); go.disabled = false; msg.textContent = ""; }
  }
  document.getElementById("f").addEventListener("submit", async (ev) => {
    ev.preventDefault();
    go.disabled = true; msg.className = ""; msg.textContent = "開いています…";
    try {
      const kek = await kekFrom(document.getElementById("pw").value);
      const html = await open(kek);
      if (document.getElementById("rem").checked) store.set(tob64(await crypto.subtle.exportKey("raw", kek)));
      show(html);
    } catch (e) { go.disabled = false; msg.className = "err"; msg.textContent = "パスワードが違います。"; }
  });
})();
</script>
</body></html>
"""


def b64e(b):
    return base64.b64encode(b).decode()


def encrypt(pub_raw, plaintext):
    pub = ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), pub_raw)
    eph = ec.generate_private_key(ec.SECP256R1())
    key = HKDF(algorithm=hashes.SHA256(), length=32, salt=b"\x00" * 32, info=INFO).derive(eph.exchange(ec.ECDH(), pub))
    iv = os.urandom(12)
    ct = AESGCM(key).encrypt(iv, plaintext, None)
    epk = eph.public_key().public_bytes(Encoding.X962, PublicFormat.UncompressedPoint)
    return {"epk": b64e(epk), "iv": b64e(iv), "ct": b64e(ct)}


def main():
    src, out = sys.argv[1], sys.argv[2]
    icon = sys.argv[3] if len(sys.argv) > 3 else "apple-touch-icon.png"
    html = open(src, encoding="utf-8").read()
    if '"epk"' in html and "sm-key-" in html:
        sys.exit("すでに鍵がかかっているページです。")
    html = PHONE.sub("", EMAIL.sub("", html))
    keys = json.load(open(os.path.join(ROOT, "keys.json"), encoding="utf-8"))
    enc = encrypt(base64.b64decode(keys["pub"]), html.encode("utf-8"))
    k = {x: keys[x] for x in ("v", "iter", "salt", "iv", "wk")}
    page = PAGE.replace("__ICON__", icon).replace("__KEYS__", json.dumps(k)).replace("__ENC__", json.dumps(enc))
    open(out, "w", encoding="utf-8").write(page)
    print("鍵をかけたページを作りました:", out)


if __name__ == "__main__":
    main()
