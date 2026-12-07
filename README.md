# Sportの開発

`sport.json` に競技ID・版・採用候補、`s4s/` にProfile・例、`s2s/` にPublisher・Subscriber・イベント設定を置きます。MQTT契約と操作手順をそれぞれ `docs/s4s/` と `docs/s2s/` で更新してください。

コミット後、Docker・Git・Python 3を使えるLinuxで `sh verify.sh` を実行します。PRと同じ固定版のS4S・S2S基盤を取得して、隔離Composeで受信・保存・表示を確認します。試験Releaseはsport.jsonの版に合わせた `vX.Y.Z` タグから生成します。
