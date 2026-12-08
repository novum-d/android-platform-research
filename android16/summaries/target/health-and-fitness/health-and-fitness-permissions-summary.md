# 健康・フィットネス権限 調査レポート：要約

## 結論

BODY_SENSORS系を粒度の細かいhealth権限へ移行し、背景アクセスはREAD_HEALTH_DATA_IN_BACKGROUNDを使う。 permission API・移行条件の変更。FGS policyのBODY_SENSORSをgranular healthへ置換し、HealthFitnessは明示要求とsplit由来・watchの条件を分離する。

- 主分類: TARGET_SDK_36_CONDITIONAL
- 信頼度: High for platform permissions / Sensor.TYPE_HEART_RATE / FGS health / Health Connect permission mechanism.; Medium for Wear OS Health Services / ProtoLayout API details.

## 必要な対応

- manifest の `BODY_SENSORS` / `BODY_SENSORS_BACKGROUND` 利用箇所を洗い出し、`READ_HEART_RATE`、`READ_OXYGEN_SATURATION`、`READ_SKIN_TEMPERATURE`、`READ_HEALTH_DATA_IN_BACKGROUND` に置き換える。
- `Sensor.TYPE_HEART_RATE` 利用箇所は targetSdkVersion 36 で `READ_HEART_RATE` grant を前提にテストする。
- background monitoring は foreground read permission と `READ_HEALTH_DATA_IN_BACKGROUND` の両方を確認する。

## 対象条件

- Android16/target36以上、心拍等の対象データ/API/health FGS使用。 Sensor API契約はSDK<36 BODY_SENSORS、>=36 READ_HEART_RATE。HealthFitness rationaleはreplaceBodySensorPermissionEnabled flag有効時、mobile明示health要求に適用し、watch/split由来は例外。

Sensor API契約はSDK<36 BODY_SENSORS、>=36 READ_HEART_RATE。HealthFitness rationaleはreplaceBodySensorPermissionEnabled flag有効時、mobile明示health要求に適用し、watch/split由来は例外。

## 検証と未確認

- 信頼度はplatformの権限移行とWear側の評価を分けて読む。既存のBODY_SENSORSのみを持つ場合の失敗箇所や、権限UI・バックグラウンド権限の組合せによる違いには、原調査の推定と個別検証候補が含まれる。
- sensorservice native enforcementの追加検証は未実施。Wear OS Health Services/ProtoLayout外部実装と端末permission grant/revokeは未実行。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/target/health-and-fitness/health-and-fitness-permissions.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Health and fitness permissions](https://developer.android.com/about/versions/16/behavior-changes-16#health-fitness-permissions)
- 主レポート: [健康・フィットネス権限 調査レポート](../../../behavior-changes/target/health-and-fitness/health-and-fitness-permissions.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。permission API・移行条件の変更。FGS policyのBODY_SENSORSをgranular healthへ置換し、HealthFitnessは明示要求とsplit由来・watchの条件を分離する。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
