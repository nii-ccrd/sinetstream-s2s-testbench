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
