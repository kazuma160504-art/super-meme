# super-meme
収益化ダッシュボード（表示専用・パスワード付き）

- 公開ページ：https://kazuma160504-art.github.io/super-meme/
- 開くにはパスワードが必要。初回は `setup.html` でパスワードを決め、出てきたコードを Claude に送ると `keys.json` が置かれる。
- データは `data.enc.json`（暗号化）。毎日 8:23 と 20:23（日本時間）に Claude 上のダッシュボードから書き出す。書き出しには公開鍵だけを使い、パスワードと秘密鍵は森さんの端末にしかない。
- `index.html` … 表示用のページ（`tools/build_page.py` で Claude 版から作る）
- `tools/export.py` … データを暗号化して書き出す（メールアドレス・電話番号は消す）
- `tools/add_key.py` … `setup.html` のコードから `keys.json` を作る
