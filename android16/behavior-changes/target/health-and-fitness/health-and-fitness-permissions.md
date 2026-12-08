<a id="health-and-fitness-permissions-調査レポート"></a>

# 健康・フィットネス権限 調査レポート

## 結論と対応

BODY_SENSORS系を粒度の細かいhealth権限へ移行し、背景アクセスはREAD_HEALTH_DATA_IN_BACKGROUNDを使う。 permission API・移行条件の変更。FGS policyのBODY_SENSORSをgranular healthへ置換し、HealthFitnessは明示要求とsplit由来・watchの条件を分離する。

- 主分類: TARGET_SDK_36_CONDITIONAL
- 信頼度: High for platform permissions / Sensor.TYPE_HEART_RATE / FGS health / Health Connect permission mechanism.; Medium for Wear OS Health Services / ProtoLayout API details.
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- manifest の `BODY_SENSORS` / `BODY_SENSORS_BACKGROUND` 利用箇所を洗い出し、`READ_HEART_RATE`、`READ_OXYGEN_SATURATION`、`READ_SKIN_TEMPERATURE`、`READ_HEALTH_DATA_IN_BACKGROUND` に置き換える。
- `Sensor.TYPE_HEART_RATE` 利用箇所は targetSdkVersion 36 で `READ_HEART_RATE` grant を前提にテストする。
- background monitoring は foreground read permission と `READ_HEALTH_DATA_IN_BACKGROUND` の両方を確認する。

### 主な未確認・制約

- 信頼度はplatformの権限移行とWear側の評価を分けて読む。既存のBODY_SENSORSのみを持つ場合の失敗箇所や、権限UI・バックグラウンド権限の組合せによる違いには、原調査の推定と個別検証候補が含まれる。
- sensorservice native enforcementの追加検証は未実施。Wear OS Health Services/ProtoLayout外部実装と端末permission grant/revokeは未実行。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Android16/target36以上、心拍等の対象データ/API/health FGS使用。 Sensor API契約はSDK<36 BODY_SENSORS、>=36 READ_HEART_RATE。HealthFitness rationaleはreplaceBodySensorPermissionEnabled flag有効時、mobile明示health要求に適用し、watch/split由来は例外。

### OS更新・targetSdkVersion・Compat条件

Sensor API契約はSDK<36 BODY_SENSORS、>=36 READ_HEART_RATE。HealthFitness rationaleはreplaceBodySensorPermissionEnabled flag有効時、mobile明示health要求に適用し、watch/split由来は例外。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- manifest の `BODY_SENSORS` / `BODY_SENSORS_BACKGROUND` 利用箇所を洗い出し、`READ_HEART_RATE`、`READ_OXYGEN_SATURATION`、`READ_SKIN_TEMPERATURE`、`READ_HEALTH_DATA_IN_BACKGROUND` に置き換える。
- `Sensor.TYPE_HEART_RATE` 利用箇所は targetSdkVersion 36 で `READ_HEART_RATE` grant を前提にテストする。
- background monitoring は foreground read permission と `READ_HEALTH_DATA_IN_BACKGROUND` の両方を確認する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-15.0.0_r36` の期待挙動: Android15 r36のSensor.TYPE_HEART_RATE説明はBODY_SENSORSを要求する。health FGSの許可集合はreplaceBodySensorPermissionEnabledフラグ有効時にgranular health権限、無効時にBODY_SENSORSを含む準備実装である。rationale activity要件もHealthFitnessに存在する。
- 比較先・旧target（35）の期待挙動: Android16 r4／targetSdkVersion 35の心拍センサーAPI契約はBODY_SENSORSを使う。health FGSのanyOf集合自体はgranular health権限等へ変わっているため、旧権限だけで必ず起動できるとはこの経路だけでは断定せず、split permission移行と実際のgrantを分けて確認する。
- 比較先・新target（36）の期待挙動: Android16 r4／targetSdkVersion 36では心拍センサーのAPI契約はREAD_HEART_RATEを要求する。health FGSはFOREGROUND_SERVICE_HEALTHに加えて適切なhealth／認識等の権限を要し、mobileの明示health要求ではrationale activityが必要。Wear OS固有APIの実動作は未確認。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- 信頼度はplatformの権限移行とWear側の評価を分けて読む。既存のBODY_SENSORSのみを持つ場合の失敗箇所や、権限UI・バックグラウンド権限の組合せによる違いには、原調査の推定と個別検証候補が含まれる。
- sensorservice native enforcementの追加検証は未実施。Wear OS Health Services/ProtoLayout外部実装と端末permission grant/revokeは未実行。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Health and fitness permissions](https://developer.android.com/about/versions/16/behavior-changes-16#health-fitness-permissions)
- 検証対象の説明: BODY_SENSORS系を粒度の細かいhealth権限へ移行し、背景アクセスはREAD_HEALTH_DATA_IN_BACKGROUNDを使う。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/frameworks/base` / `core/java/android/hardware/Sensor.java` — `TYPE_HEART_RATE =|READ_HEART_RATE|SDK < 36`。heart rateの旧/新permissionをtarget36境界で説明するAPI契約。
- `platform/frameworks/base` / `core/java/android/app/ForegroundServiceTypePolicy.java` — `getAllowedHealthPermissions|READ_HEART_RATE|READ_SKIN_TEMPERATURE|READ_OXYGEN_SATURATION`。health FGSのgranular permissions集合と別のFGS_HEALTH前提。
- `platform/frameworks/base` / `services/permission/java/com/android/server/permission/access/permission/AppIdPermissionPolicy.kt` — `targetSdkVersion >= Build.VERSION_CODES.BAKLAVA|revokeHeartRatePermissionsOnPackageUpdate|READ_HEALTH_DATA_IN_BACKGROUND`。旧sensorと新health permissionの移行・再同期経路。
- `platform/packages/modules/HealthFitness` / `service/java/com/android/server/healthconnect/permission/HealthPermissionIntentAppsTracker.java` — `ACTION_VIEW_PERMISSION_USAGE|CATEGORY_HEALTH_PERMISSIONS|supportsPermissionUsageIntent`。health permission rationale用activity宣言の検出。
- `platform/packages/modules/HealthFitness` / `service/java/com/android/server/healthconnect/permission/HealthConnectPermissionHelper.java` — `shouldEnforcePermissionUsageIntent|FEATURE_WATCH|isPackageExplicitlyRequestingHealthPermission|isRequestingSplitPermission`。watch/split permission例外。機械的に全appへprivacy activity必須としない。
- `platform/packages/modules/HealthFitness` / `service/java/com/android/server/healthconnect/permission/PermissionPackageChangesOrchestrator.java` — `revokeAllHealthPermissions|shouldEnforcePermissionUsageIntent`。app updateで対応activityが消えた場合のrevoke経路。

### 差分解釈

permission API・移行条件の変更。FGS policyのBODY_SENSORSをgranular healthへ置換し、HealthFitnessは明示要求とsplit由来・watchの条件を分離する。

比較元で確認した挙動: Android15 r36のSensor.TYPE_HEART_RATE説明はBODY_SENSORSを要求する。health FGSの許可集合はreplaceBodySensorPermissionEnabledフラグ有効時にgranular health権限、無効時にBODY_SENSORSを含む準備実装である。rationale activity要件もHealthFitnessに存在する。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「Sensor API契約はSDK<36 BODY_SENSORS、>=36 READ_HEART_RATE。HealthFitness rationaleはreplaceBodySensorPermissionEnabled flag有効時、mobile明示health要求に適用し、watch/split由来は例外。」であり、分類 `TARGET_SDK_36_CONDITIONAL` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

信頼度はplatformの権限移行とWear側の評価を分けて読む。既存のBODY_SENSORSのみを持つ場合の失敗箇所や、権限UI・バックグラウンド権限の組合せによる違いには、原調査の推定と個別検証候補が含まれる。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

BODY_SENSORS系を粒度の細かいhealth権限へ移行し、背景アクセスはREAD_HEALTH_DATA_IN_BACKGROUNDを使う。 permission API・移行条件の変更。FGS policyのBODY_SENSORSをgranular healthへ置換し、HealthFitnessは明示要求とsplit由来・watchの条件を分離する。 信頼度はHigh for platform permissions / Sensor.TYPE_HEART_RATE / FGS health / Health Connect permission mechanism.; Medium for Wear OS Health Services / ProtoLayout API details.。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 15 → Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 要約: [健康・フィットネス権限 調査レポートの要約](../../../summaries/target/health-and-fitness/health-and-fitness-permissions-summary.md)
- 詳細な再検証記録: [全件台帳](../../../analysis/REVALIDATION_2026-12-08.md)、[コマンド・出力指紋](../../../analysis/REVALIDATION_2026-12-08.json)

### AOSP証拠ワークスペース

ローカル作業ツリーを証拠には使用せず、以下の明示タグを使用した。パスが移管された場合はprojectをまたいだ比較を分けて記録する。

#### `platform/frameworks/base`

- 公式リモートURL: https://android.googlesource.com/platform/frameworks/base
- チェックアウト先: `frameworks-base`
- 比較元タグ・解決済みコミット: `android-15.0.0_r36` → `396d32905ded85c082232bc510b525c9e372e585`
- 比較先タグ・解決済みコミット: `android-16.0.0_r4` → `45034f0663f960d9ee5fb0a101a4732b71f6e2f4`
- 作業ツリーの変更リスク: 確認時clean。タグを明示し、作業ツリー差分を証拠に混ぜていない。
- 比較コマンド:

```sh
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- core/java/android/hardware/Sensor.java
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- core/java/android/app/ForegroundServiceTypePolicy.java
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- services/permission/java/com/android/server/permission/access/permission/AppIdPermissionPolicy.kt
```

#### `platform/packages/modules/HealthFitness`

- 公式リモートURL: https://android.googlesource.com/platform/packages/modules/HealthFitness
- チェックアウト先: `tmp/aosp-checkouts/HealthFitness`
- 比較元タグ・解決済みコミット: `android-15.0.0_r36` → `99359dc599434b1f00118ab1b701b12afc75cb30`
- 比較先タグ・解決済みコミット: `android-16.0.0_r4` → `894d57b85aff1a3a854f95397654a1cf0d6a9451`
- 作業ツリーの変更リスク: 確認時clean。タグを明示し、作業ツリー差分を証拠に混ぜていない。
- 比較コマンド:

```sh
git -C tmp/aosp-checkouts/HealthFitness diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- service/java/com/android/server/healthconnect/permission/HealthPermissionIntentAppsTracker.java
git -C tmp/aosp-checkouts/HealthFitness diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- service/java/com/android/server/healthconnect/permission/HealthConnectPermissionHelper.java
git -C tmp/aosp-checkouts/HealthFitness diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- service/java/com/android/server/healthconnect/permission/PermissionPackageChangesOrchestrator.java
```

## 所有者の判断

最終優先度:
- 未判断

最終 severity（Final Severity）:
- 未判断

リリース可否:
- 未判断

顧客説明の優先度:
- 未判断

所有者のメモ:
- 最終優先度、severity、release readiness、顧客 communication priority は repository owner が判断する。

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `TARGET_SDK_36_CONDITIONAL` → `TARGET_SDK_36_CONDITIONAL`。信頼度: High for platform permissions / Sensor.TYPE_HEART_RATE / FGS health / Health Connect permission mechanism.; Medium for Wear OS Health Services / ProtoLayout API details. → High for platform permissions / Sensor.TYPE_HEART_RATE / FGS health / Health Connect permission mechanism.; Medium for Wear OS Health Services / ProtoLayout API details.。
- 今回の差分解釈: permission API・移行条件の変更。FGS policyのBODY_SENSORSをgranular healthへ置換し、HealthFitnessは明示要求とsplit由来・watchの条件を分離する。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

Android 16 では、targetSdkVersion 36 以上のアプリに対して、従来 `BODY_SENSORS` / `BODY_SENSORS_BACKGROUND` が担っていた health / body sensor access が、`android.permission.health.*` の granular permission へ移行する。

AOSP evidence では、`Sensor.TYPE_HEART_RATE` の API doc が SDK < 36 では `BODY_SENSORS`、SDK >= 36 では `android.permission.health.READ_HEART_RATE` を要求すると明記している。`FOREGROUND_SERVICE_TYPE_HEALTH` も `FOREGROUND_SERVICE_HEALTH` に加え、`ACTIVITY_RECOGNITION` / `HIGH_SAMPLING_RATE_SENSORS` / `READ_HEART_RATE` / `READ_SKIN_TEMPERATURE` / `READ_OXYGEN_SATURATION` のいずれかを要求する形に変わっている。

Health Connect 側では `READ_HEART_RATE`、`READ_OXYGEN_SATURATION`、`READ_SKIN_TEMPERATURE`、`READ_HEALTH_DATA_IN_BACKGROUND` が `android.permission-group.HEALTH` の dangerous permission として定義され、mobile apps は health permission を grant されるために privacy policy / rationale activity を宣言する必要がある。未対応の場合、HealthFitness service は health permissions を revoke する経路を持つ。

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- 信頼度: High for platform permissions / Sensor.TYPE_HEART_RATE / FGS health / Health Connect permission mechanism.; Medium for Wear OS Health Services / ProtoLayout API details.

#### 最初に確認する対応候補

- manifest の `BODY_SENSORS` / `BODY_SENSORS_BACKGROUND` 利用箇所を洗い出し、`READ_HEART_RATE`、`READ_OXYGEN_SATURATION`、`READ_SKIN_TEMPERATURE`、`READ_HEALTH_DATA_IN_BACKGROUND` に置き換える。

- `Sensor.TYPE_HEART_RATE` 利用箇所は targetSdkVersion 36 で `READ_HEART_RATE` grant を前提にテストする。

- background monitoring は foreground read permission と `READ_HEALTH_DATA_IN_BACKGROUND` の両方を確認する。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- 信頼度はplatformの権限移行とWear側の評価を分けて読む。既存のBODY_SENSORSのみを持つ場合の失敗箇所や、権限UI・バックグラウンド権限の組合せによる違いには、原調査の推定と個別検証候補が含まれる。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- `TARGET_SDK_36_CONDITIONAL`

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 16 へ OS アップデートしただけで targetSdkVersion 35 以下の全アプリに適用されるか | No | 公式文書は Android 16 / API 36 以上 target が条件。AOSP は legacy app 向け同期処理を持つ |
| targetSdkVersion 36 以上が必要か | Yes | `Sensor.TYPE_HEART_RATE` doc は SDK < 36 と SDK >= 36 で必要 permission を分岐 |
| `BODY_SENSORS` は廃止されたか | No | API surface / manifest 定義は残るが、Android 16 target では該当 API が granular health permission を要求 |
| `READ_HEART_RATE` は platform sensor path に接続されるか | Yes | `Sensor.TYPE_HEART_RATE` doc、AppOps `OP_READ_HEART_RATE`、FGS health policy が参照 |
| `READ_HEALTH_DATA_IN_BACKGROUND` は background access に接続されるか | Yes | HealthFitness `HealthPermissions` / manifest と permission migration code が参照 |
| FGS health は granular permission を見るか | Yes | `ForegroundServiceTypePolicy#getAllowedHealthPermissions()` が `READ_HEART_RATE` / `READ_SKIN_TEMPERATURE` / `READ_OXYGEN_SATURATION` を許可候補に追加 |
| Compat framework Change ID | Not found | 公式 compat framework changes に health permission 専用 Change ID は見つからない。AOSP aconfig flag は存在 |
| Mobile privacy policy / rationale activity requirement | Yes | HealthFitness `HealthPermissions` と permission helper / package changes orchestrator が `ACTION_VIEW_PERMISSION_USAGE` + `CATEGORY_HEALTH_PERMISSIONS` を確認し、未対応時に revoke |
| Wear OS Health Services / ProtoLayout | 公式文書上は対象 | AOSP platform evidence ではなく Wear / Jetpack 側に属するため、report では evidence scope を分離 |

<a id="適用条件分類applicability-classification"></a>

#### 適用条件分類

適用される条件:
- [ ] OS update / all apps on Android 16 regardless of targetSdkVersion
- [ ] targetSdkVersion >= 36 on Android 16+
- [x] targetSdkVersion >= 36, with additional runtime conditions
- [ ] Mainline / Google Play system update dependent
- [ ] API addition only, not a behavior change
- [ ] Unknown / needs more evidence

必要な実行時条件:
- Androidバージョン: Android 16 以上。
- targetSdkVersion: 36 以上。
- App behavior: `BODY_SENSORS` / `BODY_SENSORS_BACKGROUND` 前提で heart rate / SpO2 / skin temperature / background health sensor access / health FGS / Health Connect read permissions を使う。
- Mobile apps: Health Connect health permission を明示 request する場合は `ACTION_VIEW_PERMISSION_USAGE` + `HealthConnectManager.CATEGORY_HEALTH_PERMISSIONS` の rationale / privacy policy activity 対応が必要。

Compat framework:
- Health permission 専用の compat framework Change ID は公式 compat framework changes では確認できなかった。
- AOSP には `replace_body_sensor_permission_enabled` aconfig flag があり、description は `BODY_SENSORS` / `BODY_SENSORS_BACKGROUND` を `READ_HEART_RATE`、`READ_SKIN_TEMPERATURE`、`READ_OXYGEN_SATURATION`、`READ_HEALTH_DATA_IN_BACKGROUND` へ置き換えると説明する。
- `replace_body_sensor_permission_enabled` は `is_fixed_read_only: true` のため、app compat framework の force-enable / force-disable 対象とは扱わない。

<a id="変更内容what-changed"></a>

#### 変更内容

- `Sensor.TYPE_HEART_RATE` は SDK < 36 では `BODY_SENSORS`、SDK >= 36 では `READ_HEART_RATE` を要求すると API doc が更新された。
- `FOREGROUND_SERVICE_TYPE_HEALTH` は health FGS の allowed permission として `READ_HEART_RATE`、`READ_SKIN_TEMPERATURE`、`READ_OXYGEN_SATURATION` を含む。
- `AppOpsManager` は `OP_READ_HEART_RATE` / `OP_READ_SKIN_TEMPERATURE` / `OP_READ_OXYGEN_SATURATION` を granular health permission に対応付ける。
- `HealthPermissions` / `HealthPermissionsManifest.xml` は `READ_HEART_RATE`、`READ_OXYGEN_SATURATION`、`READ_SKIN_TEMPERATURE`、`READ_HEALTH_DATA_IN_BACKGROUND` を dangerous health permission として定義する。
- permission service は legacy `BODY_SENSORS` と new `READ_HEART_RATE`、legacy `BODY_SENSORS_BACKGROUND` と `READ_HEALTH_DATA_IN_BACKGROUND` の grant state を同期・保守する移行処理を持つ。
- HealthFitness service は mobile apps の health permission grant に `ACTION_VIEW_PERMISSION_USAGE` + `CATEGORY_HEALTH_PERMISSIONS` 対応を要求し、対応が外れた場合は health permissions を revoke する。

<a id="適用条件applicability"></a>

#### 適用条件

<a id="os-アップデート時の挙動os-update-behavior"></a>

##### OS アップデート時の挙動

- Android 16 に OS アップデートしただけで targetSdkVersion 35 以下の全アプリに同じ強制が適用されるか: No。
- AOSP `AppIdPermissionUpgrade` は targetSdkVersion が `BAKLAVA` 未満の legacy apps について、旧 permission と新 permission の状態を同期し、既存アプリが壊れないようにする処理を持つ。
- ただし permission state が不整合な場合は conservative に revoke して再 prompt を促す可能性がある。

<a id="targetsdkversion-36-以上での挙動targetsdkversion-36-behavior"></a>

##### targetSdkVersion 36 以上での挙動

- Android 16 / targetSdkVersion 36 以上では、対象 API は granular health permission を要求する。
- `BODY_SENSORS` のみでは `Sensor.TYPE_HEART_RATE` などの Android 16 target behavior を満たさない。
- `BODY_SENSORS_BACKGROUND` のみでは background access の Android 16 target behavior を満たさない。
- background health data access には `READ_HEALTH_DATA_IN_BACKGROUND` が必要になる。
- mobile apps は Health Connect permission grant のために rationale / privacy policy activity を宣言する必要がある。

##### Android 15 / targetSdkVersion 36

- Android 15 tag では `Sensor.TYPE_HEART_RATE` doc は `BODY_SENSORS` のみを示していた。
- Android 16 tag で SDK < 36 / SDK >= 36 の permission 分岐が追加された。
- Android 15 / targetSdkVersion 36 は Android 16 の公式 Behavior Change と同一とは結論しない。検証可能な場合は Android 16 / targetSdkVersion 36 と比較する。

<a id="期待挙動マトリクスexpected-behavior-matrix"></a>

#### 期待挙動の比較

<a id="os--targetsdkversion-matrix"></a>

##### OS・targetSdkVersionによる比較

| シナリオ | 期待挙動 | 根拠 / 注意 |
| --- | --- | --- |
| Android 16 / targetSdkVersion 35 | legacy app として `BODY_SENSORS` 系との同期・互換が働く | `AppIdPermissionUpgrade` は target < BAKLAVA を対象に sync |
| Android 16 / targetSdkVersion 36 | 対象 API は granular health permission を要求 | 公式文書 / `Sensor.TYPE_HEART_RATE` doc |
| Android 15 / targetSdkVersion 36 | Android 16 と同一とは結論しない | Android 15 baseline では `TYPE_HEART_RATE` doc は `BODY_SENSORS` |

<a id="permission--api-matrix"></a>

##### 権限とAPIの条件別比較

| シナリオ | 期待挙動 / 確認点 |
| --- | --- |
| Android 16 / targetSdkVersion 36 / `BODY_SENSORS` only | `Sensor.TYPE_HEART_RATE` 等の Android 16 target requirement を満たさない |
| Android 16 / targetSdkVersion 36 / `BODY_SENSORS_BACKGROUND` only | background health access requirement を満たさない |
| Android 16 / targetSdkVersion 36 / `READ_HEART_RATE` declared | while-in-use heart rate access の候補 permission |
| Android 16 / targetSdkVersion 36 / `READ_HEALTH_DATA_IN_BACKGROUND` declared | background health data access の候補 permission |
| Android 16 / targetSdkVersion 36 / while-in-use heart rate monitoring | `READ_HEART_RATE` を request / grant する |
| Android 16 / targetSdkVersion 36 / background heart rate monitoring | `READ_HEART_RATE` + `READ_HEALTH_DATA_IN_BACKGROUND` を確認 |
| Android 16 / targetSdkVersion 36 / SpO2 monitoring | `READ_OXYGEN_SATURATION` を request / grant する |
| Android 16 / targetSdkVersion 36 / Skin Temperature monitoring | `READ_SKIN_TEMPERATURE` を request / grant する |
| Android 16 / targetSdkVersion 36 / `Sensor.TYPE_HEART_RATE` | SDK >= 36 では `READ_HEART_RATE` が必要 |
| Android 16 / targetSdkVersion 36 / `FOREGROUND_SERVICE_TYPE_HEALTH` | `FOREGROUND_SERVICE_HEALTH` + allowed health/activity/sensor permission が必要 |
| Android 16 / targetSdkVersion 36 / privacy policy activity declared | mobile health permission grant の前提を満たす |
| Android 16 / targetSdkVersion 36 / privacy policy activity missing | health permissions が grant されない / revoke され得る |
| Android 16 / targetSdkVersion 36 / Health Connect read permission flow | Health Connect permission UI / `android.permission-group.HEALTH` を使う |
| Android 16 / targetSdkVersion 36 / Wear OS Health Services flow | 公式文書上は対象。Wear / Jetpack 側実装で別途検証 |

<a id="影響対象affected-app-categories"></a>

#### 影響対象

- `BODY_SENSORS` を宣言しているアプリ: Android 16 target では `READ_HEART_RATE` などへの移行が必要。
- `BODY_SENSORS_BACKGROUND` を宣言しているアプリ: `READ_HEALTH_DATA_IN_BACKGROUND` への移行が必要。
- `Sensor.TYPE_HEART_RATE` を使うアプリ: targetSdkVersion 36 で `READ_HEART_RATE` が必要。
- foreground service type health を使うアプリ: `FOREGROUND_SERVICE_HEALTH` と granular health / activity / high sampling sensor permission を確認する。
- background health / sensor monitoring を行うアプリ: background permission と foreground permission の組み合わせを確認する。
- Heart Rate / SpO2 / Skin Temperature を while-in-use で読むアプリ: data type ごとの granular permission が必要。
- Health Connect と platform sensor permissions の両方を扱うアプリ: Health Connect UI と platform runtime permission UX を分けて設計する。
- Wear OS Health Services を使うアプリ: 公式文書上は `HEART_RATE_BPM` が対象。Wear 実機 / SDK 側で検証する。
- ProtoLayout の `heartRateAccuracy` / `heartRateBpm` を使う Wear OS アプリ: 公式文書上は対象。ProtoLayout dependency 側で検証する。
- mobile app で privacy policy activity / rationale を未実装のアプリ: health permission revoke のリスク。
- permission migration 済みアプリ: manifest、runtime request、privacy policy activity、upgrade path を確認する。

### 対応と検証

<a id="テスト観点test-considerations"></a>

#### 検証観点

必須比較:
- Android 15 端末上の targetSdkVersion 35。
- Android 16 端末上の targetSdkVersion 35。
- Android 16 端末上の targetSdkVersion 36。
- Android 15 端末上の targetSdkVersion 36 が検証可能な場合の比較。

permission / API:
- `BODY_SENSORS` only で `Sensor.TYPE_HEART_RATE` にアクセスした場合。
- `READ_HEART_RATE` で `Sensor.TYPE_HEART_RATE` にアクセスした場合。
- `BODY_SENSORS_BACKGROUND` only で background sensor access した場合。
- `READ_HEALTH_DATA_IN_BACKGROUND` で background sensor access した場合。
- `FOREGROUND_SERVICE_TYPE_HEALTH` 起動時の permission requirement。
- Heart Rate / SpO2 / Skin Temperature の while-in-use permission request。
- background access permission request。
- permission grant / denial / revoke flow。
- privacy policy activity declared / missing。
- Health Connect permission UI / platform permission UI の表示差。
- Wear OS 実機または emulator で Health Services / ProtoLayout 該当 API を使う場合の挙動。
- permission migration 後の既存ユーザー upgrade path。
- runtime permission request UX / fallback behavior。

<a id="推奨対応候補recommended-action-candidates"></a>

#### 対応候補

- manifest の `BODY_SENSORS` / `BODY_SENSORS_BACKGROUND` 利用箇所を洗い出し、`READ_HEART_RATE`、`READ_OXYGEN_SATURATION`、`READ_SKIN_TEMPERATURE`、`READ_HEALTH_DATA_IN_BACKGROUND` に置き換える。
- `Sensor.TYPE_HEART_RATE` 利用箇所は targetSdkVersion 36 で `READ_HEART_RATE` grant を前提にテストする。
- background monitoring は foreground read permission と `READ_HEALTH_DATA_IN_BACKGROUND` の両方を確認する。
- health FGS は `FOREGROUND_SERVICE_HEALTH` と allowed permission の組み合わせを確認する。
- mobile apps は `ACTION_VIEW_PERMISSION_USAGE` + `CATEGORY_HEALTH_PERMISSIONS` に対応する privacy policy / rationale activity を宣言する。
- Wear OS Health Services / ProtoLayout は Wear 実機または emulator と該当 SDK version で別途検証する。

### 調査の根拠

<a id="公式ドキュメント確認original-documentation"></a>

#### 公式ドキュメント確認

<a id="原文statement"></a>

##### 原文

検証対象 statement:

```text
For apps targeting Android 16 (API level 36) or higher, BODY_SENSORS permissions use more granular permissions under android.permissions.health, which Health Connect also uses.
```

```text
As of Android 16, any API previously requiring BODY_SENSORS or BODY_SENSORS_BACKGROUND requires the corresponding android.permissions.health permission instead.
```

```text
This affects ... HEART_RATE_BPM from Health Services on Wear OS, Sensor.TYPE_HEART_RATE from Android Sensor Manager, heartRateAccuracy and heartRateBpm from ProtoLayout on Wear OS, FOREGROUND_SERVICE_TYPE_HEALTH ...
```

```text
For while-in-use monitoring of Heart Rate, SpO2, or Skin Temperature: request the granular permission under android.permissions.health, such as READ_HEART_RATE instead of BODY_SENSORS.
```

```text
For background sensor access: request READ_HEALTH_DATA_IN_BACKGROUND instead of BODY_SENSORS_BACKGROUND.
```

```text
Mobile apps migrating to use the READ_HEART_RATE and other granular permissions must also declare an activity to display the app's privacy policy.
```

```text
Failure to provide the rationale for mobile apps will result in the permission being revoked.
```

<a id="最新本文との差分documentation-drift"></a>

##### 最新本文との差分

調査開始時に公式 URL の該当 section を再確認した。ユーザー提示の Original statements / Applicability details と、確認時点の公式本文に実質差分はなかった。

<a id="解釈interpretation"></a>

##### 解釈

この変更は「permission 名の移行」と「permission enforcement の移行」を分けて読む必要がある。`BODY_SENSORS` / `BODY_SENSORS_BACKGROUND` は Android 16 tag にも残るが、targetSdkVersion 36 以上で対象 API を使う場合は granular health permission が必要になる。

<a id="aosp-調査aosp-investigation"></a>

#### AOSP 調査

<a id="関連ファイルrelated-files"></a>

##### 関連ファイル

frameworks/base:
- `core/res/AndroidManifest.xml`
- `core/java/android/hardware/Sensor.java`
- `core/java/android/content/pm/ServiceInfo.java`
- `core/java/android/app/ForegroundServiceTypePolicy.java`
- `core/java/android/app/AppOpsManager.java`
- `core/java/android/permission/flags.aconfig`
- `services/permission/java/com/android/server/permission/access/permission/AppIdPermissionUpgrade.kt`
- `services/permission/java/com/android/server/permission/access/permission/AppIdPermissionPolicy.kt`

HealthFitness module:
- `framework/java/android/health/connect/HealthPermissions.java`
- `apk/HealthPermissionsManifest.xml`
- `service/java/com/android/server/healthconnect/permission/HealthConnectPermissionHelper.java`
- `service/java/com/android/server/healthconnect/permission/PermissionPackageChangesOrchestrator.java`
- `service/java/com/android/server/healthconnect/permission/HealthPermissionIntentAppsTracker.java`

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Android 15の基準動作 | Android 16の調査対象動作 | このコードパスを根拠にする理由 |
| --- | --- | --- | --- |
| `core/res/AndroidManifest.xml` / `BODY_SENSORS` | dangerous、background permission は `BODY_SENSORS_BACKGROUND` | 同じ定義は残る | legacy permission は削除されていない |
| `BODY_SENSORS_BACKGROUND` | dangerous + hardRestricted | 同じ | background legacy permission の属性 |
| `Sensor.TYPE_HEART_RATE` | `BODY_SENSORS` が必要 | SDK < 36 は `BODY_SENSORS`、SDK >= 36 は `READ_HEART_RATE` | targetSdkVersion 36 gate の直接 evidence |
| `ServiceInfo.FOREGROUND_SERVICE_TYPE_HEALTH` | health FGS permission に `BODY_SENSORS` 分岐あり | `READ_HEART_RATE` / `READ_SKIN_TEMPERATURE` / `READ_OXYGEN_SATURATION` を要求候補に含む | FGS health の migration evidence |
| `ForegroundServiceTypePolicy#getAllowedHealthPermissions()` | flag 分岐で `BODY_SENSORS` または granular | Android 16 r4 では granular permission を直接追加 | FGS enforcement policy |
| `AppOpsManager` | body sensors app op 中心 | `OP_READ_HEART_RATE` 等が granular permission に対応 | AppOps 接続 |
| `HealthPermissions.java` | Health Connect permission class | granular health permissions を定義 | Health Connect と platform permission の接続 |
| `HealthPermissionsManifest.xml` | module manifest | granular permission が `android.permission-group.HEALTH` / dangerous として定義 | permission group / protection level |
| `AppIdPermissionUpgrade` | legacy sync なし | target < BAKLAVA 向けに legacy / granular permission state を同期 | OS update / legacy app 互換 |
| `AppIdPermissionPolicy` | package update sync なし | legacy / granular permission mismatch を revoke して再 prompt | existing user upgrade path |
| `HealthConnectPermissionHelper` | Health permission helper | rationale intent enforcement、Wear exemption、split permission exemption、revoke logic | mobile privacy policy / rationale evidence |
| `PermissionPackageChangesOrchestrator` | package changes handling | rationale intent support removed 時に all health permissions revoke | missing privacy policy activity behavior |

必須記入項目（Required context）:
- 入口 / 呼出元: `SensorManager` API exposure -> `Sensor.TYPE_HEART_RATE` permission doc / AppOps、foreground service start -> `ForegroundServiceTypePolicy`、Health Connect grant / revoke -> HealthFitness permission helper。
- 関連クラス・サービスの責務: framework permission definitions、AppOps、FGS type enforcement、PermissionManager migration、Health Connect permission controller。
- Baseline Android behavior: Android 15 では `TYPE_HEART_RATE` は `BODY_SENSORS` を要求する説明。FGS health は `BODY_SENSORS` を含む分岐があった。
- Target Android behavior: Android 16 では targetSdkVersion 36 以上で granular health permission を要求する説明・policy に変わる。
- Diff kind: changed condition / changed default / API surface addition。`Sensor.TYPE_HEART_RATE` doc と FGS health policy が granular permission へ変化。HealthFitness module に granular health permissions が存在。
- Classification support: targetSdkVersion 36 gate が公式文書と `Sensor.TYPE_HEART_RATE` doc にあるため `TARGET_SDK_36_CONDITIONAL`。
- Unrelated or excluded paths: Wear OS Health Services / ProtoLayout は platform `frameworks-base` ではなく Wear / Jetpack 側。AOSP platform evidence としては扱わず公式 statement として分離する。

##### Permission 定義

`BODY_SENSORS`:

```text
android.permission.BODY_SENSORS
permissionGroup="android.permission-group.UNDEFINED"
backgroundPermission="android.permission.BODY_SENSORS_BACKGROUND"
protectionLevel="dangerous"
```

`BODY_SENSORS_BACKGROUND`:

```text
android.permission.BODY_SENSORS_BACKGROUND
protectionLevel="dangerous"
permissionFlags="hardRestricted"
```

HealthFitness `HealthPermissions`:

```text
READ_HEART_RATE = "android.permission.health.READ_HEART_RATE"
READ_OXYGEN_SATURATION = "android.permission.health.READ_OXYGEN_SATURATION"
READ_SKIN_TEMPERATURE = "android.permission.health.READ_SKIN_TEMPERATURE"
READ_HEALTH_DATA_IN_BACKGROUND = "android.permission.health.READ_HEALTH_DATA_IN_BACKGROUND"
```

HealthFitness `HealthPermissionsManifest.xml`:

```text
READ_HEART_RATE / READ_OXYGEN_SATURATION / READ_SKIN_TEMPERATURE:
protectionLevel="dangerous"
backgroundPermission="android.permission.health.READ_HEALTH_DATA_IN_BACKGROUND"
permissionGroup="android.permission-group.HEALTH"

READ_HEALTH_DATA_IN_BACKGROUND:
protectionLevel="dangerous"
permissionGroup="android.permission-group.HEALTH"
```

<a id="sensortype_heart_rate-enforcement-path"></a>

##### Sensor.TYPE_HEART_RATEの制約適用経路

`Sensor.TYPE_HEART_RATE` の Android 16 doc:

```text
This sensor requires permission android.permission.BODY_SENSORS for SDK < 36 and
android.permission.health.READ_HEART_RATE for SDK >= 36.
It will not be returned by SensorManager.getSensorsList nor
SensorManager.getDefaultSensor if the application doesn't have this permission.
```

解釈:
- Android 16 / targetSdkVersion 36 以上では `READ_HEART_RATE` が必要。
- `BODY_SENSORS` only のアプリは、heart rate sensor を取得できない可能性がある。
- 低レイヤーの SensorService 実装詳細までは `frameworks-base` 内で完全には追跡できなかったが、public API doc と permission / AppOps 接続は一致する。

<a id="foreground-service-type-health"></a>

##### フォアグラウンドサービスのhealthタイプ

`ServiceInfo.FOREGROUND_SERVICE_TYPE_HEALTH` は `FOREGROUND_SERVICE_HEALTH` と、以下のいずれかを要求する。

- `ACTIVITY_RECOGNITION`
- `HIGH_SAMPLING_RATE_SENSORS`
- `READ_HEART_RATE`
- `READ_SKIN_TEMPERATURE`
- `READ_OXYGEN_SATURATION`

`ForegroundServiceTypePolicy#getAllowedHealthPermissions()` も同じ granular health permissions を許可候補に追加する。

解釈:
- health FGS を使うアプリは、実際の health data access に応じた granular permission を持つ必要がある。
- Android 15 baseline との差分では、`BODY_SENSORS` 分岐が除去され、granular permissions が直接追加されている。

<a id="health-connect--privacy-policy-activity--revoke-behavior"></a>

##### Health Connect・プライバシーポリシーActivity・権限取消し時の挙動

`HealthPermissions` は health permissions grant の条件として以下を求める。

```text
Apps must support Intent.ACTION_VIEW_PERMISSION_USAGE with
HealthConnectManager.CATEGORY_HEALTH_PERMISSIONS category to be granted read/write health data permissions.
```

`HealthPermissionIntentAppsTracker` は `ACTION_VIEW_PERMISSION_USAGE` + `CATEGORY_HEALTH_PERMISSIONS` を持つ intent を作る。

`PermissionPackageChangesOrchestrator` は package が存在し、かつ health permission usage intent を support せず、enforcement 対象であれば、all health permissions を revoke する。

`HealthConnectPermissionHelper` は次を分ける。
- Wear devices では rationale intent は現在 required ではない。
- split permission migration 由来の `READ_HEART_RATE` / `READ_HEALTH_DATA_IN_BACKGROUND` だけなら Phone でも rationale intent enforcement を除外。
- health permission を明示 request する package は rationale intent enforcement 対象。

解釈:
- 公式の「mobile apps は privacy policy activity を declare」「missing なら permission revoked」は HealthFitness service evidence と整合する。
- Wear OS app は AOSP evidence 上、少なくともこの rationale intent enforcement から除外される。

<a id="permission-migration--existing-user-upgrade-path"></a>

##### 権限の移行と既存ユーザーの更新経路

`AppIdPermissionUpgrade`:

```text
Starting in BAKLAVA, the BODY_SENSORS and BODY_SENSORS_BACKGROUND permissions are being
replaced by the READ_HEART_RATE and READ_HEALTH_DATA_IN_BACKGROUND permissions respectively.
```

target < BAKLAVA の older apps では、`BODY_SENSORS` / `READ_HEART_RATE`、`BODY_SENSORS_BACKGROUND` / `READ_HEALTH_DATA_IN_BACKGROUND` の grant state を同期する。

`AppIdPermissionPolicy` は package update 時に mismatch があると両方 revoke して re-prompt を促す。

解釈:
- OS update だけで既存 targetSdkVersion 35 app を即座に target 36 挙動へ変えるのではなく、legacy compatibility と permission state synchronization がある。
- ただし migration 中に old/new permission の grant state が食い違うと revoke され得る。

<a id="facts--observations--hypotheses--conclusions"></a>

#### 事実・観察・仮説・調査上の結論

<a id="facts"></a>

##### 事実

- 公式文書は Android 16 / API 36 以上 target の app に granular health permission 移行を求めている。
- `Sensor.TYPE_HEART_RATE` doc は SDK < 36 は `BODY_SENSORS`、SDK >= 36 は `READ_HEART_RATE` と明記する。
- `BODY_SENSORS` / `BODY_SENSORS_BACKGROUND` は Android 16 tag に残る。
- `READ_HEART_RATE`、`READ_OXYGEN_SATURATION`、`READ_SKIN_TEMPERATURE`、`READ_HEALTH_DATA_IN_BACKGROUND` は HealthFitness module で dangerous health permissions として定義される。
- `FOREGROUND_SERVICE_TYPE_HEALTH` は granular health permissions を allowed permission に含める。
- mobile health permission grant には `ACTION_VIEW_PERMISSION_USAGE` + `CATEGORY_HEALTH_PERMISSIONS` support が必要。
- rationale intent support が外れると HealthFitness service は health permissions を revoke する経路を持つ。

<a id="observations"></a>

##### 観察

- Health permission 専用 compat Change ID は公式 compat framework changes では見つからなかった。
- AOSP aconfig `replace_body_sensor_permission_enabled` は fixed read-only であり、app compat toggle とは異なる。
- legacy apps の permission state を同期する migration code があり、OS update だけの影響と targetSdkVersion 36 化の影響を分ける必要がある。
- Wear devices は rationale intent enforcement から除外される実装がある。

<a id="hypotheses"></a>

##### 仮説

- targetSdkVersion 36 app が `BODY_SENSORS` only のまま heart rate sensor を読むと、sensor list / default sensor 取得または access が失敗する可能性が高い。
- `READ_HEALTH_DATA_IN_BACKGROUND` は単独では十分でなく、data type の foreground read permission と組み合わせて検証する必要がある。
- Health Connect permission UI と platform runtime permission UI はユーザー体験が異なるため、migration 後の permission request UX が変わる可能性がある。

<a id="conclusions"></a>

##### 調査上の結論

- 本項目の主分類は `TARGET_SDK_36_CONDITIONAL`。
- Android 16 / targetSdkVersion 36 以上では、`BODY_SENSORS` / `BODY_SENSORS_BACKGROUND` 前提の実装を granular `android.permission.health.*` permission へ移行する必要がある。
- `Sensor.TYPE_HEART_RATE`、FGS health、Health Connect permission flow は AOSP evidence で変更根拠を確認できる。
- Wear OS Health Services / ProtoLayout は公式文書上の対象だが、AOSP platform evidence ではなく Wear / Jetpack 側検証として分離する。
- mobile app は privacy policy / rationale activity 未実装だと health permission revoke リスクがある。

### 調査情報と参照

<a id="基本情報metadata"></a>

#### 基本情報

<a id="調査対象-android-バージョンandroid-versions"></a>

##### 調査対象 Android バージョン

比較元:
- android-15.0.0_r36

比較先:
- android-16.0.0_r4

注記:
- `frameworks-base` checkout は clean。指定 tag `android-15.0.0_r36` / `android-16.0.0_r4` はどちらも存在する。
- AOSP evidence は `frameworks-base` local checkout と、`tmp/aosp-checkouts/HealthFitness` に shallow clone した `platform/packages/modules/HealthFitness` の `android-16.0.0_r4` tag を参照した。

<a id="behavior-change-文書behavior-change-source"></a>

##### Behavior Change 文書

文書:
- https://developer.android.com/about/versions/16/behavior-changes-16#health-fitness-permissions

セクション:
- Health and fitness permissions

カテゴリ:
- Health and fitness

<a id="調査日investigation-date"></a>

##### 調査日

2026-07-03

<a id="信頼度confidence"></a>

##### 信頼度

- High for platform permissions / Sensor.TYPE_HEART_RATE / FGS health / Health Connect permission mechanism.
- Medium for Wear OS Health Services / ProtoLayout API details.

理由:
- 公式文書、AOSP permission 定義、HealthFitness module の `HealthPermissions`、Sensor API doc、FGS policy、AppOps、permission migration、rationale activity enforcement が揃っている。
- Wear OS Health Services と ProtoLayout は AOSP platform `frameworks-base` の実装ではなく Wear / Jetpack 依存側に属するため、公式文書 statement と関連 API 名の確認に留める。

### 所有者の判断

<a id="human-decision"></a>


最終優先度:
- 未判断

最終 severity（Final Severity）:
- 未判断

リリース可否:
- 未判断

顧客説明の優先度:
- 未判断

所有者のメモ:
- 最終優先度、severity、release readiness、顧客 communication priority は repository owner が判断する。

### 更新・再検証履歴

#### 再検証記録（2026-08-22）

<a id="調査日investigation-date-1"></a>

##### 調査日

- 2026-08-22

<a id="公式ドキュメント再確認original-documentation-recheck"></a>

##### 公式ドキュメント再確認

- Android 16 の all-apps / target Behavior Change ページを再取得し、このレポートが参照する公式 section の掲載と適用範囲を再確認した。
- 公式ページの最終更新表示: all-apps: 2026-08-14 UTC / target: 2026-08-17 UTC。
- Android 16 compat framework 一覧も 2026-08-22 に再取得した。
- 既存の引用は短い要約として扱い、適用条件は公式ページ種別と AOSP gate の両方で再評価した。

<a id="aosp-証拠ワークスペースaosp-evidence-workspaces"></a>

##### AOSP 証拠ワークスペース


###### `platform/frameworks/base`

- AOSPプロジェクト: `platform/frameworks/base`
- 公式リモートURL: `https://android.googlesource.com/platform/frameworks/base`
- チェックアウト先: `frameworks-base/`
- 作業ツリー: Clean
- 比較元タグ / 解決済みコミット: `android-15.0.0_r36` / `396d32905ded85c082232bc510b525c9e372e585`
- 比較先タグ / 解決済みコミット: `android-16.0.0_r4` / `45034f0663f960d9ee5fb0a101a4732b71f6e2f4`
- 比較コマンド: `git -C frameworks-base diff --no-renames --name-only android-15.0.0_r36 android-16.0.0_r4`
- 作業ツリーの変更リスク・制約: なし。明示タグ比較のため working tree の内容は根拠に含めない。


###### `platform/packages/modules/HealthFitness`

- AOSPプロジェクト: `platform/packages/modules/HealthFitness`
- 公式リモートURL: `https://android.googlesource.com/platform/packages/modules/HealthFitness`
- チェックアウト先: `tmp/aosp-checkouts/HealthFitness/`
- 作業ツリー: 展開中
- 比較元タグ / 解決済みコミット: `android-15.0.0_r36` / `99359dc599434b1f00118ab1b701b12afc75cb30`
- 比較先タグ / 解決済みコミット: `android-16.0.0_r4` / `894d57b85aff1a3a854f95397654a1cf0d6a9451`
- 比較コマンド: `git -C tmp/aosp-checkouts/HealthFitness diff --no-renames --name-only android-15.0.0_r36 android-16.0.0_r4`
- 作業ツリーの変更リスク・制約: 部分クローンの working tree 展開中。根拠は解決済みタグの object 比較だけを使用し、展開途中のファイルを含めない。


<a id="ソース文脈差分解釈の再確認source-context-reviewed--diff-interpretation"></a>

##### ソース文脈・差分解釈の再確認

- 各 official remote で Android 15 / 16 の最新通常リリースタグが `android-15.0.0_r36` / `android-16.0.0_r4` のままであることを確認した。
- 上表の project-level `--name-only` 比較を再実行し、既存本文の path / symbol 別 source context、gate、追加・削除・条件変更・既定値変更・差分なしの解釈を再確認した。
- タグと解決済み commit が既存調査の比較対象から変わっていないため、本文の evidence record を別タグへ機械的に置換していない。
- 実機 Observed は新規実施していない。既存の「未実施」「未確認」および不足根拠はそのまま維持した。

<a id="事実facts"></a>

##### 事実

- `android-15.0.0_r36` と `android-16.0.0_r4` は 2026-08-22 時点の最新通常リリースタグである。
- 上表に再検証時の working tree 状態を記録し、official remote、両タグ、解決済み commit を確認した。展開中または dirty の working tree は根拠に使用していない。
- 公式 section と AOSP evidence の比較 pair は一致している。

<a id="観察observations"></a>

##### 観察

- 最新タグが変わっていないため、今回の再検証で既存の source diff 解釈を変更する新しい AOSP tag evidence は生じなかった。
- report 内に残る Medium / Low confidence、OEM / Mainline / QPR 条件、未確認の module enforcement は解消したものとして扱わない。

<a id="仮説hypotheses"></a>

##### 仮説

- 新しい仮説は追加しない。既存本文で仮説または可能性として記載した事項は、実機・製品 build・未確認 module の evidence が得られるまで事実へ昇格しない。

<a id="結論conclusions"></a>

##### 調査上の結論

- 既存本文の主分類、confidence、対応候補を維持する。既存の不足根拠がある場合はその制約も維持する。
- 全件再検証の横断記録は [`android16/analysis/REVALIDATION_2026-08-22.md`](../../../analysis/REVALIDATION_2026-08-22.md) を参照する。

<a id="human-decision-1"></a>

##### 所有者の判断

- この再検証では最終 priority、severity、release readiness、顧客説明優先度を変更していない。
- 人間の判断は [Android 16 Decision Log](../../../decisions/DECISION_LOG.md) を正とする。

### 要約の補足記録

[関連要約](../../../summaries/target/health-and-fitness/health-and-fitness-permissions-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

<a id="対象target"></a>

#### 対象

Android 16 Behavior Change

比較元:
- android-15.0.0_r36

比較先:
- android-16.0.0_r4

注記:

<a id="早見マトリクスat-a-glance-matrix"></a>

#### 早見表

| シナリオ | 期待挙動 |
| --- | --- |
| Android 16 / targetSdkVersion 35 | legacy app として BODY_SENSORS 系との同期・互換が働く |
| Android 16 / targetSdkVersion 36 / `BODY_SENSORS` only | Android 16 target の heart rate requirement を満たさない |
| Android 16 / targetSdkVersion 36 / `BODY_SENSORS_BACKGROUND` only | background health access requirement を満たさない |
| Android 16 / targetSdkVersion 36 / `READ_HEART_RATE` declared | while-in-use heart rate access の候補 permission |
| Android 16 / targetSdkVersion 36 / `READ_HEALTH_DATA_IN_BACKGROUND` declared | background health data access の候補 permission |
| Android 16 / targetSdkVersion 36 / `Sensor.TYPE_HEART_RATE` | SDK >= 36 では `READ_HEART_RATE` が必要 |
| Android 16 / targetSdkVersion 36 / `FOREGROUND_SERVICE_TYPE_HEALTH` | `FOREGROUND_SERVICE_HEALTH` + allowed health/activity/sensor permission が必要 |
| Android 16 / targetSdkVersion 36 / privacy policy activity missing | health permissions が revoke され得る |
| Android 15 / targetSdkVersion 36 | Android 16 と同一とは結論しない |

<a id="テストマトリクスtest-matrix"></a>

#### 検証の比較表

| 端末 OS | targetSdkVersion | 条件 | 期待挙動 / 確認点 |
| --- | --- | --- | --- |
| Android 15 | 35 | baseline | 従来挙動 |
| Android 16 | 35 | OS update only | legacy sync / compatibility を確認 |
| Android 16 | 36 | `BODY_SENSORS` only | heart rate access が失敗しないか確認 |
| Android 16 | 36 | `READ_HEART_RATE` | `Sensor.TYPE_HEART_RATE` access を確認 |
| Android 16 | 36 | `BODY_SENSORS_BACKGROUND` only | background access が失敗しないか確認 |
| Android 16 | 36 | `READ_HEALTH_DATA_IN_BACKGROUND` | background access を確認 |
| Android 16 | 36 | health FGS | `FOREGROUND_SERVICE_HEALTH` + allowed permission を確認 |
| Android 16 | 36 | privacy policy activity missing | permission revoke を確認 |

追加テスト:
- Android 15 / targetSdkVersion 36 が検証可能な場合の比較。
- Heart Rate / SpO2 / Skin Temperature の while-in-use permission request。
- permission grant / denial / revoke flow。
- Health Connect permission UI / platform permission UI の表示差。
- Wear OS Health Services / ProtoLayout 該当 API。
- permission migration 後の既存ユーザー upgrade path。

<a id="顧客向け説明explanation-for-customers"></a>

#### 顧客向け説明

Android 16 へ OS アップデートしただけの targetSdkVersion 35 アプリと、targetSdkVersion 36 化したアプリを混ぜて説明しません。
targetSdkVersion 36 以上では、`BODY_SENSORS` / `BODY_SENSORS_BACKGROUND` ではなく、`READ_HEART_RATE`、`READ_OXYGEN_SATURATION`、`READ_SKIN_TEMPERATURE`、`READ_HEALTH_DATA_IN_BACKGROUND` などの granular health permission に移行してください。
mobile app は privacy policy / rationale activity 未実装だと health permissions が revoke されるリスクがあります。

<a id="根拠evidence"></a>

#### 根拠

- 公式文書: https://developer.android.com/about/versions/16/behavior-changes-16#health-fitness-permissions
- AOSP files: `Sensor.java`、`ServiceInfo.java`、`ForegroundServiceTypePolicy.java`、`AppOpsManager.java`、`AppIdPermissionUpgrade.kt`、`AppIdPermissionPolicy.kt`。
- HealthFitness files: `HealthPermissions.java`、`HealthPermissionsManifest.xml`、`HealthConnectPermissionHelper.java`、`PermissionPackageChangesOrchestrator.java`。
- 差分解釈: Android 16 tag で `Sensor.TYPE_HEART_RATE` doc と FGS health policy が granular permission へ変化。legacy app 向け permission state sync が追加。
- Gate conclusion: Android 16 以上 + targetSdkVersion 36 以上 + 対象 health / sensor API 利用。

#### 再検証記録（2026-08-22）

- Android 16 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](health-and-fitness-permissions.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
