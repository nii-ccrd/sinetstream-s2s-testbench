# testbench S2S

Teamホームの「USBでDeviceを導入」でtrackerのPublisher Moduleを選びます。承認後にMQTT認証を確認します。共有Sessionで「GPS軌跡と3軸加速度」を開き、LiveとObservation Historyを取得します。Viewerは共用 gps-imu/v1 を参照します。

## 採用版の確認

[S4Sの公開一覧](https://s4s.tmu.ac/sports/catalog.json)と、このインスタンスの配布物にある `sport-adoptions.json` を開きます。公式S2Sの採用版は[公開されている採用一覧](https://s2s.tmu.ac/sports/catalog.json)でも確認できます。

両方で `sport` が `testbench`、`repository` が `nii-ccrd/sinetstream-s2s-testbench` の行を探し、競技版 `version`、元コミット `commit`、競技パッケージとS4S定義のSHA-256を照合します。Device側のPublisher Moduleの版は「USBでDeviceを導入」で確認します。[AtomS3RのWi-Fi WSS実機記録](https://github.com/nii-ccrd/sinetstream-s2s/issues/60#issuecomment-7508538163)
