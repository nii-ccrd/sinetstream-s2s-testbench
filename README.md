# SINETStream S2S · testbench

testbenchは、センサーから得た観測をS2Sに送り、共有Sessionで確認するための試験用Sportです。

| 試したいこと | 入口 |
|---|---|
| USBで既存のトラッカーを導入する | [S2Sの操作](docs/s2s/index.md)・[testbench手順](https://s2s.tmu.ac/testbench.html) |
| **100 Hzで記録を続け、通信復帰後に直前30秒分を先に送る** | [Device SDKの実行例・実測結果](examples/device-sdk/README.md) |
| 観測の形式を調べる | [3軸・GPS](s4s/tracker/v1/README.md)・[6軸100 Hz・GPS](s4s/tracker/v2/README.md)・[映像](s4s/camera-segment/v1/README.md) |

## まず試す

Device SDKの指定コミットがあるS2Sの作業ツリーを用意し、このリポジトリのルートで実行します。PC上で動作し、実機、ネットワーク、認証情報は使いません。

```sh
sh examples/device-sdk/run.sh /path/to/sinetstream-s2s
```

[S2S本体](https://github.com/nii-ccrd/sinetstream-s2s)はアクセス権が必要です。SDKの3ファイルが手元にある場合は[キットからの実行方法](examples/device-sdk/README.md)も使えます。開発例は競技Releaseの配布物から独立しています。

## Sportの開発

`sport.json` に競技ID・版・採用候補、`s4s/` にProfile・例、`s2s/` にPublisher・Subscriber・イベント設定を置きます。MQTT契約と操作手順をそれぞれ `docs/s4s/` と `docs/s2s/` で更新してください。

コミット後、Docker・Git・Python 3を使えるLinuxで `sh verify.sh` を実行します。固定版のS4S・S2S基盤を取得して、隔離Composeで受信・保存・表示を確認します。試験Releaseはsport.jsonの版に合わせた `vX.Y.Z` タグから生成します。
