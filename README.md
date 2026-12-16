# ESE-Songs-Individual

[ESE (Every Song Ever)](https://ese.tjadataba.se/ESE/ESE) の曲を、**1曲ずつ zip にして** GitHub Releases に置くリポジトリです。
ジャンルごとにまとめて取りたい場合は [ESE-Songs](https://github.com/Lune1221/ESE-Songs) を使ってください。

## 曲を探す
**👉 https://lune1221.github.io/** の「曲ごとにダウンロード」で検索できます。

## 仕組み
- 毎日、ESE の変更をチェックし、**新曲・更新された曲だけ**を zip にして Releases に追加します。ESE から消えた曲は削除します。
- GitHub の制限(1つの Release に 1000 ファイルまで)のため、ジャンルごとに複数の Release(`songs-01-pop-1`, `songs-01-pop-2` …)に分けています。
- ファイル名は、曲名のアルファベット部分 + ID です(日本語の曲名は ID のみ)。zip の中のフォルダ名は元の曲名のままです。
- 曲の一覧は `songs.json` にあります。
- 初回は曲数が多いため、数回の実行に分かれます(自動で続きから再開します)。

## 手動で実行する
Actions タブ → **Build per-song archives** → **Run workflow**
ジャンル名を入れると、そのジャンルだけ処理します。

## 出典・注意
楽曲・譜面の出典は [ESE (TJADB)](https://ese.tjadataba.se/ESE/ESE) です。権利は各権利者に帰属します。
