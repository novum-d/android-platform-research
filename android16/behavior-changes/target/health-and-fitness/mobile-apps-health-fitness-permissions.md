

# Mobile apps 調査レポート

## 結論と対応

granular health permissionへ移行するmobile appはprivacy policy/rationale activity宣言が必要で、欠如すると権限が取り消される。 permission API・移行条件の変更。FGS policyのBODY_SENSORSをgranular healthへ置換し、HealthFitnessは明示要求とsplit由来・watchの条件を分離する。

- 主分類: TARGET_SDK_36_CONDITIONAL
- 信頼度: High for mobile privacy policy / rationale activity requirement and revoke path.; Medium for Wear OS Health Services / ProtoLayout details.
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- `READ_HEART_RATE`、`READ_HEALTH_DATA_IN_BACKGROUND`、その他 `android.permission.health.*` を request する mobile app は、manifest に `ACTION_VIEW_PERMISSION_USAGE` + `CATEGORY_HEALTH_PERMISSIONS` 対応 activity を追加する。
- app update で privacy policy activity が消えないよう、manifest merge と enabled/exported/intent-filter を確認する。
- `BODY_SENSORS` から `READ_HEART_RATE` へ移行する際は、runtime permission request UX と Health Connect permission UI の両方をテストする。

### 主な未確認・制約

- モバイルアプリとWear OSの評価範囲・信頼度を混同しない。Activityの宣言だけでなく有効状態・解決可否、権限移行による付与と明示要求による付与の違いには、原調査の推定を含む。
- sensorservice native enforcementの追加検証は未実施。Wear OS Health Services/ProtoLayout外部実装と端末permission grant/revokeは未実行。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Android16、target36以上、対象health permissionを使用するmobile app。 Sensor API契約はSDK<36 BODY_SENSORS、>=36 READ_HEART_RATE。HealthFitness rationaleはreplaceBodySensorPermissionEnabled flag有効時、mobile明示health要求に適用し、watch/split由来は例外。

### OS更新・targetSdkVersion・Compat条件

Sensor API契約はSDK<36 BODY_SENSORS、>=36 READ_HEART_RATE。HealthFitness rationaleはreplaceBodySensorPermissionEnabled flag有効時、mobile明示health要求に適用し、watch/split由来は例外。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- `READ_HEART_RATE`、`READ_HEALTH_DATA_IN_BACKGROUND`、その他 `android.permission.health.*` を request する mobile app は、manifest に `ACTION_VIEW_PERMISSION_USAGE` + `CATEGORY_HEALTH_PERMISSIONS` 対応 activity を追加する。
- app update で privacy policy activity が消えないよう、manifest merge と enabled/exported/intent-filter を確認する。
- `BODY_SENSORS` から `READ_HEART_RATE` へ移行する際は、runtime permission request UX と Health Connect permission UI の両方をテストする。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-15.0.0_r36` の期待挙動: Android15 r36のHealthFitnessにもACTION_VIEW_PERMISSION_USAGE＋CATEGORY_HEALTH_PERMISSIONSを処理するactivityの検出と、非対応時の権限付与拒否がある。replaceBodySensorPermissionEnabled有効時のwatch除外もあるため、mobile rationale要件をr4だけの完全な新規処理とはしない。
- 比較先・旧target（35）の期待挙動: Android16／targetSdkVersion 35でも明示的にhealth権限を要求するmobile appにはrationale要件が関係し得る。置換フラグ有効時、旧権限からのsplit由来の暗黙要求は除外されるため、全target35 appへ新しいactivity宣言を必須とはしない。
- 比較先・新target（36）の期待挙動: Android16／targetSdkVersion 36でgranular health権限を明示要求するmobile appはrationale activityに対応する。app更新で対応が失われれば条件に応じてhealth権限が取り消される。watchやsplit由来の暗黙要求の例外は別に適用する。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- モバイルアプリとWear OSの評価範囲・信頼度を混同しない。Activityの宣言だけでなく有効状態・解決可否、権限移行による付与と明示要求による付与の違いには、原調査の推定を含む。
- sensorservice native enforcementの追加検証は未実施。Wear OS Health Services/ProtoLayout外部実装と端末permission grant/revokeは未実行。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Mobile apps](https://developer.android.com/about/versions/16/behavior-changes-16#mobile)
- 検証対象の説明: granular health permissionへ移行するmobile appはprivacy policy/rationale activity宣言が必要で、欠如すると権限が取り消される。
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

比較元で確認した挙動: Android15 r36のHealthFitnessにもACTION_VIEW_PERMISSION_USAGE＋CATEGORY_HEALTH_PERMISSIONSを処理するactivityの検出と、非対応時の権限付与拒否がある。replaceBodySensorPermissionEnabled有効時のwatch除外もあるため、mobile rationale要件をr4だけの完全な新規処理とはしない。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「Sensor API契約はSDK<36 BODY_SENSORS、>=36 READ_HEART_RATE。HealthFitness rationaleはreplaceBodySensorPermissionEnabled flag有効時、mobile明示health要求に適用し、watch/split由来は例外。」であり、分類 `TARGET_SDK_36_CONDITIONAL` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

モバイルアプリとWear OSの評価範囲・信頼度を混同しない。Activityの宣言だけでなく有効状態・解決可否、権限移行による付与と明示要求による付与の違いには、原調査の推定を含む。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

granular health permissionへ移行するmobile appはprivacy policy/rationale activity宣言が必要で、欠如すると権限が取り消される。 permission API・移行条件の変更。FGS policyのBODY_SENSORSをgranular healthへ置換し、HealthFitnessは明示要求とsplit由来・watchの条件を分離する。 信頼度はHigh for mobile privacy policy / rationale activity requirement and revoke path.; Medium for Wear OS Health Services / ProtoLayout details.。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 15 → Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 要約: [Mobile apps 調査レポートの要約](../../../summaries/target/health-and-fitness/mobile-apps-health-fitness-permissions-summary.md)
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
- 分類: `TARGET_SDK_36_CONDITIONAL` → `TARGET_SDK_36_CONDITIONAL`。信頼度: High for mobile privacy policy / rationale activity requirement and revoke path.; Medium for Wear OS Health Services / ProtoLayout details. → High for mobile privacy policy / rationale activity requirement and revoke path.; Medium for Wear OS Health Services / ProtoLayout details.。
- 今回の差分解釈: permission API・移行条件の変更。FGS policyのBODY_SENSORSをgranular healthへ置換し、HealthFitnessは明示要求とsplit由来・watchの条件を分離する。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

Android 16 / targetSdkVersion 36 以上で mobile app が `READ_HEART_RATE` などの granular `android.permission.health.*` permission へ移行する場合、permission 名を置き換えるだけでは不十分である。Health Connect と同じく、アプリの privacy policy / rationale を表示する activity を宣言する必要がある。

AOSP HealthFitness module では、`HealthPermissions` の class comment が health data permissions を grant される前提として `Intent.ACTION_VIEW_PERMISSION_USAGE` + `HealthConnectManager.CATEGORY_HEALTH_PERMISSIONS` の対応を要求している。`HealthPermissionIntentAppsTracker` はこの intent を作成して support を追跡し、`PermissionPackageChangesOrchestrator` は app update などで support がなくなった場合に `revokeAllHealthPermissions()` を呼ぶ。

この項目は「granular health permission への移行」と「mobile app の additional manifest / intent requirement」を分けて説明する必要がある。Wear OS app については HealthFitness service が `FEATURE_WATCH` で rationale intent requirement を不要とする分岐を持つため、mobile app と Wear OS app を混ぜない。

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- 信頼度: High for mobile privacy policy / rationale activity requirement and revoke path.; Medium for Wear OS Health Services / ProtoLayout details.

#### 最初に確認する対応候補

- `READ_HEART_RATE`、`READ_HEALTH_DATA_IN_BACKGROUND`、その他 `android.permission.health.*` を request する mobile app は、manifest に `ACTION_VIEW_PERMISSION_USAGE` + `CATEGORY_HEALTH_PERMISSIONS` 対応 activity を追加する。

- app update で privacy policy activity が消えないよう、manifest merge と enabled/exported/intent-filter を確認する。

- `BODY_SENSORS` から `READ_HEART_RATE` へ移行する際は、runtime permission request UX と Health Connect permission UI の両方をテストする。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- モバイルアプリとWear OSの評価範囲・信頼度を混同しない。Activityの宣言だけでなく有効状態・解決可否、権限移行による付与と明示要求による付与の違いには、原調査の推定を含む。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- `TARGET_SDK_36_CONDITIONAL`

補足:
- この項目は `BODY_SENSORS` から granular health permission へ移行する base behavior そのものではなく、mobile apps が granular health permission を使う場合の privacy policy / rationale activity requirement を扱う。
- 依頼時の初期仮説は `TARGET_SDK_36_CONDITIONAL_WITH_ADDITIONAL_MANIFEST_REQUIREMENT` だが、`android16/behavior-changes/APPLICABILITY_CLASSIFICATION.md` の既定 label としては `TARGET_SDK_36_CONDITIONAL` を使い、additional manifest / intent requirement を本文で明示する。

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 16 へ OS アップデートしただけで targetSdkVersion 35 以下の全アプリに適用されるか | No | 親項目は Android 16 / API 36 以上 target が前提。legacy app 向け permission sync がある |
| targetSdkVersion 36 以上が必要か | Yes | 親項目の granular permission migration と同じ gate |
| mobile app の追加要件か | Yes | HealthFitness は phone では rationale intent enforcement を行い、Wear では不要と分岐 |
| privacy policy / rationale activity の検出方法 | `ACTION_VIEW_PERMISSION_USAGE` + `HealthConnectManager.CATEGORY_HEALTH_PERMISSIONS` | `HealthPermissionIntentAppsTracker` が該当 intent を作成して PackageManager で確認 |
| missing 時の挙動 | health permissions revoke | `PermissionPackageChangesOrchestrator` が intent support removed / missing 時に `revokeAllHealthPermissions()` を呼ぶ |
| Health Connect と同じ要件か | Yes | `HealthPermissions` class comment が read/write health data permission grant の前提として同じ intent support を要求 |
| Wear OS app と分離できるか | Partially yes | `HealthConnectPermissionHelper` は `FEATURE_WATCH` なら rationale intent は required ではないと返す |
| Compat framework Change ID | Not found | 公式 compat framework changes に health permission / mobile rationale 専用 Change ID は見つからない |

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
- App type: mobile app。AOSP evidence 上、Wear device は rationale intent requirement から除外される。
- App behavior: `READ_HEART_RATE`、`READ_HEALTH_DATA_IN_BACKGROUND`、その他 `android.permission.health.*` granular permission を明示 request する。
- Manifest / component: `Intent.ACTION_VIEW_PERMISSION_USAGE` と `HealthConnectManager.CATEGORY_HEALTH_PERMISSIONS` に対応する activity を提供する。

Compat framework:
- Mobile apps / health rationale 専用の compat framework Change ID は公式 compat framework changes では確認できなかった。
- 親項目の permission migration には `replace_body_sensor_permission_enabled` aconfig flag があるが、`is_fixed_read_only: true` であり app compat toggle ではない。

<a id="変更内容what-changed"></a>

#### 変更内容

- Android 16 / targetSdkVersion 36 以上では、親項目により `BODY_SENSORS` / `BODY_SENSORS_BACKGROUND` 前提の API が granular `android.permission.health.*` を要求する。
- mobile app が granular health permission を明示 request する場合、Health Connect と同じ privacy policy / rationale activity support が必要になる。
- HealthFitness service は `ACTION_VIEW_PERMISSION_USAGE` + `CATEGORY_HEALTH_PERMISSIONS` に対応する activity support を確認する。
- activity support がなく、enforcement 対象の場合、HealthFitness service は all health permissions を revoke する。
- Wear devices では rationale intent は現在 required ではないという分岐がある。
- split permission migration 由来の implicit health permission だけなら、phone でも rationale intent enforcement から除外される場合がある。

<a id="適用条件applicability"></a>

#### 適用条件

<a id="os-アップデート時の挙動os-update-behavior"></a>

##### OS アップデート時の挙動

- Android 16 に OS アップデートしただけで targetSdkVersion 35 以下の全アプリに同じ強制が適用されるか: No。
- legacy app については親項目の permission migration code が `BODY_SENSORS` / `READ_HEART_RATE`、`BODY_SENSORS_BACKGROUND` / `READ_HEALTH_DATA_IN_BACKGROUND` の state sync を行う。
- HealthFitness 側も split permission migration 由来の permission のみなら rationale intent enforcement を除外する経路がある。

<a id="targetsdkversion-36-以上での挙動targetsdkversion-36-behavior"></a>

##### targetSdkVersion 36 以上での挙動

- Android 16 / targetSdkVersion 36 以上で mobile app が granular health permission を明示 request する場合、privacy policy / rationale activity support が必要。
- `READ_HEART_RATE`、`READ_HEALTH_DATA_IN_BACKGROUND`、その他 Health Connect style read permissions を request する mobile app は対象になり得る。
- `BODY_SENSORS` only のままでは、親項目の Android 16 target behavior を満たさない。さらに `READ_HEART_RATE` へ移行すると mobile rationale requirement の対象になり得る。

##### Android 15 / targetSdkVersion 36

- Android 15 baseline では `Sensor.TYPE_HEART_RATE` doc は `BODY_SENSORS` のみを示していた。
- HealthFitness / Health Connect requirement 自体は以前から存在するが、Android 16 target の granular permission migration により mobile apps の該当範囲が広がる。
- Android 15 / targetSdkVersion 36 は Android 16 の公式 Behavior Change と同一とは結論しない。検証可能な場合は Android 16 / targetSdkVersion 36 と比較する。

##### Mobile app と Wear OS app

- HealthFitness `HealthConnectPermissionHelper` は `PackageManager.FEATURE_WATCH` を持つ device では rationale intent は currently required ではないと返す。
- したがって公式文書の `Mobile apps` requirement は mobile / phone class の app に重点がある。
- Wear OS Health Services / ProtoLayout は親項目の公式 statement 上は対象だが、本 section の rationale activity requirement とは分けて検証する。

<a id="期待挙動マトリクスexpected-behavior-matrix"></a>

#### 期待挙動の比較

<a id="os--targetsdkversion-matrix"></a>

##### OS・targetSdkVersionによる比較

| シナリオ | 期待挙動 | 根拠 / 注意 |
| --- | --- | --- |
| Android 16 / targetSdkVersion 35 | legacy app として permission sync / split permission migration の対象になり得る | rationale enforcement は split permission only なら除外され得る |
| Android 16 / targetSdkVersion 36 | granular health permission を明示 request する mobile app は rationale activity requirement 対象 | 公式文書 / HealthFitness evidence |
| Android 15 / targetSdkVersion 36 | Android 16 の parent permission migration と同一とは結論しない | Android 15 baseline では `TYPE_HEART_RATE` doc は `BODY_SENSORS` |

<a id="mobile-requirement-matrix"></a>

##### モバイルアプリの要件比較

| シナリオ | 期待挙動 / 確認点 |
| --- | --- |
| Android 16 / targetSdkVersion 36 / mobile app / `READ_HEART_RATE` / privacy policy activity declared | health permission grant / 유지が可能 |
| Android 16 / targetSdkVersion 36 / mobile app / `READ_HEART_RATE` / privacy policy activity missing | grant されない、または revoke され得る |
| Android 16 / targetSdkVersion 36 / mobile app / `READ_HEALTH_DATA_IN_BACKGROUND` / privacy policy activity declared | background health permission flow の前提を満たす |
| Android 16 / targetSdkVersion 36 / mobile app / `READ_HEALTH_DATA_IN_BACKGROUND` / privacy policy activity missing | grant されない、または revoke され得る |
| Android 16 / targetSdkVersion 36 / mobile app / `BODY_SENSORS` only | parent migration の target behavior を満たさない |
| Android 16 / targetSdkVersion 36 / mobile app / migrated granular permissions | rationale activity requirement を確認 |
| Android 16 / targetSdkVersion 36 / mobile app / Health Connect read permission flow | Health Connect と同じ rationale / privacy policy activity が必要 |
| Android 16 / targetSdkVersion 36 / mobile app / permission initially granted then privacy policy activity removed | package change handling で health permissions revoke |
| Android 16 / targetSdkVersion 36 / Wear OS app / Health Services flow | AOSP evidence 上 rationale intent は Wear device では required ではない。Wear SDK 側で別途検証 |
| Android 16 / targetSdkVersion 36 / foreground service type health | parent migration により granular health permissions を確認 |
| Android 16 / targetSdkVersion 36 / `Sensor.TYPE_HEART_RATE` | parent migration により `READ_HEART_RATE` を確認 |

<a id="影響対象affected-app-categories"></a>

#### 影響対象

- mobile app で `READ_HEART_RATE` を要求するアプリ。
- mobile app で `READ_HEALTH_DATA_IN_BACKGROUND` を要求するアプリ。
- mobile app でその他 `android.permission.health.*` granular permissions を要求するアプリ。
- `BODY_SENSORS` から granular permissions へ移行中のアプリ。
- privacy policy activity / rationale を未宣言の mobile app。
- privacy policy activity / rationale を宣言済みの mobile app。
- Health Connect permission flow を使う mobile app。
- `Sensor.TYPE_HEART_RATE` を使う mobile app。
- `FOREGROUND_SERVICE_TYPE_HEALTH` を使う mobile app。
- Wear OS Health Services を使う app。
- permission migration 済みアプリ。

### 対応と検証

<a id="テスト観点test-considerations"></a>

#### 検証観点

必須比較:
- Android 15 端末上の targetSdkVersion 35。
- Android 16 端末上の targetSdkVersion 35。
- Android 16 端末上の targetSdkVersion 36。
- Android 15 端末上の targetSdkVersion 36 が検証可能な場合の比較。

mobile rationale / privacy policy:
- `READ_HEART_RATE` request with privacy policy activity declared。
- `READ_HEART_RATE` request without privacy policy activity。
- `READ_HEALTH_DATA_IN_BACKGROUND` request with privacy policy activity declared。
- `READ_HEALTH_DATA_IN_BACKGROUND` request without privacy policy activity。
- privacy policy activity declared / missing / disabled / not exported の違い。
- permission grant / denial / revoke flow。
- permission initially granted 後に app update で privacy policy activity が消えた場合。
- Health Connect permission UI / platform permission UI の表示差。

parent permission migration:
- `BODY_SENSORS` only の既存挙動。
- `BODY_SENSORS` から `READ_HEART_RATE` へ移行後の permission request UX。
- `Sensor.TYPE_HEART_RATE` access。
- foreground service type health 起動。
- background sensor access。
- runtime permission request fallback behavior。
- existing user upgrade path。

<a id="推奨対応候補recommended-action-candidates"></a>

#### 対応候補

- `READ_HEART_RATE`、`READ_HEALTH_DATA_IN_BACKGROUND`、その他 `android.permission.health.*` を request する mobile app は、manifest に `ACTION_VIEW_PERMISSION_USAGE` + `CATEGORY_HEALTH_PERMISSIONS` 対応 activity を追加する。
- app update で privacy policy activity が消えないよう、manifest merge と enabled/exported/intent-filter を確認する。
- `BODY_SENSORS` から `READ_HEART_RATE` へ移行する際は、runtime permission request UX と Health Connect permission UI の両方をテストする。
- Wear OS app は mobile app requirement と分け、Wear Health Services / ProtoLayout の SDK guidance に従って検証する。

### 調査の根拠

<a id="公式ドキュメント確認original-documentation"></a>

#### 公式ドキュメント確認

<a id="原文statement"></a>

##### 原文

検証対象 statement:

```text
Mobile apps migrating to use the READ_HEART_RATE and other granular permissions must also declare an activity to display the app's privacy policy.
```

```text
This is the same requirement as Health Connect.
```

```text
Failure to provide the rationale for mobile apps will result in the permission being revoked.
```

<a id="最新本文との差分documentation-drift"></a>

##### 最新本文との差分

調査開始時に公式 URL の `#mobile` section を再確認した。確認時点の公式本文は、ユーザー提示の Original statements と実質差分はなかった。

確認した現行本文の要点:
- mobile apps が `READ_HEART_RATE` とその他 granular permissions へ移行する場合、privacy policy を表示する activity を declare する必要がある。
- これは Health Connect と同じ requirement。
- mobile apps が rationale を提供しない場合、permission は revoke される。

<a id="解釈interpretation"></a>

##### 解釈

この section は permission migration の子項目であり、`BODY_SENSORS` から `READ_HEART_RATE` へ移ること自体ではなく、mobile app が health permission grant を維持するために必要な additional declaration を説明している。

<a id="aosp-調査aosp-investigation"></a>

#### AOSP 調査

<a id="関連ファイルrelated-files"></a>

##### 関連ファイル

frameworks/base:
- `core/res/AndroidManifest.xml`
- `core/java/android/hardware/Sensor.java`
- `core/java/android/content/pm/ServiceInfo.java`
- `core/java/android/app/ForegroundServiceTypePolicy.java`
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
| `Sensor.TYPE_HEART_RATE` | `BODY_SENSORS` が必要 | SDK < 36 は `BODY_SENSORS`、SDK >= 36 は `READ_HEART_RATE` | parent permission migration の targetSdkVersion 36 gate |
| `HealthPermissions.java` | Health Connect permission class | `ACTION_VIEW_PERMISSION_USAGE` + health category support を health permission grant の前提として記載 | Health Connect と同じ requirement の根拠 |
| `HealthPermissionsManifest.xml` | granular health permissions | `READ_HEART_RATE` / `READ_HEALTH_DATA_IN_BACKGROUND` などが HEALTH group / dangerous | mobile app が request する permission 定義 |
| `HealthPermissionIntentAppsTracker` | intent tracker | `ACTION_VIEW_PERMISSION_USAGE` + `CATEGORY_HEALTH_PERMISSIONS` intent support を追跡 | privacy policy / rationale activity 検出経路 |
| `HealthConnectPermissionHelper#shouldEnforcePermissionUsageIntent` | helper | Wear exemption、explicit health permission request 判定、split permission exemption | mobile / Wear / migration 由来の分離 |
| `PermissionPackageChangesOrchestrator` | package changes | intent support removed / missing 時に `revokeAllHealthPermissions()` | permission revoked statement の根拠 |
| `HealthConnectPermissionHelper#revokeAllHealthPermissionsUnchecked` | revoke helper | granted health permissions と legacy BODY_SENSORS 系を revoke | missing rationale 時の revoke 対象 |
| `AppIdPermissionUpgrade` / `AppIdPermissionPolicy` | legacy permission sync | target < BAKLAVA の old/new permission state sync / mismatch revoke | OS update impact と targetSdk impact の分離 |

必須記入項目（Required context）:
- 入口 / 呼出元: app manifest activity intent filter -> PackageManager query -> `HealthPermissionIntentAppsTracker` -> `HealthConnectPermissionHelper#shouldEnforcePermissionUsageIntent()` -> `PermissionPackageChangesOrchestrator` -> `revokeAllHealthPermissions()`。
- 関連クラス・サービスの責務: HealthFitness / Health Connect permission controller は health permissions の grant / revoke、permission usage intent support、legacy permission migration を扱う。
- Baseline Android behavior: Android 15 では Android 16 target の `BODY_SENSORS` replacement はまだ公式 target behavior ではない。Health Connect requirement は存在するが、platform sensor permission migration と結び付く範囲は Android 16 で広がる。
- Target Android behavior: Android 16 / targetSdkVersion 36 以上の mobile app が granular health permission を明示 request する場合、privacy policy / rationale activity support が必要。
- Diff kind: changed condition / added requirement through parent migration。mobile requirement 自体は Health Connect mechanism だが、Android 16 target の permission migration により `READ_HEART_RATE` などへ移行する mobile app が対象になる。
- Classification support: targetSdkVersion 36 gate と mobile + explicit granular health permission request + rationale activity condition があるため `TARGET_SDK_36_CONDITIONAL`。
- Unrelated or excluded paths: Wear OS Health Services / ProtoLayout の API 実装詳細は Wear / Jetpack 側。ここでは mobile rationale requirement と分ける。

##### privacy policy / rationale activity の宣言方法

HealthFitness `HealthPermissions`:

```text
Apps must support Intent.ACTION_VIEW_PERMISSION_USAGE with
HealthConnectManager.CATEGORY_HEALTH_PERMISSIONS category to be granted read/write health data permissions.
```

HealthFitness `HealthPermissionIntentAppsTracker`:

```text
Intent healthIntent = new Intent(Intent.ACTION_VIEW_PERMISSION_USAGE);
healthIntent.addCategory(HealthConnectManager.CATEGORY_HEALTH_PERMISSIONS);
```

解釈:
- AndroidManifest に、上記 action / category に応答する activity を宣言する必要がある。
- 公式文書はこの activity を privacy policy を表示する activity と説明している。
- exported / enabled / resolvable などの component state は実機で確認が必要。少なくとも PackageManager が intent support ありと判断できる必要がある。

##### missing / removed 時の revoke 経路

`PermissionPackageChangesOrchestrator` は package change 時に intent support を更新し、support がなく enforcement 対象なら permission を revoke する。

```text
if (supportsIntent || !mPermissionHelper.shouldEnforcePermissionUsageIntent(packageName, userHandle)) {
    return;
}

mPermissionHelper.revokeAllHealthPermissions(
        packageName,
        "Health permissions usage activity has been removed.",
        userHandle);
```

`HealthConnectPermissionHelper#revokeAllHealthPermissionsUnchecked()` は granted health permissions を revoke し、legacy app の `BODY_SENSORS` / `BODY_SENSORS_BACKGROUND` も条件により revoke する。

解釈:
- 公式 statement の「Failure to provide the rationale ... permission being revoked」は AOSP evidence と整合する。
- permission initially granted 後に app update で activity が消えた場合も revoke path がある。

##### mobile app / Wear OS app の分離

`HealthConnectPermissionHelper#shouldEnforcePermissionUsageIntent()`:

```text
if (mPackageManager.hasSystemFeature(PackageManager.FEATURE_WATCH)) {
    return false;
}
```

解釈:
- Wear device では rationale intent は currently required ではない。
- Mobile apps section の customer-facing explanation では、phone / mobile app と Wear OS app を分ける。

##### split permission migration との関係

HealthFitness helper は、split permission migration 由来の `READ_HEART_RATE` / `READ_HEALTH_DATA_IN_BACKGROUND` だけの場合は rationale enforcement を除外する経路を持つ。

```text
When flag is enabled, and is requesting split permission, do not enforce permission usage intent on Phone.
```

解釈:
- OS update によって implicit に health permission が付与 / 同期される legacy app と、targetSdkVersion 36 化により granular permission を明示 request する app を分ける必要がある。
- 本 section の主対象は後者の mobile app。

##### parent permission migration の根拠

`Sensor.TYPE_HEART_RATE`:

```text
This sensor requires permission android.permission.BODY_SENSORS for SDK < 36 and
android.permission.health.READ_HEART_RATE for SDK >= 36.
```

`ServiceInfo.FOREGROUND_SERVICE_TYPE_HEALTH` / `ForegroundServiceTypePolicy` は `READ_HEART_RATE`、`READ_SKIN_TEMPERATURE`、`READ_OXYGEN_SATURATION` を health FGS の allowed permission として含む。

解釈:
- mobile rationale requirement は parent migration と密接に関連するが、permission enforcement そのものとは別の Health Connect requirement である。

<a id="facts--observations--hypotheses--conclusions"></a>

#### 事実・観察・仮説・調査上の結論

<a id="facts"></a>

##### 事実

- 公式 `Mobile apps` section は、granular permissions へ移行する mobile apps に privacy policy activity declaration を求めている。
- `HealthPermissions` は health data permissions の grant 前提として `ACTION_VIEW_PERMISSION_USAGE` + `CATEGORY_HEALTH_PERMISSIONS` support を求める。
- `HealthPermissionIntentAppsTracker` は上記 action / category の intent を作って support を追跡する。
- `PermissionPackageChangesOrchestrator` は support がなく enforcement 対象なら `revokeAllHealthPermissions()` を呼ぶ。
- `HealthConnectPermissionHelper` は Wear device では rationale intent は currently required ではないとする。
- `HealthConnectPermissionHelper` は split permission migration 由来の `READ_HEART_RATE` / `READ_HEALTH_DATA_IN_BACKGROUND` だけなら enforcement を除外し得る。

<a id="observations"></a>

##### 観察

- 公式文書の「same requirement as Health Connect」は、HealthFitness `HealthPermissions` の class comment と実装で確認できる。
- 「permission being revoked」は package change 時の support removal / missing による revoke path と整合する。
- mobile app requirement は parent permission migration とは別レイヤーの Health Connect permission controller requirement である。
- health permission 専用 compat Change ID は見つからなかった。

<a id="hypotheses"></a>

##### 仮説

- activity が manifest にあっても disabled / not exported / intent filter 不一致の場合、PackageManager query で support なしになり revoke 対象になる可能性がある。
- `READ_HEART_RATE` と `READ_HEALTH_DATA_IN_BACKGROUND` が split permission migration 由来で付与された targetSdkVersion 35 app は、明示 request する targetSdkVersion 36 app と異なる UX になる可能性がある。
- Health Connect permission UI と platform runtime permission UI の差により、permission migration 後の user education / fallback behavior が必要になる可能性がある。

<a id="conclusions"></a>

##### 調査上の結論

- 本項目の主分類は `TARGET_SDK_36_CONDITIONAL`。
- Android 16 / targetSdkVersion 36 以上の mobile app が granular health permission を明示 request する場合、permission 名の移行に加えて privacy policy / rationale activity の宣言が必要になる。
- missing / removed の場合は health permissions が revoke され得る。
- Wear OS app は AOSP evidence 上、この mobile rationale requirement から分離して扱う。
- 顧客向けには「Android 16 OS update だけ」「targetSdkVersion 36 化」「granular permission migration」「mobile app additional activity requirement」を混ぜない。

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
- https://developer.android.com/about/versions/16/behavior-changes-16#mobile

セクション:
- Mobile apps

Parent section:
- Health and fitness permissions

カテゴリ:
- Health and fitness

<a id="調査日investigation-date"></a>

##### 調査日

2026-07-03

<a id="信頼度confidence"></a>

##### 信頼度

- High for mobile privacy policy / rationale activity requirement and revoke path.
- Medium for Wear OS Health Services / ProtoLayout details.

理由:
- 公式文書、HealthFitness `HealthPermissions`、`HealthPermissionIntentAppsTracker`、`HealthConnectPermissionHelper`、`PermissionPackageChangesOrchestrator` が同じ requirement と revoke path を示している。
- Wear OS Health Services / ProtoLayout は公式文書上の対象だが、実装詳細は Wear / Jetpack 側に属するため、AOSP evidence としては mobile rationale enforcement から Wear が除外される点までを確認範囲にする。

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

[関連要約](../../../summaries/target/health-and-fitness/mobile-apps-health-fitness-permissions-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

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
| Android 16 / targetSdkVersion 35 | legacy / split permission migration として扱われ得る |
| Android 16 / targetSdkVersion 36 / mobile app / `READ_HEART_RATE` / privacy policy activity declared | health permission grant / 維持が可能 |
| Android 16 / targetSdkVersion 36 / mobile app / `READ_HEART_RATE` / privacy policy activity missing | grant されない、または revoke され得る |
| Android 16 / targetSdkVersion 36 / mobile app / `READ_HEALTH_DATA_IN_BACKGROUND` / activity declared | background health permission flow の前提を満たす |
| Android 16 / targetSdkVersion 36 / mobile app / `READ_HEALTH_DATA_IN_BACKGROUND` / activity missing | grant されない、または revoke され得る |
| Android 16 / targetSdkVersion 36 / mobile app / `BODY_SENSORS` only | parent permission migration の target behavior を満たさない |
| Android 16 / targetSdkVersion 36 / permission initially granted then activity removed | package change handling で health permissions revoke |
| Android 16 / targetSdkVersion 36 / Wear OS app | AOSP evidence 上 rationale intent は Wear device では required ではない |

<a id="テストマトリクスtest-matrix"></a>

#### 検証の比較表

| 端末 OS | targetSdkVersion | 条件 | 期待挙動 / 確認点 |
| --- | --- | --- | --- |
| Android 15 | 35 | baseline | 従来挙動 |
| Android 16 | 35 | OS update only | legacy / split permission migration を確認 |
| Android 16 | 36 | `READ_HEART_RATE` + activity declared | grant / access を確認 |
| Android 16 | 36 | `READ_HEART_RATE` + activity missing | denial / revoke を確認 |
| Android 16 | 36 | `READ_HEALTH_DATA_IN_BACKGROUND` + activity declared | background permission flow を確認 |
| Android 16 | 36 | `READ_HEALTH_DATA_IN_BACKGROUND` + activity missing | denial / revoke を確認 |
| Android 16 | 36 | granted 後に activity removed | package update 後の revoke を確認 |
| Android 16 | 36 | Wear OS app | mobile requirement と分けて検証 |

追加テスト:
- Android 15 / targetSdkVersion 36 が検証可能な場合の比較。
- activity declared / missing / disabled / not exported の違い。
- Health Connect permission UI / platform permission UI の表示差。
- `Sensor.TYPE_HEART_RATE` access。
- foreground service type health 起動。
- background sensor access。
- existing user upgrade path。

<a id="顧客向け説明explanation-for-customers"></a>

#### 顧客向け説明

Android 16 へ OS アップデートしただけの targetSdkVersion 35 アプリと、targetSdkVersion 36 化したアプリを混ぜて説明しません。
targetSdkVersion 36 以上の mobile app で `READ_HEART_RATE` などへ移行する場合、permission 名の変更に加えて privacy policy / rationale activity の宣言が必要です。
宣言がない、または app update で利用できなくなると、health permissions が revoke される可能性があります。

<a id="根拠evidence"></a>

#### 根拠

- 公式文書: https://developer.android.com/about/versions/16/behavior-changes-16#mobile
- AOSP files: `Sensor.java`、`ServiceInfo.java`、`ForegroundServiceTypePolicy.java`、`AppIdPermissionUpgrade.kt`、`AppIdPermissionPolicy.kt`。
- HealthFitness files: `HealthPermissions.java`、`HealthPermissionIntentAppsTracker.java`、`HealthConnectPermissionHelper.java`、`PermissionPackageChangesOrchestrator.java`。
- Source context: manifest activity intent support -> HealthPermissionIntentAppsTracker -> HealthConnectPermissionHelper -> revokeAllHealthPermissions。
- Gate conclusion: Android 16 以上 + targetSdkVersion 36 以上 + mobile app + explicit granular health permission request + rationale activity requirement。

#### 再検証記録（2026-08-22）

- Android 16 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](mobile-apps-health-fitness-permissions.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
