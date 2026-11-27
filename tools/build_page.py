"""Claude のダッシュボード（アーティファクトの HTML）から、パスワードで開く表示専用の index.html を作る。

使い方: python3 tools/build_page.py <ダッシュボード.html>
- データは data.enc.json（暗号化）から読む。鍵は keys.json、パスワードは森さんの端末で入力。
- 見た目は「収支」ページ（/kz/）に合わせた緑×金。
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

HEAD = """<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex, nofollow, noarchive">
<meta name="referrer" content="no-referrer">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#1d6a46">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="icon" type="image/png" sizes="32x32" href="favicon-32.png">
<link rel="manifest" href="manifest.webmanifest">
<meta name="apple-mobile-web-app-title" content="収益化">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Zen+Kaku+Gothic+New:wght@400;500;700&display=swap">
<style>[hidden] { display: none !important; }</style>
"""

# 緑×金（/kz/ の配色）。元の配色の上に重ねる
THEME = """<style>
:root {
  --bg: #f1f4f0; --surface: #fbfcfa; --sunk: #e9efea; --ink: #15231b; --muted: #5f6e66; --line: #dce4de; --line-strong: #c3cfc6;
  --accent: #1d6a46; --accent-ink: #ffffff; --accent-soft: #e0eee6;
  --gold: #8a6414; --gold-bg: #f6ecd3;
  --f-body: "Zen Kaku Gothic New", "Noto Sans JP", "Hiragino Sans", "Yu Gothic UI", system-ui, sans-serif;
  --f-title: "Zen Kaku Gothic New", "Hiragino Sans", system-ui, sans-serif;
  --shadow: 0 1px 2px rgba(15, 45, 30, .05), 0 18px 36px -26px rgba(15, 45, 30, .45);
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --bg: #0e1411; --surface: #151d18; --sunk: #111915; --ink: #e6eee8; --muted: #9aaaa1; --line: #25322b; --line-strong: #34463b;
    --accent: #6fc79a; --accent-ink: #0b1a12; --accent-soft: #173226;
    --gold: #d9ad4e; --gold-bg: #2a2414;
    --shadow: 0 1px 2px rgba(0, 0, 0, .3), 0 18px 36px -26px rgba(0, 0, 0, .7);
  }
}
body { background: radial-gradient(90% 520px at 50% 0%, color-mix(in srgb, #e2b24c 13%, transparent), transparent 70%) no-repeat, var(--bg); -webkit-font-smoothing: antialiased; }
h1 { letter-spacing: .06em; }
button.primary { background: linear-gradient(155deg, var(--accent), #0d3423); border-color: transparent; }
@media (prefers-color-scheme: dark) { button.primary { background: linear-gradient(155deg, #1b5c3d, #0a2619); color: #fff; } }

/* 鍵の画面 */
.lock { min-height: 100vh; min-height: 100dvh; display: grid; place-items: center; padding: 24px max(16px, env(safe-area-inset-right, 0px)) 24px max(16px, env(safe-area-inset-left, 0px)); }
.lock form { width: min(340px, 100%); background: var(--surface); border: 1px solid var(--line); border-radius: 22px; padding: 26px 22px 22px; display: flex; flex-direction: column; gap: 14px; box-shadow: 0 1px 2px rgba(15, 45, 30, .05), 0 24px 48px -28px rgba(15, 45, 30, .45); }
.lock .logo { width: 64px; height: 64px; border-radius: 18px; align-self: center; box-shadow: 0 10px 24px -12px rgba(15, 45, 30, .5); }
.lock h1 { font-size: 20px; margin: 0; text-align: center; letter-spacing: .06em; font-family: var(--f-body); }
.lock input[type=password] { font: inherit; font-size: 16px; padding: 12px 14px; border: 1px solid var(--line); border-radius: 12px; background: var(--bg); color: var(--ink); width: 100%; }
.lock input[type=password]:focus-visible { outline: 2px solid var(--accent); outline-offset: 1px; }
.lock label.r { display: flex; gap: 8px; align-items: center; font-size: 14px; color: var(--muted); }
.lock button { font: inherit; font-size: 16px; font-weight: 700; letter-spacing: .1em; padding: 12px; border: 0; border-radius: 12px; color: #fff; cursor: pointer; background: linear-gradient(155deg, #1d6a46, #0d3423); min-height: 0; }
.lock button:focus-visible { outline: 2px solid #e2b24c; outline-offset: 2px; }
.lock button:disabled { opacity: .6; }
.lock p { margin: 0; font-size: 13px; color: var(--muted); text-align: center; }
.lock p a { color: var(--accent); }
.lock .err { color: var(--red); }
.lock .u { position: absolute; left: -9999px; }
.forget { max-width: 600px; margin: 0 auto 32px; padding: 0 16px; font-size: 12px; text-align: center; }
.forget a { color: var(--muted); }
</style>
"""

LOCK = """<div class="lock" id="lock">
  <form id="lf" autocomplete="on">
    <img class="logo" src="apple-touch-icon.png" alt="" width="64" height="64">
    <h1>収益化</h1>
    <input class="u" type="text" name="username" autocomplete="username" value="super-meme" tabindex="-1" aria-hidden="true">
    <input id="pw" type="password" name="password" autocomplete="current-password" required aria-label="パスワード" placeholder="パスワード">
    <label class="r"><input id="rem" type="checkbox" checked>この端末で覚える</label>
    <button id="go" type="submit">開く</button>
    <p id="msg" role="status"></p>
  </form>
</div>
"""

SHIM = r"""<script>
/* パスワードで鍵を開け、暗号化されたデータ（data.enc.json）を読んで、表示専用でダッシュボードに渡す */
(function () {
  var b64 = function (s) { return Uint8Array.from(atob(s), function (c) { return c.charCodeAt(0); }); };
  var tob64 = function (buf) { var a = new Uint8Array(buf), s = ""; for (var i = 0; i < a.length; i++) s += String.fromCharCode(a[i]); return btoa(s); };
  var done, dataP = new Promise(function (r) { done = r; });
  function snap(rows) { return { docs: rows.map(function (d) { return { id: d.id, exists: true, data: function () { return d; } }; }), metadata: { fromCache: false } }; }
  function col(name) {
    var q = { o: null, dir: "asc", n: 0 };
    q.orderBy = function (f, dir) { q.o = f; q.dir = dir || "asc"; return q; };
    q.limit = function (n) { q.n = n; return q; };
    q.onSnapshot = function (next) {
      dataP.then(function (D) {
        var rows = (D[name] || []).slice();
        if (q.o) rows.sort(function (a, b) { var x = a[q.o], y = b[q.o]; var c = x < y ? -1 : x > y ? 1 : 0; return q.dir === "desc" ? -c : c; });
        if (q.n) rows = rows.slice(0, q.n);
        next(snap(rows));
      });
      return function () {};
    };
    return q;
  }
  var db = { collection: col, doc: function (path) { var p = path.split("/"); return { onSnapshot: function (next) {
    dataP.then(function (D) { var m = (D[p[0]] || {})[p[1]]; next({ exists: !!m, data: function () { return m; }, metadata: { fromCache: false } }); });
    return function () {};
  } }; } };
  window.claude = { use: function (n) { return Promise.resolve(n === "db" ? db : n === "user" ? { canEdit: function () { return Promise.resolve(false); } } : null); } };

  var K = null, encP = null;
  var keyName = function () { return "sm-key-" + K.salt.slice(0, 8); };
  var store = {
    get: function () { try { return localStorage.getItem(keyName()); } catch (e) { return null; } },
    set: function (v) { try { localStorage.setItem(keyName(), v); } catch (e) {} },
    del: function () { try { localStorage.removeItem(keyName()); } catch (e) {} }
  };
  function getJSON(u) { return fetch(u + "?t=" + Date.now(), { cache: "no-store" }).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }); }
  async function kekFrom(pw) {
    var k = await crypto.subtle.importKey("raw", new TextEncoder().encode(pw), "PBKDF2", false, ["deriveKey"]);
    return crypto.subtle.deriveKey({ name: "PBKDF2", salt: b64(K.salt), iterations: K.iter, hash: "SHA-256" }, k, { name: "AES-GCM", length: 256 }, true, ["decrypt"]);
  }
  async function unwrap(kek) {
    var pkcs8 = await crypto.subtle.decrypt({ name: "AES-GCM", iv: b64(K.iv) }, kek, b64(K.wk));
    return crypto.subtle.importKey("pkcs8", pkcs8, { name: "ECDH", namedCurve: "P-256" }, false, ["deriveBits"]);
  }
  async function openData(priv) {
    var D = await encP;
    var epk = await crypto.subtle.importKey("raw", b64(D.epk), { name: "ECDH", namedCurve: "P-256" }, false, []);
    var bits = await crypto.subtle.deriveBits({ name: "ECDH", public: epk }, priv, 256);
    var hk = await crypto.subtle.importKey("raw", bits, "HKDF", false, ["deriveKey"]);
    var aes = await crypto.subtle.deriveKey({ name: "HKDF", hash: "SHA-256", salt: new Uint8Array(32), info: new TextEncoder().encode("super-meme v1") }, hk, { name: "AES-GCM", length: 256 }, false, ["decrypt"]);
    var pt = await crypto.subtle.decrypt({ name: "AES-GCM", iv: b64(D.iv) }, aes, b64(D.ct));
    return JSON.parse(new TextDecoder().decode(pt));
  }
  function showApp(D) {
    document.getElementById("lock").hidden = true;
    document.getElementById("app").hidden = false;
    var el = document.getElementById("roNote");
    if (el && D.exportedAt) {
      var d = new Date(D.exportedAt);
      el.textContent = "表示専用のページです（データは毎日8:23と20:23に更新。最終書き出し " + (d.getMonth() + 1) + "月" + d.getDate() + "日 " + d.getHours() + ":" + String(d.getMinutes()).padStart(2, "0") + "）";
    }
    var p = document.createElement("p"); p.className = "forget";
    var a = document.createElement("a"); a.href = "#"; a.textContent = "この端末で覚えたパスワードを消す";
    a.addEventListener("click", function (ev) { ev.preventDefault(); store.del(); location.reload(); });
    p.append(a); document.getElementById("app").append(p);
    done(D);
  }
  document.addEventListener("DOMContentLoaded", async function () {
    var f = document.getElementById("lf"), msg = document.getElementById("msg"), go = document.getElementById("go");
    function say(t, err) { msg.className = err ? "err" : ""; msg.textContent = t; }
    try { K = await getJSON("keys.json"); }
    catch (e) {
      go.disabled = true;
      msg.innerHTML = 'まだパスワードが設定されていません。<br><a href="setup.html">パスワードを決める</a>';
      return;
    }
    encP = getJSON("data.enc.json");
    encP.catch(function () {});
    var saved = store.get();
    if (saved) {
      go.disabled = true; say("開いています…");
      try {
        var kek = await crypto.subtle.importKey("raw", b64(saved), "AES-GCM", false, ["decrypt"]);
        showApp(await openData(await unwrap(kek))); return;
      } catch (e) { store.del(); go.disabled = false; say(""); }
    }
    f.addEventListener("submit", async function (ev) {
      ev.preventDefault();
      go.disabled = true; say("開いています…");
      var kek, priv;
      try { kek = await kekFrom(document.getElementById("pw").value); priv = await unwrap(kek); }
      catch (e) { go.disabled = false; say("パスワードが違います。", true); return; }
      try {
        var D = await openData(priv);
        if (document.getElementById("rem").checked) store.set(tob64(await crypto.subtle.exportKey("raw", kek)));
        showApp(D);
      } catch (e) { go.disabled = false; say("データの準備中です。少し時間をおいて開き直してください。", true); }
    });
  });
})();
</script>
"""


def main():
    src = sys.argv[1]
    s = open(src, encoding="utf-8").read()
    cut = s.index("</style>") + len("</style>")
    head, body = s[:cut], s[cut:]
    head = head.replace('<meta name="claude:viewport-fit-sides" content="cover">\n', "")
    marker = '<p id="sync" class="note warn" hidden></p>'
    assert marker in body, "sync の行が見つかりません"
    body = body.replace(marker, marker + '\n  <p id="roNote" class="note" style="margin:-4px 0 0"></p>', 1)
    page = HEAD + head + "\n" + THEME + SHIM + "</head>\n<body>\n" + LOCK + '<div id="app" hidden>\n' + body.strip() + "\n</div>\n</body>\n</html>\n"
    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
        f.write(page)
    print("index.html を作りました")


if __name__ == "__main__":
    main()
