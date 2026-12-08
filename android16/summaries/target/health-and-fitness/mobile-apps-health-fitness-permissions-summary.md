# Mobile apps 調査レポート：要約

## 結論

granular health permissionへ移行するmobile appはprivacy policy/rationale activity宣言が必要で、欠如すると権限が取り消される。 permission API・移行条件の変更。FGS policyのBODY_SENSORSをgranular healthへ置換し、HealthFitnessは明示要求とsplit由来・watchの条件を分離する。

- 主分類: TARGET_SDK_36_CONDITIONAL
- 信頼度: High for mobile privacy policy / rationale activity requirement and revoke path.; Medium for Wear OS Health Services / ProtoLayout details.

## 必要な対応

- `READ_HEART_RATE`、`READ_HEALTH_DATA_IN_BACKGROUND`、その他 `android.permission.health.*` を request する mobile app は、manifest に `ACTION_VIEW_PERMISSION_USAGE` + `CATEGORY_HEALTH_PERMISSIONS` 対応 activity を追加する。
- app update で privacy policy activity が消えないよう、manifest merge と enabled/exported/intent-filter を確認する。
- `BODY_SENSORS` から `READ_HEART_RATE` へ移行する際は、runtime permission request UX と Health Connect permission UI の両方をテストする。

## 対象条件

- Android16、target36以上、対象health permissionを使用するmobile app。 Sensor API契約はSDK<36 BODY_SENSORS、>=36 READ_HEART_RATE。HealthFitness rationaleはreplaceBodySensorPermissionEnabled flag有効時、mobile明示health要求に適用し、watch/split由来は例外。

Sensor API契約はSDK<36 BODY_SENSORS、>=36 READ_HEART_RATE。HealthFitness rationaleはreplaceBodySensorPermissionEnabled flag有効時、mobile明示health要求に適用し、watch/split由来は例外。

## 検証と未確認

- モバイルアプリとWear OSの評価範囲・信頼度を混同しない。Activityの宣言だけでなく有効状態・解決可否、権限移行による付与と明示要求による付与の違いには、原調査の推定を含む。
- sensorservice native enforcementの追加検証は未実施。Wear OS Health Services/ProtoLayout外部実装と端末permission grant/revokeは未実行。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/target/health-and-fitness/mobile-apps-health-fitness-permissions.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Mobile apps](https://developer.android.com/about/versions/16/behavior-changes-16#mobile)
- 主レポート: [Mobile apps 調査レポート](../../../behavior-changes/target/health-and-fitness/mobile-apps-health-fitness-permissions.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。permission API・移行条件の変更。FGS policyのBODY_SENSORSをgranular healthへ置換し、HealthFitnessは明示要求とsplit由来・watchの条件を分離する。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
