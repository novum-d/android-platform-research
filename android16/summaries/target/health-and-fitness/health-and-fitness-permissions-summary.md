<a id="health-and-fitness-permissions---1ページ要約one-page-summary"></a>

# 健康・フィットネス権限 - 1ページ要約

## 結論

Android 16 / targetSdkVersion 36 以上では、`BODY_SENSORS` / `BODY_SENSORS_BACKGROUND` 前提の health / body sensor access が、granular `android.permission.health.*` permission へ移行する。
`Sensor.TYPE_HEART_RATE` は SDK >= 36 で `READ_HEART_RATE` を要求する。
background access には `READ_HEALTH_DATA_IN_BACKGROUND`、SpO2 には `READ_OXYGEN_SATURATION`、skin temperature には `READ_SKIN_TEMPERATURE` を確認する。

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- 信頼度: High for platform permissions / Sensor.TYPE_HEART_RATE / FGS health / Health Connect permission mechanism.; Medium for Wear OS Health Services / ProtoLayout API details.

## 必要な対応

- 必須対応: targetSdkVersion 36 化する app で `BODY_SENSORS` / `BODY_SENSORS_BACKGROUND` 前提の API を使う場合。
- 対応候補: data type ごとの granular permission に manifest / runtime request を移行する。
- mobile app: `ACTION_VIEW_PERMISSION_USAGE` + `CATEGORY_HEALTH_PERMISSIONS` に対応する privacy policy / rationale activity を宣言する。
- Wear OS: Health Services / ProtoLayout は Wear 実機または emulator と該当 SDK version で検証する。

## 対象条件

<a id="適用条件applicability"></a>

### 適用条件

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- OS アップデート / 全アプリ（OS update / all apps）: No。Android 16 へ OS アップデートしただけで targetSdkVersion 35 以下の全アプリに同じ強制が既定適用されるとは判断しない。
- targetSdkVersion 36 以上: Yes。`Sensor.TYPE_HEART_RATE` doc は SDK < 36 と SDK >= 36 で必要 permission を分ける。
- 影響条件: `BODY_SENSORS` / `BODY_SENSORS_BACKGROUND` 前提で heart rate / SpO2 / skin temperature / background health data / health FGS / Health Connect read permission を扱う。
- Compat Change ID: health permission 専用の compat framework Change ID は見つからない。
- AOSP flag: `replace_body_sensor_permission_enabled` は fixed read-only aconfig flag。

<a id="顧客影響customer-impact"></a>

### 顧客影響

- 要確認

理由:
- `BODY_SENSORS` を宣言しているだけでは Android 16 target の対象 API requirement を満たさない。
- mobile app は Health Connect health permission grant のため privacy policy / rationale activity が必要。
- Wear OS Health Services / ProtoLayout は公式文書上対象だが、Wear / Jetpack 側で追加検証が必要。

<a id="影響対象who-is-affected"></a>

### 影響対象

- `BODY_SENSORS` を宣言しているアプリ。
- `BODY_SENSORS_BACKGROUND` を宣言しているアプリ。
- `Sensor.TYPE_HEART_RATE` を使うアプリ。
- foreground service type health を使うアプリ。
- background health / sensor monitoring を行うアプリ。
- Heart Rate / SpO2 / Skin Temperature を while-in-use で読むアプリ。
- Health Connect と platform sensor permissions の両方を扱うアプリ。
- Wear OS Health Services を使うアプリ。
- ProtoLayout の `heartRateAccuracy` / `heartRateBpm` を使う Wear OS アプリ。
- mobile app で privacy policy activity / rationale を未実装のアプリ。
- permission migration 済みアプリ。

## 検証と未確認

- 信頼度はplatformの権限移行とWear側の評価を分けて読む。既存のBODY_SENSORSのみを持つ場合の失敗箇所や、権限UI・バックグラウンド権限の組合せによる違いには、原調査の推定と個別検証候補が含まれる。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/health-and-fitness/health-and-fitness-permissions.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/health-and-fitness/health-and-fitness-permissions.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/health-and-fitness/health-and-fitness-permissions.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- 未判断

判断（Decision）:
- 未判断

所有者のメモ:
- 最終優先度、severity、release readiness、顧客 communication priority は repository owner が判断する。
