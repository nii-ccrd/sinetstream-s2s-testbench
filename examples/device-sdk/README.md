# 100 Hzで取り続け、復帰直前の30秒を先に見る

滑走中はWi-Fiの圏外で、リフト乗り場のAPに着くと通信できる状況を想定します。いつジャンプするかは分かりません。選手はボタンを押さず、途中でAPが見えても記録を続けます。

[端末側の設定](newest.py)で、SDに全件記録し、送信を許可する条件と再送順を決めます。記録、再送、保存確認、SDキャッシュはS2SのDevice SDKを使います。対象は [testbench/tracker/v2](../../s4s/tracker/v2/README.md) です。[配布設定](../../s2s/publishers/tracker/v2/module.json)は引き続き共用の `atoms3r-motion/v1` を参照します。この例を実行しても配布版は変わりません。

## PCで再現する

Linux、Python 3.10以降、Git、tarを使います。以下はリポジトリのルートで実行します。

```sh
sh examples/device-sdk/run.sh /path/to/sinetstream-s2s
```

[固定情報](sdk.lock.json)にある開発用コミットを含むS2Sのローカルリポジトリが必要です。現時点ではS2S本体は非公開で、このSDKは開発ブランチのものです。スクリプトは指定コミットだけを一時領域に展開し、チェックアウト中のブランチや既存のファイルを変更しません。競技パッケージ検証用の `TOOLKIT_COMMIT` とは独立しています。

信頼できる配布元からキットを受け取った場合は、`s2s_device.py`、`motion_batch.py`、`motion_queue.py` のあるディレクトリを直接指定できます。どちらの方法でも実行前に3ファイルのSHA-256を照合します。

```sh
python3 -I examples/device-sdk/demo.py /path/to/kit
```

[demo.py](demo.py) はこのSportの [IMU](../../s4s/tracker/v2/examples/imu.json)・[測位あり](../../s4s/tracker/v2/examples/fix.json)・[未測位](../../s4s/tracker/v2/examples/no-fix.json) を入力に使います。SDの代わりに一時ディレクトリを使い、MQTTの相手を模擬します。実時間の待機や通信速度の測定は行いません。

1. 10分間に相当するIMU 60,000件とGPS 600件を記録します。通信断中の送信は0件です。
2. 接続を復帰させ、さらに120秒分を記録します。復帰直前のIMU 3,000件とGPS 30件が最初の4,000件以内にそろうことを確認します。
3. 最初の保存確認だけを失わせ、同じトピック、boot ID、連番、取得時刻、値で再送させます。
4. 計測終了後に残りを送り切ります。最初の60,600件がすべて復帰前に取得した観測で、後から記録した12,120件がその後に続くことも照合します。両方式で次のように表示されれば、全72,720件の照合に成功です。先頭連番はファイルの境界に依存します。

```text
SenML first seq 60480 recent 3030 OK, PUBACK retry OK, confirmed 72720 pending 0
T2 first seq 60480 recent 3030 OK, PUBACK retry OK, confirmed 72720 pending 0
```

## Publisher Moduleから呼ぶ

通常の送信形式は1パック最大20観測のSenML JSONです。T2は隔離試験専用で、対応する受信側を有効にしたときだけ `experimental_t2=True` を指定します。実機計測では最大4バッチ、計80件をまとめて送信しました。

```python
import _thread
from newest import mount_sd, open_tracker

# 初期化済みのSD、登録時のトピック、起動ごとに新しいboot_idを渡す。
cache = mount_sd(card)
rec, worker = open_tracker(root, topic, boot_id, wlan.isconnected, connect)
_thread.start_new_thread(worker.run, ())

# 以下は計測スレッドで繰り返す。FIFOを先に回収する。
for seq, utc_ms, axes in imu_rows:
    rec.record(utc_ms, axes, seq)
if new_gps:
    rec.record(gps_utc_ms, (lat_e7, lon_e7) if fixed else (), gps_seq)
rec.poll()
```

- この抜粋の入力は端末側で用意します。`card` は初期化済みの512バイトセクターのブロックデバイスです。単独で使い、SD上にS2S・Device・Profile専用の既存ディレクトリ `root` を用意します。再起動後も同じ場所を開きます。
- `topic` は `s4s/v1/testbench/tracker/v2/<device-id>/<entity-id>/periodic`。IMUは本体XYZ順の加速度と角速度の16ビット生値です。GPSは新しい観測だけを固有のUTCで渡します。入力の時刻はUnixミリ秒、座標は度の10⁷倍の整数です。連番は両センサーで共有し、FIFO欠測は連番と別のカウンターに残します。
- Wi-Fiの再接続は端末側で進めます。`connect` は登録済みの接続先・資格情報を使い、CAとホスト名を検証し、接続済みのMQTTクライアントを返します。QoS 1の対応するPUBACKを確認してから戻り、失敗時は例外を送出するクライアントを使います。資格情報はリポジトリに置きません。
- 復帰時に未送信だったファイルを新しい順で処理します。ファイル内は取得順です。復帰後の新着は次のまとまりに回します。古いファイルも送信対象で、保存確認までSDに残ります。ジャンプの自動検出や区間外の削除はしません。
- APの検出時も、観測がない間も `rec.poll()` を繰り返します。終了時だけ `rec.stop()` で端数を確定し、送信中も `poll()` を続けます。電源を切る前に `rec.store.status()` の `unsaved` と `pending_files` を区別し、Workerは `worker.stop()` 後に終了を確認します。RAMにしかない観測は電源断で失われます。

## 実機の参考値

2026年12月14日、AtomS3R・UiFlow2 V2.5.5・BMI270 Max FIFO・A135・microSD・GPS Unit v1.1で、同じSDKを使ったS2S側の試験プログラムを実行しました。端末だけをWi-Fiから切断し、復帰時はMQTT over WSSと実験用T2を使用しました。上のPC試験とは別の結果です。

| 確認項目 | 実測 |
|---|---:|
| 通信断 | 601.682秒 |
| 721.729秒のIMU取得 | 72,706件（100.74 Hz） |
| FIFO欠測・キュー破棄 | ともに0件 |
| Wi-Fi復帰から直前3,000件の保存確認まで | 38.545秒以内 |
| 復帰後120秒以内の保存確認 | 11,274件 |
| 試験終了時の未確認分 | 62,074件、SDに130ファイル |

38.545秒は端末で保存確認を観測した上限です。実画面への表示時間は含みません。GPSは全件未測位で、IMUと隣接するGPSの時刻差も観測しました。実際の滑走や映像との同期、全ファイルの転送はこの試験では未確認です。S2Sの対応版では共有Sessionの「Observation」から「Live」または「Observation History」の「加速度の30秒表示」で確認します。既存の [tracker-dashboard/v1](../../s2s/subscribers/tracker-dashboard/v1/subscriber.json) は3軸のtracker/v1用です。
