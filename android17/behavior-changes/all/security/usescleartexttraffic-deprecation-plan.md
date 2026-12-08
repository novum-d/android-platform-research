<a id="usescleartexttraffic-の-deprecation-plan"></a>

# usesCleartextTrafficの非推奨化計画

## 結論と対応

usesCleartextTrafficは将来releaseの廃止計画であり、Android17/target37で無条件にHTTPを禁止する変更ではない。r2ではtarget38以降のCompat gateを確認し、必要な平文許可をNetwork Security Configurationへ移行する準備として扱う。

- 主分類: UNKNOWN_NEEDS_MORE_EVIDENCE
- 信頼度: Medium
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- HTTP endpointとmanifest依存を棚卸しし、許可domainをNSCに限定して明示する。
- minSdk<24は旧OS用manifest属性とAPI24以降のNSCを両立する。

### 主な未確認・制約

- 将来release最終仕様と各network libraryのpolicy反映は別途確認。UNKNOWNはfuture条件の分類上の暫定値。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- manifest属性だけに依存し、明示Network Security Configurationがない経路。
- DEPRECATE_USES_CLEARTEXT_TRAFFICの既定条件はtarget>37。
- 制限分岐はAndroid17 r2にも存在する。target38条件をOS18専用のgateと解釈しない。将来条件のため、target37分類体系では暫定UNKNOWNとする。

### OS更新・targetSdkVersion・Compat条件

Conscrypt ManifestConfigSource.DEPRECATE_USES_CLEARTEXT_TRAFFIC=415007211、@EnabledAfter(CINNAMON_BUN)。異UIDを評価する場合はuid指定Compat、例外時target>37 fallback。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- HTTP endpointとmanifest依存を棚卸しし、許可domainをNSCに限定して明示する。
- minSdk<24は旧OS用manifest属性とAPI24以降のNSCを両立する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-16.0.0_r4` の期待挙動: Android16r4のManifestConfigSourceはmanifestのFLAG_USES_CLEARTEXT_TRAFFICから既定configを作り、今回のDEPRECATE_USES_CLEARTEXT_TRAFFIC上書きgateはない。明示NSCのpolicyは別経路。
- 比較先・旧target（36）の期待挙動: Android17/target36は415007211のdefaultが無効なので、この将来廃止gateによってmanifest値を無条件falseにしない。instant-app等の既存例外は残る。
- 比較先・新target（37）の期待挙動: Android17/target37もdefault対象外。r2の@EnabledAfter(CINNAMON_BUN)はtarget38以降であり、将来移行準備としてNSCへ必要domainを明示する。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- 将来release最終仕様と各network libraryのpolicy反映は別途確認。UNKNOWNはfuture条件の分類上の暫定値。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [usesClearTraffic deprecation plan](https://developer.android.com/about/versions/17/behavior-changes-all#uses-clear-traffic-deprecation)
- 検証対象の説明: usesCleartextTrafficは将来リリースで廃止予定のためNetwork Security Configurationへ移行を案内する。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/external/conscrypt` / `nsc/src/android/security/net/config/ManifestConfigSource.java` — `DEPRECATE_USES_CLEARTEXT_TRAFFIC / getConfigSource / DefaultConfigSource`。明示NSCがない場合にmanifest cleartext flagから既定policyを生成する。target>37 Compatが有効ならmanifest値をfalseへ上書きし、異UIDの場合はuid指定Compatを評価する。
- `platform/frameworks/base` / `core/res/res/values/attrs_manifest.xml` — `usesCleartextTraffic`。manifest属性の宣言・非推奨化説明を確認。属性の非推奨化とtarget37での通信強制停止を混同しない。

### 差分解釈

Android 16側の該当pathを明示diffし、Android 17で追加または更新された条件と比較した。

比較元で確認した挙動: Android16r4のManifestConfigSourceはmanifestのFLAG_USES_CLEARTEXT_TRAFFICから既定configを作り、今回のDEPRECATE_USES_CLEARTEXT_TRAFFIC上書きgateはない。明示NSCのpolicyは別経路。

Android 17 r1 → r2で再確認した点: 実装はframeworks/baseからexternal/conscrypt nsc/srcへ移管。deprecate_uses_cleartext_traffic2 flag撤去、@EnabledAfterはBAKLAVAからCINNAMON_BUNへ。NSC指定時はmanifest default sourceとは別。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「Conscrypt ManifestConfigSource.DEPRECATE_USES_CLEARTEXT_TRAFFIC=415007211、@EnabledAfter(CINNAMON_BUN)。異UIDを評価する場合はuid指定Compat、例外時target>37 fallback。」であり、分類 `UNKNOWN_NEEDS_MORE_EVIDENCE` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

将来release最終仕様と各network libraryのpolicy反映は別途確認。UNKNOWNはfuture条件の分類上の暫定値。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

usesCleartextTrafficは将来releaseの廃止計画であり、Android17/target37で無条件にHTTPを禁止する変更ではない。r2ではtarget38以降のCompat gateを確認し、必要な平文許可をNetwork Security Configurationへ移行する準備として扱う。 信頼度はMedium。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 16 → Android 17
- 比較元タグ: `android-16.0.0_r4`
- 比較先タグ: `android-17.0.0_r2`
- 要約: [usesCleartextTrafficの非推奨化計画の要約](../../../summaries/all/security/usescleartexttraffic-deprecation-plan-summary.md)
- 詳細な再検証記録: [全件台帳](../../../analysis/REVALIDATION_2026-12-08.md)、[コマンド・出力指紋](../../../analysis/REVALIDATION_2026-12-08.json)

### AOSP証拠ワークスペース

ローカル作業ツリーを証拠には使用せず、以下の明示タグを使用した。パスが移管された場合はprojectをまたいだ比較を分けて記録する。

#### `platform/frameworks/base`

- 公式リモートURL: https://android.googlesource.com/platform/frameworks/base
- チェックアウト先: `frameworks-base`
- 比較元タグ・解決済みコミット: `android-16.0.0_r4` → `45034f0663f960d9ee5fb0a101a4732b71f6e2f4`
- 比較先タグ・解決済みコミット: `android-17.0.0_r2` → `008444ab4b0b846a884dcbe6de97d8d5cd4e7451`
- 旧比較先タグ・解決済みコミット: `android-17.0.0_r1` → `94b4c163b7dfe5ce3607f7bb8456f9573f7de57d`
- 作業ツリーの変更リスク: 確認時clean。タグを明示し、作業ツリー差分を証拠に混ぜていない。
- 比較コマンド:

```sh
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/com/android/internal/pm/parsing/pkg/PackageImpl.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/com/android/internal/pm/parsing/pkg/PackageImpl.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/api/current.txt
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/api/current.txt
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/res/res/values/attrs_manifest.xml
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/res/res/values/attrs_manifest.xml
git -C frameworks-base show android-16.0.0_r4:packages/NetworkSecurityConfig/platform/src/android/security/net/config/ManifestConfigSource.java
git -C frameworks-base show android-17.0.0_r1:packages/NetworkSecurityConfig/platform/src/android/security/net/config/ManifestConfigSource.java
```

#### `platform/external/conscrypt`

- 公式リモートURL: https://android.googlesource.com/platform/external/conscrypt
- チェックアウト先: `tmp/aosp-checkouts/Conscrypt`
- 比較元タグ・解決済みコミット: `android-16.0.0_r4` → `771401e90ac8728487b599e5b87e0628ed528ea0`
- 比較先タグ・解決済みコミット: `android-17.0.0_r2` → `5cf7a620f867e90ff22a5f0c0ec93cccc655e30d`
- 作業ツリーの変更リスク: 確認時clean。タグを明示し、作業ツリー差分を証拠に混ぜていない。
- 比較コマンド:

```sh
git -C tmp/aosp-checkouts/Conscrypt diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- nsc/src/android/security/net/config/ManifestConfigSource.java
diff -u /tmp/revalidation17logs/918bdfebbd61.android-16.0.0_r4.old /tmp/revalidation17logs/918bdfebbd61.r2
git -C frameworks-base show android-16.0.0_r4:packages/NetworkSecurityConfig/platform/src/android/security/net/config/ManifestConfigSource.java
diff -u /tmp/revalidation17logs/918bdfebbd61.android-17.0.0_r1.old /tmp/revalidation17logs/918bdfebbd61.r2
git -C frameworks-base show android-17.0.0_r1:packages/NetworkSecurityConfig/platform/src/android/security/net/config/ManifestConfigSource.java
```

## 所有者の判断

最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `TARGET_SDK_37_CONDITIONAL` → `UNKNOWN_NEEDS_MORE_EVIDENCE`。信頼度: Medium → Medium。
- 今回の差分解釈: 実装はframeworks/baseからexternal/conscrypt nsc/srcへ移管。deprecate_uses_cleartext_traffic2 flag撤去、@EnabledAfterはBAKLAVAからCINNAMON_BUNへ。NSC指定時はmanifest default sourceとは別。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

Android 17 の all apps ページは、将来 release で `usesCleartextTraffic` element を deprecate する計画を示している。Android 17 で全アプリに対して即時かつ無条件に HTTP cleartext 接続を壊す変更とは読めない。

一方、Android 17 AOSP tag には実装準備が入っている。`usesCleartextTraffic` attribute は `@Deprecated` / flagged API となり、`ManifestConfigSource` には `DEPRECATE_USES_CLEARTEXT_TRAFFIC = 415007211L` が追加された。feature flag `deprecate_uses_cleartext_traffic2` と compat change が両方有効な場合、manifest の `FLAG_USES_CLEARTEXT_TRAFFIC` は Network Security Config の default source で false に上書きされる。

顧客向けには、`usesCleartextTraffic` だけに依存せず、必要な domain を Network Security Configuration の `cleartextTrafficPermitted` で明示する移行タスクとして扱う。`minSdkVersion < 24` のアプリでは API 24 未満向けに `usesCleartextTraffic="true"` を残しつつ、API 24 以上向けに Network Security Configuration を追加する必要がある。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: Medium

#### 最初に確認する対応候補

- `usesCleartextTraffic` と HTTP endpoint を棚卸しする。

- Network Security Configuration を導入し、必要 domain のみ `cleartextTrafficPermitted="true"` にする。

- `minSdkVersion < 24` の場合は API 24 未満向けに `usesCleartextTraffic="true"` を残しつつ、API 24 以上向けに Network Security Configuration も追加する。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- ChangeIdは`@Disabled`で、targetSdkVersion 37以上での既定有効化はannotationだけでは確認できない。Android 17での即時制限ではなく、将来の非推奨化計画として扱う。
- 2026-08-22の再検証では、実機観測を新規実施していない。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- TARGET_SDK_37_CONDITIONAL

公式文書からの初期適用条件判断:
- 公式文書は Android 17 の `Behavior changes: all apps` ページにこの項目を掲載している。
- ただし本文は "In a future release" と説明しており、Android 17 で全アプリに即時 runtime behavior change があるとは述べていない。
- Android 17 AOSP tag では `usesCleartextTraffic` attribute が `@Deprecated` / flagged API になり、Network Security Config 側に `DEPRECATE_USES_CLEARTEXT_TRAFFIC = 415007211L` が追加されている。
- 実装上は feature flag `deprecate_uses_cleartext_traffic2` と compat change が両方有効な場合、`android:usesCleartextTraffic` 由来の default config が false に上書きされる。
- aconfig の説明は「targetSdk version C+ で `usesCleartextTraffic` を無視する」としているが、`ManifestConfigSource` の ChangeId は `@Disabled` で、default-enabled evidence はこの checkout だけでは完了していない。

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 17 に OS アップデートしただけで適用されるか | No / 少なくとも無条件適用ではない | 実装は feature flag + compat change の内側。公式文書も future deprecation plan と説明。 |
| targetSdkVersion 37 以上が必要か | 意図としては Yes / 条件付き | aconfig description は targetSdk C+ で無視すると説明。ただし ChangeId annotation は `@Disabled` で default state の追加確認が必要。 |
| 追加の実行時条件があるか | ある | Network Security Config を指定していない、`usesCleartextTraffic` に依存している、feature flag と compat change が有効、cleartext HTTP が必要。 |
| Compat Change ID が関係するか | Yes | `ManifestConfigSource.DEPRECATE_USES_CLEARTEXT_TRAFFIC = 415007211L`。 |

<a id="適用条件分類applicability-classification"></a>

#### 適用条件分類

適用される条件:
- [ ] OS update / all apps on Android 17 regardless of targetSdkVersion
- [ ] targetSdkVersion >= 37 on Android 17+
- [x] targetSdkVersion >= 37, with additional runtime conditions
- [ ] Mainline / Google Play system update dependent
- [ ] API addition only, not a behavior change
- [ ] Unknown / 追加根拠が必要

必要な実行時条件:
- Androidバージョン: Android 17 以上の実装で確認。
- targetSdkVersion: aconfig description 上は C / Android 17 以上。ただし compat default state は追加確認が必要。
- 端末・形態: 公式文書からは条件なし。
- 権限・API・コンポーネント条件: unencrypted HTTP connection、`android:usesCleartextTraffic`、Network Security Configuration、`cleartextTrafficPermitted`。
- アプリ・プロセス状態の条件: Network Security Config を指定せず、manifest の `usesCleartextTraffic` だけで cleartext を許可している場合に影響する可能性がある。

Compat framework:
- Change ID: `415007211`
- 変更名: `DEPRECATE_USES_CLEARTEXT_TRAFFIC`
- 既定状態: source annotation は `@Disabled`。targetSdk C+ default enable はこの checkout だけでは未確認。
- テスト時の切り替え可否: `UsesCleartextTrafficDeprecationTest` が `@EnableCompatChanges` / `@DisableCompatChanges` と `@EnableFlags` / `@DisableFlags` の組み合わせを検証している。

分類信頼度:
- Medium

<a id="適用条件applicability"></a>

#### 適用条件

<a id="os-アップデート時の挙動os-update-behavior"></a>

##### OS アップデート時の挙動

- Android 17 に OS アップデートしただけで適用されるか: 無条件には適用されない。公式文書は future release の deprecation plan と説明し、AOSP 実装も feature flag + compat change の内側にある。
- targetSdkVersion に依存しない根拠: なし。むしろ aconfig description は targetSdk C+ を示す。
- Android 16 以前での挙動: Network Security Config がない場合、manifest の `usesCleartextTraffic` flag が default cleartext policy に反映される。

<a id="targetsdkversion-37-以上での挙動targetsdkversion-37-behavior"></a>

##### targetSdkVersion 37 以上での挙動

- targetSdkVersion 37 以上で適用されるか: 意図としては Yes / 条件付き。feature flag description は targetSdk C+ で無視すると説明する。
- Android 17 / targetSdkVersion 36: compat change が無効なら従来通り `usesCleartextTraffic` が default cleartext policy に反映される想定。
- Android 17 / targetSdkVersion 37: feature flag と compat change が有効で、Network Security Config がない場合、`usesCleartextTraffic` は false 扱いになる可能性がある。
- opt-out / temporary override の有無: compat change と feature flag による制御はテストで確認できるが、一般 app 向け opt-out は公式文書に記載されていない。対応は Network Security Configuration への移行。

<a id="その他の条件other-conditions"></a>

##### その他の条件

- 端末・形態: 公式文書からは条件なし。
- permission: 公式文書からは permission 条件なし。
- API usage: unencrypted HTTP connection、Network Security Configuration、`cleartextTrafficPermitted`。
- manifest attribute: `android:usesCleartextTraffic`。
- app config: Network Security Config を明示していない場合に manifest fallback path が関係する。

#### 開発者影響

影響を受ける可能性がある app:
- HTTP cleartext connection が必要で、Network Security Configuration を使っていないアプリ。
- `android:usesCleartextTraffic="true"` だけで cleartext を許可しているアプリ。
- legacy HTTP API、閉域網 endpoint、IoT / gateway / partner integration を使うアプリ。

影響が限定的な app:
- HTTPS 化済みのアプリ。
- Network Security Configuration で必要 domain の `cleartextTrafficPermitted` を明示しているアプリ。
- cleartext traffic を使わないアプリ。

ユーザー影響:
- cleartext HTTP が必要な通信で接続失敗が発生する可能性がある。
- 認証、同期、決済、デバイス連携などが legacy HTTP endpoint に依存している場合、機能停止として見える可能性がある。

#### サービス影響例

このセクションは、公式文書と AOSP 根拠から導いた「起こりうる影響例」を記録する。特定サービスで実際に発生確認した事実ではない。

<a id="例1example-1-google-home--tp-link-tapo--canon-print-のような-local-http-device-setup"></a>

##### 例1: Google Home / TP-Link Tapo / Canon PRINT のような ローカルHTTP機器の設定

- 具体サービス例: Google Home、TP-Link Tapo、Canon PRINT、Epson Smart Panel、Nature Remo。
- 影響を受ける実装パターン: 初期設定中の device AP / LAN endpoint へ `http://192.168.x.x` や `http://device.local` で接続し、`usesCleartextTraffic="true"` だけで許可している実装。
- 発生条件: Android 17 / targetSdkVersion 37 以上、feature flag + compat change が有効、Network Security Config を明示していない場合。
- ユーザーに見える症状: IoT 機器、プリンター、カメラの初期設定や LAN 操作で HTTP 接続が失敗する可能性。
- 技術的に起きていること: manifest の `usesCleartextTraffic` fallback が Network Security Config の default policy に反映されず、cleartext が許可されない。
- 推奨対応シーン: local device onboarding、LAN device control、printer / camera / hub 連携。
- 検証観点: Network Security Config の domain / base-config、private IP / `.local`、targetSdkVersion 36 / 37、minSdkVersion < 24 互換。
- 根拠: 公式文書、`DEPRECATE_USES_CLEARTEXT_TRAFFIC` compat change、`ManifestConfigSource` evidence。
- Confidence（信頼度）: Medium。release flag default は未解決。
- 注意: 上記サービスで発生確認した事実ではない。Network Security Config を明示済みなら影響は限定的。

<a id="例2example-2-社内-api--legacy-partner-api-を使う業務アプリ"></a>

##### 例2: 社内 API / 既存の外部連携API を使う業務アプリ

- 具体サービス例: Salesforce Field Service 連携、SAP Fiori Client 連携、社内 warehouse / POS / logistics アプリ。
- 影響を受ける実装パターン: 閉域網や legacy partner endpoint への HTTP cleartext を、manifest の `usesCleartextTraffic` だけで許可している実装。
- 発生条件: Android 17 target 37 移行時に manifest fallback が無視され、Network Security Config がない場合。
- ユーザーに見える症状: 社内 API への同期、在庫照会、POS 連携、配送端末連携が接続失敗になる可能性。
- 技術的に起きていること: app-wide manifest flag ではなく、Network Security Config による明示 domain policy が必要になる。
- 推奨対応シーン: enterprise / B2B / warehouse / retail / closed-network integration。
- 検証観点: HTTPS 化可否、domain-specific cleartext allow、API 24 未満 fallback、debug / staging config。
- 根拠: 公式文書の deprecation plan と AOSP の feature flag + compat gated behavior。
- Confidence（信頼度）: Medium。
- 注意: 上記サービスで発生確認した事実ではない。将来 release plan のため、Android 17 では flag / compat default を確認する必要がある。

<a id="顧客向け説明customer-facing-explanation"></a>

#### 顧客向け説明

Android 17 の文書では、将来 release で `usesCleartextTraffic` element を deprecate する計画が示されています。Android 17 AOSP には、その準備として `usesCleartextTraffic` を `@Deprecated` 化し、feature flag と compat change が有効な場合に manifest の `usesCleartextTraffic` を Network Security Config の デフォルト ポリシー へ反映しない実装が追加されています。

HTTP cleartext が必要なアプリは、`usesCleartextTraffic` だけに依存せず、Network Security Configuration で必要な domain を明示してください。`minSdkVersion` が 24 未満の場合は API 24 未満向けに `usesCleartextTraffic="true"` を残しつつ、API 24 以上向けに Network Security Configuration も追加する必要があります。

### 対応と検証

<a id="推奨対応候補recommended-action-candidates"></a>

#### 対応候補

開発者向け対応候補:
- `usesCleartextTraffic` と HTTP endpoint を棚卸しする。
- Network Security Configuration を導入し、必要 domain のみ `cleartextTrafficPermitted="true"` にする。
- `minSdkVersion < 24` の場合は API 24 未満向けに `usesCleartextTraffic="true"` を残しつつ、API 24 以上向けに Network Security Configuration も追加する。
- `minSdkVersion >= 24` の場合は Network Security Configuration への移行を優先し、`usesCleartextTraffic` への依存をなくす。
- Android 17 / targetSdkVersion 36 と 37 の両方で、Network Security Config あり / なしの cleartext 接続を確認する。

<a id="テスト観点test-matrix"></a>

#### 検証観点

| 端末 OS | targetSdkVersion | 条件 | 期待挙動 |
| --- | --- | --- | --- |
| Android 16 | 36 | Network Security Config なし / `usesCleartextTraffic=true` | baseline。manifest flag が default cleartext policy に反映される。 |
| Android 17 | 36 | Network Security Config なし / `usesCleartextTraffic=true` | compat change が無効なら従来挙動の想定。 |
| Android 17 | 37 | Network Security Config なし / `usesCleartextTraffic=true` / flag + compat enabled | manifest flag が無視され、cleartext が許可されない可能性。 |
| Android 17 | 37 | Network Security Config あり / domain cleartext permitted | 必要 domain で cleartext が許可される想定。 |

<a id="未解決事項open-questions"></a>

#### 未解決事項

- `DEPRECATE_USES_CLEARTEXT_TRAFFIC` compat change が Android 17 release build で targetSdkVersion 37 以上に default-enabled される evidence。
- `deprecate_uses_cleartext_traffic2` feature flag の release default。
- 公式文書の future release plan と Android 17 実装 gate の対応関係。

### 調査の根拠

#### 公式ドキュメント確認

<a id="原文statement"></a>

##### 原文

Page title:
- Behavior changes: all apps

Page URL:
- https://developer.android.com/about/versions/17/behavior-changes-all

ページ種別:
- all apps

Section title:
- usesCleartextTraffic deprecation plan

検証対象の原文:
- In a future release, Android plans to deprecate the `usesCleartextTraffic` element.
- Apps that need unencrypted HTTP connections should migrate to a Network Security Configuration file.
- Network Security Configuration lets apps specify which domains need cleartext connections.
- Network Security Configuration files are supported only on API level 24 and higher.
- If an app has `minSdkVersion` lower than 24, it should set `usesCleartextTraffic` to `true` and use a Network Security Configuration file.
- If an app has `minSdkVersion` 24 or higher, it can use a Network Security Configuration file and does not need `usesCleartextTraffic`.

<a id="解釈interpretation"></a>

##### 解釈

この項目は、Android 17 で即時に `usesCleartextTraffic` の挙動を全アプリへ変えるというより、将来の deprecation に備えた migration guidance と読むのが自然である。ただし AOSP 実装には feature flag / compat change 付きの挙動変更が入っており、targetSdkVersion 37 以上を想定した段階的移行の可能性がある。

<a id="aosp-調査aosp-investigation"></a>

#### AOSP 調査

##### チェックアウト状態

確認コマンド:

```bash
git -C frameworks-base status --short
git -C frameworks-base tag --list android-16.0.0_r4
git -C frameworks-base tag --list android-17.0.0_r1
```

結果:
- `frameworks-base` の `status --short` は空で、未コミット変更 は確認されなかった。
- `android-16.0.0_r4` tag は存在する。
- `android-17.0.0_r1` tag は存在する。

<a id="関連ファイルrelated-files"></a>

##### 関連ファイル

確認した主なファイル:
- `core/java/android/security/flags.aconfig`
- `core/res/res/values/attrs_manifest.xml`
- `core/api/current.txt`
- `core/java/com/android/internal/pm/parsing/pkg/PackageImpl.java`
- `packages/NetworkSecurityConfig/platform/src/android/security/net/config/ManifestConfigSource.java`
- `packages/NetworkSecurityConfig/tests/src/android/security/net/config/UsesCleartextTrafficDeprecationTest.java`

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Android 16 の基準挙動（baseline） | Android 17 の挙動 | このコードパスを根拠にする理由 |
| --- | --- | --- | --- |
| `attrs_manifest.xml` / `usesCleartextTraffic` | attribute は通常 API として存在 | `@Deprecated` と `@FlaggedApi(android.security.Flags.FLAG_DEPRECATE_USES_CLEARTEXT_TRAFFIC2)` が追加され、Network Security Config 併用を推奨 | 公式文書の deprecation plan と一致する API surface evidence |
| `core/api/current.txt` / `R.attr.usesCleartextTraffic` | deprecated ではない | `@Deprecated @FlaggedApi("android.security.deprecate_uses_cleartext_traffic2")` | public API surface 上も deprecation が反映される |
| `flags.aconfig` / `deprecate_uses_cleartext_traffic2` | `deprecate_uses_cleartext_traffic` が fixed read-only flag として存在 | `deprecate_uses_cleartext_traffic2` が exported flag として追加され、targetSdk C+ で XML application flag を無視すると説明 | 実装 gate の feature flag |
| `ManifestConfigSource.DEPRECATE_USES_CLEARTEXT_TRAFFIC` | なし | `@ChangeId @Disabled static final long 415007211L` が追加 | app compatibility gate |
| `ManifestConfigSource.getConfigSource()` | Network Security Config がない場合、`ApplicationInfo.FLAG_USES_CLEARTEXT_TRAFFIC` から default cleartext policy を作る | compat change と feature flag が有効な場合、`usesCleartextTraffic = false` に上書き | 実際に `usesCleartextTraffic` を無効化する behavior path |
| `UsesCleartextTrafficDeprecationTest` | なし | flag と compat change の両方が enabled のときだけ `isCleartextTrafficPermitted()` が false になることを検証 | gate の組み合わせと期待挙動を示すテスト evidence |

<a id="実装-pathruntime-path"></a>

<a id="実装-path"></a>

##### 実装経路

1. アプリが Network Security Config を指定していない。
2. `ManifestConfigSource.getConfigSource()` が manifest 由来の `ApplicationInfo.FLAG_USES_CLEARTEXT_TRAFFIC` から `DefaultConfigSource` を作ろうとする。
3. `CompatChanges.isChangeEnabled(DEPRECATE_USES_CLEARTEXT_TRAFFIC)` と `deprecateUsesCleartextTraffic2()` が両方 true の場合、`usesCleartextTraffic` は false に上書きされる。
4. 結果として manifest の `android:usesCleartextTraffic="true"` だけでは cleartext traffic permitted default にならない。
5. cleartext を許可したい場合は Network Security Configuration の `cleartextTrafficPermitted` で明示する必要がある。

<a id="差分確認diff-review"></a>

##### 差分確認

確認コマンド:

```bash
git -C frameworks-base diff android-16.0.0_r4 android-17.0.0_r1 -- \
  core/java/android/security/flags.aconfig \
  core/res/res/values/attrs_manifest.xml \
  core/api/current.txt \
  packages/NetworkSecurityConfig/platform/src/android/security/net/config/ManifestConfigSource.java \
  packages/NetworkSecurityConfig/tests/src/android/security/net/config/UsesCleartextTrafficDeprecationTest.java
```

確認結果:
- `usesCleartextTraffic` attribute に deprecated / flagged API annotation が追加された。
- `deprecate_uses_cleartext_traffic2` flag が追加された。
- `ManifestConfigSource` に compat ChangeId `415007211L` と `usesCleartextTraffic = false` への上書き処理が追加された。
- `UsesCleartextTrafficDeprecationTest` が追加され、flag と compat change が両方 enabled のときのみ cleartext が false になることを検証している。

差分解釈:
- Source diff type: changed condition / changed default / API deprecation。
- Behavior Change を支える evidence: manifest attribute の deprecation annotation と Network Security Config 側の gate が追加されている。
- 分類を支える evidence: OS update all-apps の無条件変更ではなく、feature flag + compat change + targetSdk C+ 意図 + Network Security Config 未指定という条件付きの変更。

<a id="関連しない--除外した-path"></a>

##### 関連しない / 除外した経路

- Network Security Config XML を明示しているアプリでは、`XmlConfigSource` が使われるため、この manifest fallback path の影響は限定される。
- 既に HTTPS 化済みで cleartext traffic を使わないアプリは、runtime 影響を受けにくい。
- `minSdkVersion < 24` の互換性説明は、API 24 未満で Network Security Config が使えないための migration guidance であり、Android 17 の runtime gate そのものではない。

### 調査情報と参照

<a id="基本情報metadata"></a>

#### 基本情報

<a id="調査対象-android-バージョンandroid-versions"></a>

##### 調査対象 Android バージョン

比較元:
- android-16.0.0_r4

比較先:
- android-17.0.0_r1

以前の targetSdkVersion:
- 36

対象 targetSdkVersion:
- 37

<a id="behavior-change-文書behavior-change-source"></a>

<a id="behavior-change-文書"></a>

##### 挙動変更の公式文書

文書:
- https://developer.android.com/about/versions/17/behavior-changes-all

関連文書:
- https://developer.android.com/guide/topics/manifest/application-element#usesCleartextTraffic
- https://developer.android.com/privacy-and-security/security-config
- https://developer.android.com/training/articles/security-config#CleartextTrafficPermitted

セクション:
- usesCleartextTraffic deprecation plan

ページ種別:
- Behavior changes: all apps

<a id="調査日investigation-date"></a>

##### 調査日

2026-06-18

<a id="信頼度confidence"></a>

##### 信頼度

- Medium

理由:
- Android 17 AOSP tag で ChangeId、feature flag、Network Security Config 側の実装、テストを確認できた。
- ただし ChangeId は `@Disabled` で、targetSdkVersion 37 以上に対する default enable 状態は annotation だけでは確認できない。
- 公式文書も Android 17 即時 enforcement ではなく future deprecation plan として説明しているため、High confidence にはしない。

### 所有者の判断

<a id="人間の判断欄human-decision"></a>


最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断

### 更新・再検証履歴

#### 再検証記録（2026-08-22）

<a id="調査日investigation-date-1"></a>

##### 調査日

- 2026-08-22

<a id="公式ドキュメント再確認original-documentation-recheck"></a>

##### 公式ドキュメント再確認

- Android 17 の all-apps / target Behavior Change ページを再取得し、このレポートが参照する公式 section の掲載と適用範囲を再確認した。
- 公式ページの最終更新表示: all-apps / target: 2026-08-14 UTC。
- Android 17 compat framework 一覧は 2026-08-22 時点でも HTTP 404 のため、公式 Behavior Change 文書と AOSP annotation / gate を正とした。
- 既存の引用は短い要約として扱い、適用条件は公式ページ種別と AOSP gate の両方で再評価した。

<a id="aosp-証拠ワークスペースaosp-evidence-workspaces"></a>

##### AOSP 証拠ワークスペース


###### `platform/frameworks/base`

- AOSPプロジェクト: `platform/frameworks/base`
- 公式リモートURL: `https://android.googlesource.com/platform/frameworks/base`
- チェックアウト先: `frameworks-base/`
- 作業ツリー: Clean
- 比較元タグ / 解決済みコミット: `android-16.0.0_r4` / `45034f0663f960d9ee5fb0a101a4732b71f6e2f4`
- 比較先タグ / 解決済みコミット: `android-17.0.0_r1` / `94b4c163b7dfe5ce3607f7bb8456f9573f7de57d`
- 比較コマンド: `git -C frameworks-base diff --no-renames --name-only android-16.0.0_r4 android-17.0.0_r1`
- 作業ツリーの変更リスク・制約: なし。明示タグ比較のため working tree の内容は根拠に含めない。


<a id="ソース文脈差分解釈の再確認source-context-reviewed--diff-interpretation"></a>

##### ソース文脈・差分解釈の再確認

- 各 official remote で Android 16 / 17 の最新通常リリースタグが `android-16.0.0_r4` / `android-17.0.0_r1` のままであることを確認した。
- 上表の project-level `--name-only` 比較を再実行し、既存本文の path / symbol 別 source context、gate、追加・削除・条件変更・既定値変更・差分なしの解釈を再確認した。
- タグと解決済み commit が既存調査の比較対象から変わっていないため、本文の evidence record を別タグへ機械的に置換していない。
- 実機 Observed は新規実施していない。既存の「未実施」「未確認」および不足根拠はそのまま維持した。

<a id="事実facts"></a>

##### 事実

- `android-16.0.0_r4` と `android-17.0.0_r1` は 2026-08-22 時点の最新通常リリースタグである。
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
- 全件再検証の横断記録は [`android17/analysis/REVALIDATION_2026-08-22.md`](../../../analysis/REVALIDATION_2026-08-22.md) を参照する。

<a id="human-decision"></a>

##### 所有者の判断

- この再検証では最終 priority、severity、release readiness、顧客説明優先度を変更していない。
- 人間の判断は [Android 17 Decision Log](../../../decisions/DECISION_LOG.md) を正とする。

### 要約の補足記録

[関連要約](../../../summaries/all/security/usescleartexttraffic-deprecation-plan-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

#### 対象

Android 17 Behavior Change

比較元:
- android-16.0.0_r4

比較先:
- android-17.0.0_r1

以前の targetSdkVersion:
- 36

対象 targetSdkVersion:
- 37

<a id="早見マトリクス"></a>

#### 早見表

| シナリオ | 影響 |
| --- | --- |
| Android 17 / targetSdkVersion 36 | compat change が無効なら従来通り `usesCleartextTraffic` が default cleartext policy に反映される想定。 |
| Android 17 / targetSdkVersion 37 | flag + compat change が有効で Network Security Config がない場合、`usesCleartextTraffic` が false 扱いになる可能性。 |
| Android 17 / targetSdkVersion 37 + Network Security Config | 必要 domain の `cleartextTrafficPermitted` を明示することで cleartext を許可する想定。 |

<a id="テストマトリクス"></a>

#### 検証の比較表

| 端末 OS | targetSdkVersion | 期待挙動 |
| --- | --- | --- |
| Android 16 | 36 | baseline。`usesCleartextTraffic` と Network Security Configuration の現行挙動を確認。 |
| Android 17 | 36 | compat change が無効なら従来挙動の想定。 |
| Android 17 | 37 | flag + compat enabled では、Network Security Config なしの `usesCleartextTraffic` が無視される可能性。 |

#### 顧客向け説明

Android 17 の文書では、将来 release で `usesCleartextTraffic` element を deprecate する計画が示されています。AOSP 実装上も、feature flag と compat change が有効な場合に manifest の `usesCleartextTraffic` を Network Security Config の デフォルト ポリシー へ反映しない path が追加されています。

HTTP が必要なアプリは Network Security Configuration へ移行し、必要な domain だけ `cleartextTrafficPermitted="true"` を明示してください。

<a id="根拠evidence"></a>

#### 根拠

- 公式ドキュメント: https://developer.android.com/about/versions/17/behavior-changes-all
- 検証対象の原文: future release で `usesCleartextTraffic` element を deprecate する計画があり、unencrypted HTTP connection が必要なアプリは Network Security Configuration file へ移行すべき。
- AOSP ファイル: `core/java/android/security/flags.aconfig`, `core/res/res/values/attrs_manifest.xml`, `core/api/current.txt`, `packages/NetworkSecurityConfig/platform/src/android/security/net/config/ManifestConfigSource.java`, `packages/NetworkSecurityConfig/tests/src/android/security/net/config/UsesCleartextTrafficDeprecationTest.java`
- AOSP ソース文脈: `ManifestConfigSource.getConfigSource()` が feature flag + compat change 有効時に `usesCleartextTraffic = false` に上書きする。
- 差分解釈: changed condition / changed default / API deprecation。
- ゲート結論: `DEPRECATE_USES_CLEARTEXT_TRAFFIC = 415007211L` と `deprecate_uses_cleartext_traffic2` が gate。targetSdk 37 default-enabled evidence は追加確認が必要。

#### 再検証記録（2026-08-22）

- Android 17 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](usescleartexttraffic-deprecation-plan.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
