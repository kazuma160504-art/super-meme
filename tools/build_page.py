"""Claude のダッシュボード（アーティファクトの HTML）から、表示専用の index.html を作る。

使い方: python3 tools/build_page.py <ダッシュボード.html> index.html
データは同じフォルダの data.json から読む（編集はできない）。
"""
import sys

SHIM = r"""<script>
/* Claude の外で開くための読み込み部分：data.json を読んで、表示専用で渡す */
(function () {
  var dataP = fetch("data.json", { cache: "no-store" }).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); });
  function snap(rows) { return { docs: rows.map(function (d) { return { id: d.id, exists: true, data: function () { return d; } }; }), metadata: { fromCache: false } }; }
  function col(name) {
    var q = { o: null, dir: "asc", n: 0 };
    q.orderBy = function (f, dir) { q.o = f; q.dir = dir || "asc"; return q; };
    q.limit = function (n) { q.n = n; return q; };
    q.onSnapshot = function (next, err) {
      dataP.then(function (D) {
        var rows = (D[name] || []).slice();
        if (q.o) rows.sort(function (a, b) { var x = a[q.o], y = b[q.o]; var c = x < y ? -1 : x > y ? 1 : 0; return q.dir === "desc" ? -c : c; });
        if (q.n) rows = rows.slice(0, q.n);
        next(snap(rows));
      }).catch(function () { if (err) err(); });
      return function () {};
    };
    return q;
  }
  var db = {
    collection: col,
    doc: function (path) {
      var p = path.split("/");
      return { onSnapshot: function (next, err) {
        dataP.then(function (D) { var m = (D[p[0]] || {})[p[1]]; next({ exists: !!m, data: function () { return m; }, metadata: { fromCache: false } }); }).catch(function () { if (err) err(); });
        return function () {};
      } };
    }
  };
  window.claude = { use: function (n) { return Promise.resolve(n === "db" ? db : n === "user" ? { canEdit: function () { return Promise.resolve(false); } } : null); } };
  dataP.then(function (D) {
    var el = document.getElementById("roNote"); if (!el || !D.exportedAt) return;
    var d = new Date(D.exportedAt);
    el.textContent = "表示専用のページです（データは毎日8:23と20:23に更新。最終書き出し " + (d.getMonth() + 1) + "月" + d.getDate() + "日 " + d.getHours() + ":" + String(d.getMinutes()).padStart(2, "0") + "）";
  }).catch(function () {});
})();
</script>
"""

HEAD = """<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex, nofollow">
<meta name="color-scheme" content="light dark">
<link rel="icon" href="data:,">
<style>[hidden] { display: none !important; }</style>
"""


def main():
    src, out = sys.argv[1], sys.argv[2]
    s = open(src, encoding="utf-8").read()
    cut = s.index("</style>") + len("</style>")
    head, body = s[:cut], s[cut:]
    head = head.replace('<meta name="claude:viewport-fit-sides" content="cover">\n', "")
    marker = '<p id="sync" class="note warn" hidden></p>'
    assert marker in body, "sync の行が見つかりません"
    body = body.replace(marker, marker + '\n  <p id="roNote" class="note" style="margin:-4px 0 0"></p>', 1)
    page = HEAD + head + "\n" + SHIM + "</head>\n<body>\n" + body.strip() + "\n</body>\n</html>\n"
    open(out, "w", encoding="utf-8").write(page)
    print("index.html を作りました")


if __name__ == "__main__":
    main()
