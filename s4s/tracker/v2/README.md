# 100 Hz IMU・GPSトラッカー

`periodic` はSenML JSON。1パックに1〜20観測を収め、各観測は固有の `bt+t` と `meta/seq` を持つ。`meta/config_id` は `bmi270-native-16g-2000dps-100hz`。IMU観測にはBMI270のネイティブXYZ順の加速度・角速度の全6軸を含む。加速度は ±16 g（1 count = 9.80665/2048 m/s²）、角速度は ±2000 °/s（1 count = 2000/32768 °/s）。液晶回転で軸は変わらない。別のGPS観測には `gps/fix` を含め、測位時だけWGS84緯度・経度を対で付ける。受信機が示すUTCを使用する。端末内の差分圧縮は配信形式に影響しない。
