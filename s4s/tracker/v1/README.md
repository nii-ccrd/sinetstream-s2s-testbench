AtomS3Rの内蔵IMU、外付けGPSユニット、Wi-Fiを使う動作検証向けのDraftです。開発用S2Sで有効化し、Observationの受信からArea判定、保存、閲覧までを確認します。 [AtomS3Rの仕様](https://docs.m5stack.com/en/core/AtomS3R)

## 送信トピック

`s4s/v1/testbench/tracker/v1/<device-id>/<entity-id>/periodic` を使います。Device ID（`device-id`）は初回導入時のDevice UUIDで、Entity ID（`entity-id`）は `test-01` のように試験対象を見分ける名前です。

## 通常観測（`periodic`）

送信周期は約1秒を目安とします。各サンプルに測位状態と重力を含むDeviceの軸の3軸加速度を入れ、観測時刻を `bt + t` で表します。Wi-Fi復旧後の再送でも観測時刻と `meta/boot_id`、`meta/seq` を維持します。

| 項目 | 条件 |
| --- | --- |
| `gps/fix` | 必須。測位成立は `1`、未測位は `0`。 |
| `gps/lat`、`gps/lon` | 測位成立時に同じサンプルにそろえる。未測位時は省略する。WGS 84の緯度・経度を、それぞれ単位 `lat`、`lon` で送る。 |
| `imu/ax`、`imu/ay`、`imu/az` | 3軸とも必須。AtomS3R本体の座標軸を使い、単位は `m/s2` とする。 |

未測位中も、観測時刻が確定していれば、測位状態が `0` の加速度サンプルを送れます。測位あり・未測位のサンプルは、構成ページの例から取得できます。
