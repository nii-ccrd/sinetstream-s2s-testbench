# testbench S2S

My Sportsの「Device」にある「USBでDeviceを導入」でtrackerのPublisher Moduleを選びます。承認後にMQTT認証を確認します。従来の観測コンソールでは、共有Sessionで「GPS軌跡と3軸加速度」を開き、LiveとObservation Historyを取得できます。このViewerは共用 `gps-imu/v1` を参照します。

## 選手・コーチ・観客のDashboard

S2Sインスタンスにログインし、所属先の `/sport/testbench/latest` をブックマークします。開催中が複数あるときはTeamとSessionを選びます。練習後は「記録を検索」から現地の日付、Area、選手で探せます。

- 選手は「自分の記録」で自分のEntityの軌跡と波形を確認します。位置のない区間は補間しません。データが表示されない場合はTeam Managerに割当と共有先の確認を依頼します。
- コーチは「担当選手の比較」で表示する選手を選び、共通の時刻に移動します。Team Managerが担当を外すと以降のデータを取得できません。
- 観客は主催者が発行した観戦リンクを開きます。公開が許された表示名、軌跡と公式映像だけを確認できます。限定リンクの転送には注意してください。

競技側の `s2s/subscribers/tracker-dashboard/v1/dashboard.json` でAudience別の部品と軸を定義します。S2S同梱のSubscriber SDKが描画と通信を担います。v1の加速度はm/s²、v2の加速度と角速度はcountのまま別々に表示します。`s4s/tracker/v1/examples`、`v2/examples` の固定入力で単位と測位有無を照合できます。

```sh
python3 tests/dashboard.py
```

## 加速度マップ

「標準Dashboard」で選手、時刻、区間を選び「加速度マップ」を開きます。選手番号は地図と一覧に共通です。タイムラインの表示範囲または区間を指定すると、その全幅に合わせます。未指定時は再生位置まで最大20秒を表示します。線を押すと共通の再生位置が移動し、「標準Dashboard」でその時刻の詳細波形を確認できます。

連続したGPS測位3点から隣り合う2区間の球面距離を求め、速度差を区間中点の時間差で割ります。色は接線方向の加速度の絶対値、一覧は符号付きの値です。GPSの誤差や短い測位間隔で値が大きくなることがあります。端末軸のIMU値の投影には取り付け姿勢の情報が必要です。6秒を超える間隔、欠番、再起動、未測位では計算を再開するまで灰色になります。

背景は [OpenStreetMap](https://www.openstreetmap.org/copyright) です。開くと表示範囲のタイル番号と接続元情報が配信元へ送られます。観戦画面には組み込みません。固定試験はリポジトリのルートで次を実行します。

```sh
python3 tests/dashboard.py
node tests/analysis.mjs
```

## 採用版の確認

[S4Sの公開一覧](https://s4s.tmu.ac/sports/catalog.json)と、このインスタンスの配布物にある `sport-adoptions.json` を開きます。公式S2Sの採用版は[公開されている採用一覧](https://s2s.tmu.ac/sports/catalog.json)でも確認できます。

両方で `sport` が `testbench`、`repository` が `nii-ccrd/sinetstream-s2s-testbench` の行を探し、競技版 `version`、元コミット `commit`、競技パッケージとS4S定義のSHA-256を照合します。Device側のPublisher Moduleの版は「USBでDeviceを導入」で確認します。[AtomS3RのWi-Fi WSS実機記録](https://github.com/nii-ccrd/sinetstream-s2s/issues/60#issuecomment-7508538163)
