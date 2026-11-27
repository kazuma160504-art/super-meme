# super-meme
収益化ダッシュボード（表示専用）

- 公開ページ：https://kazuma160504-art.github.io/super-meme/
- 編集は Claude 上のダッシュボードで行う。このページは毎日 8:23 と 20:23（日本時間）に `data.json` が書き出されて更新される。
- `index.html` … 表示用のページ（`tools/build_page.py` で Claude 版から作る）
- `data.json` … ダッシュボードのデータ（`tools/export.py` で作る。メールアドレス・電話番号は消して書き出す）
