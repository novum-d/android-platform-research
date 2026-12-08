<a id="improved-security-against-intent-redirection-attacks-調査レポート"></a>

# Intentリダイレクト攻撃からの保護強化 調査レポート

## 結論と対応

Android16は外部由来のサブIntent転送攻撃への既定保護を提供する。 条件変更・補強。creator token/opt-outはr36にもあり、r4ではserver catch-all key収集などが拡張される。Activity起動時のcreator権限/URI grant確認を再読した。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- 外部入力由来の `Intent` extras / ClipData から `Intent` を取り出して launch している箇所を棚卸しする。
- nested Intent を launch する前に component / package / action / data scheme / host / categories / flags / ClipData / URI grants を allowlist validation する。
- private / non-exported component を nested Intent 経由で起動する設計を見直す。

### 主な未確認・制約

- 当初調査ではservice・bind・broadcast経路の制約をActivityStarterと同等には確認できていない。Android 15製品ビルドの既定フラグとAPI公開状態も、タグに準備コードがあるだけでは確定できない。
- flagの製品既定値とService/Broadcastを含む全起動経路を確認したActivity経路だけでは保証できない。reflectionと外部SDK連携は未実行。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Android16のall-apps変更、外部から受け取るnested Intentを転送する経路。 確認したActivity経路にtarget36 gateなし。preventIntentRedirectやabort/throw flag、token有効性、creator/launcher UIDが条件。compile35以下向けreflection案内はcompileSDK条件。

### OS更新・targetSdkVersion・Compat条件

確認したActivity経路にtarget36 gateなし。preventIntentRedirectやabort/throw flag、token有効性、creator/launcher UIDが条件。compile35以下向けreflection案内はcompileSDK条件。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- 外部入力由来の `Intent` extras / ClipData から `Intent` を取り出して launch している箇所を棚卸しする。
- nested Intent を launch する前に component / package / action / data scheme / host / categories / flags / ClipData / URI grants を allowlist validation する。
- private / non-exported component を nested Intent 経由で起動する設計を見直す。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-15.0.0_r36` の期待挙動: Android 15 r36にも外部由来のnested Intentへcreator tokenを付ける処理、Activity起動時にcreator権限を確認する処理、保護除外APIの準備実装がある。実効保護はpreventIntentRedirectやabort／throw等のフラグに依存し、全製品での既定値は未確認。
- 比較先・旧target（35）の期待挙動: Android 16 r4／targetSdkVersion 35でも、外部由来Intentのtoken・creator UID・起動権限／URI grantをActivity起動経路で確認する。r4にはserver側のnested key再収集等の補強があり、保護とabort／throwの実効状態は各フラグに依存する。
- 比較先・新target（36）の期待挙動: Android 16 r4／targetSdkVersion 36でも35と同じ確認経路を使い、確認範囲にtarget36固有の適用ゲートはない。Service／Broadcastを含む全転送経路や製品版フラグ状態までは確定しない。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- 当初調査ではservice・bind・broadcast経路の制約をActivityStarterと同等には確認できていない。Android 15製品ビルドの既定フラグとAPI公開状態も、タグに準備コードがあるだけでは確定できない。
- flagの製品既定値とService/Broadcastを含む全起動経路を確認したActivity経路だけでは保証できない。reflectionと外部SDK連携は未実行。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Improved security against Intent redirection attacks](https://developer.android.com/about/versions/16/behavior-changes-all#intent-redirect-attacks)
- 検証対象の説明: Android16は外部由来のサブIntent転送攻撃への既定保護を提供する。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/frameworks/base` / `core/java/android/content/Intent.java` — `removeLaunchSecurityProtection|maybeMarkAsMissingCreatorTokenInternal|collectExtraIntentKeys\(|EXTENDED_FLAG_MISSING_CREATOR_OR_INVALID_TOKEN`。nested foreign Intentのcreator token採取/検証と明示opt-out API。
- `platform/frameworks/base` / `services/core/java/com/android/server/am/ActivityManagerService.java` — `if \(!preventIntentRedirect|collectExtraIntentKeys|IntentCreatorToken`。server側token付与・検証。
- `platform/frameworks/base` / `services/core/java/com/android/server/wm/ActivityStarter.java` — `IntentCreatorToken.isValid|EXTENDED_FLAG_MISSING_CREATOR_OR_INVALID_TOKEN|logAndThrowExceptionForIntentRedirect|preventIntentRedirectAbortOrThrowException`。Activity起動時のcreator UID権限/URI grant再確認とfail/abort flag。
- `platform/frameworks/base` / `core/java/android/security/responsible_apis_flags.aconfig` — `name: "prevent_intent_redirect|name: "content_uri_permission_apis"`。個別flag定義。flag定義だけで製品既定有効を断定しない。

### 差分解釈

条件変更・補強。creator token/opt-outはr36にもあり、r4ではserver catch-all key収集などが拡張される。Activity起動時のcreator権限/URI grant確認を再読した。

比較元で確認した挙動: Android 15 r36にも外部由来のnested Intentへcreator tokenを付ける処理、Activity起動時にcreator権限を確認する処理、保護除外APIの準備実装がある。実効保護はpreventIntentRedirectやabort／throw等のフラグに依存し、全製品での既定値は未確認。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「確認したActivity経路にtarget36 gateなし。preventIntentRedirectやabort/throw flag、token有効性、creator/launcher UIDが条件。compile35以下向けreflection案内はcompileSDK条件。」であり、分類 `OS_UPDATE_ALL_APPS` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

当初調査ではservice・bind・broadcast経路の制約をActivityStarterと同等には確認できていない。Android 15製品ビルドの既定フラグとAPI公開状態も、タグに準備コードがあるだけでは確定できない。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

Android16は外部由来のサブIntent転送攻撃への既定保護を提供する。 条件変更・補強。creator token/opt-outはr36にもあり、r4ではserver catch-all key収集などが拡張される。Activity起動時のcreator権限/URI grant確認を再読した。 信頼度はMedium。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 15 → Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 要約: [Intentリダイレクト攻撃からの保護強化 調査レポートの要約](../../../summaries/all/security/improved-security-against-intent-redirection-attacks-summary.md)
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
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- core/java/android/content/Intent.java
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- services/core/java/com/android/server/am/ActivityManagerService.java
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- services/core/java/com/android/server/wm/ActivityStarter.java
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- core/java/android/security/responsible_apis_flags.aconfig
```

## 所有者の判断

最終優先度:
- Critical / High / Medium / Low

判断（Decision）:
- Explain / Monitor / Ignore / Further investigation required

顧客説明優先度:
- TBD by human

リリース判定（Release readiness decision）:
- TBD by human

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `OS_UPDATE_ALL_APPS` → `OS_UPDATE_ALL_APPS`。信頼度: Medium → Medium。
- 今回の差分解釈: 条件変更・補強。creator token/opt-outはr36にもあり、r4ではserver catch-all key収集などが拡張される。Activity起動時のcreator権限/URI grant確認を再読した。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

Android 16 では、外部アプリが制御できる top-level Intent の extras / ClipData に含まれる nested Intent を、脆弱なアプリが自分の context で launch する Intent redirection attack に対して、platform 側の hardening が既定で入る。

主な実装は Activity launch path にあり、nested Intent の creator token を使って「誰がその nested Intent を作ったか」を追跡し、token がない / 不正な場合、または creator が launch 権限や URI grant 権限を満たさない場合に、log / stats / abort / SecurityException の対象になる。

この変更は targetSdkVersion 36 化だけの影響ではなく、Android 16 OS 上で nested Intent forwarding を行うアプリに影響し得る。一方、`Intent#removeLaunchSecurityProtection()` による opt-out は security protection を弱めるため、通常は nested Intent の allowlist validation / IntentSanitizer 等で安全に処理することが推奨される。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: Medium

#### 最初に確認する対応候補

- 外部入力由来の `Intent` extras / ClipData から `Intent` を取り出して launch している箇所を棚卸しする。

- nested Intent を launch する前に component / package / action / data scheme / host / categories / flags / ClipData / URI grants を allowlist validation する。

- private / non-exported component を nested Intent 経由で起動する設計を見直す。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- 当初調査ではservice・bind・broadcast経路の制約をActivityStarterと同等には確認できていない。Android 15製品ビルドの既定フラグとAPI公開状態も、タグに準備コードがあるだけでは確定できない。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- `OS_UPDATE_ALL_APPS`

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 16 に OS アップデートしただけで適用されるか | Yes / Conditional | 公式 all apps ページは Android 16 上の全アプリ向け変更として掲載している。AOSP Activity launch path では targetSdkVersion 36 gate は見つからず、`prevent_intent_redirect` aconfig と creator token / compat change で制御される。影響は nested Intent launch pattern を持つ場合に発生する。 |
| targetSdkVersion 36 以上が必要か | No | `ActivityStarter` / `ActivityManagerService` / `Intent` の確認範囲では targetSdkVersion 36 gate は見つからない。 |
| 追加の実行時条件があるか | Yes | 外部入力由来の top-level Intent から extras / ClipData 内の nested Intent を取得し、その nested Intent を activity launch するような Intent redirection pattern が必要。 |
| Compat Change ID が関係するか | Yes | AOSP `ActivityStarter` に `ENABLE_PREVENT_INTENT_REDIRECT_TAKE_ACTION = 29623414` があり、`@ChangeId` / `@Overridable` と `CompatChanges.isChangeEnabled(..., callingUid)` を確認した。公式 compat framework 一覧では該当 ID を確認できなかった。 |

<a id="適用条件分類applicability-classification"></a>

#### 適用条件分類

適用される条件:
- [x] OS update / all apps on Android 16 regardless of targetSdkVersion
- [ ] targetSdkVersion >= 36 on Android 16+
- [ ] targetSdkVersion >= 36, with additional runtime conditions
- [ ] Mainline / Google Play system update dependent
- [ ] API addition only, not a behavior change
- [ ] Unknown / needs more evidence

必要な実行時条件:
- Androidバージョン: Android 16
- targetSdkVersion: 条件なし。targetSdkVersion 35 / 36 の両方が影響対象になり得る。
- 端末・形態: 条件なし。
- 権限・API・コンポーネント条件: nested / embedded / forwarded Intent を activity launch すること。特に extras / Parcelable array / Parcelable list / ClipData 内の Intent。
- アプリ・プロセス状態の条件: untrusted caller から受けた Intent を別 component launch に使う flow。

Compat framework:
- Change ID: `29623414`
- 変更名: `ENABLE_PREVENT_INTENT_REDIRECT_TAKE_ACTION`
- 既定状態: AOSP annotation は `@ChangeId` / `@Overridable`。`@Disabled` / `@EnabledAfter` は確認できないため、source 上は targetSdkVersion gate ではない。ただし公式 compat framework 一覧では未確認。
- テスト時の切替可否: `@Overridable` のため platform compat override 対象になり得るが、公式 testing command は確認できない。

分類信頼度:
- Medium

分類根拠:
- 公式文書ページ: `behavior-changes-all` の Security section。
- 適用条件の公式記述: Android 16 all apps ページは、Android 16 上で実行される全アプリに適用される変更として説明している。
- AOSPのtargetSdkVersion条件: 見つからない。
- Compat frameworkの項目: AOSP `@ChangeId` は確認したが、公式 compat framework 一覧には見つからない。

<a id="変更内容what-changed"></a>

#### 変更内容

##### 変更点

- Android 16 の Activity launch path は nested Intent の creator token を検証し、missing / invalid token を `EXTENDED_FLAG_MISSING_CREATOR_OR_INVALID_TOKEN` として扱う。
- creator token が有効な nested Intent では、launch caller だけでなく nested Intent creator の UID / package も考慮して start permission / IntentFirewall / PermissionPolicy / URI grant を再検証する。
- Android 16 diff では `INTENT_REDIRECT_BLOCKED` stats logging、error code 化、server-side nested key collection、ClipData token verification が強化されている。
- `Intent#removeLaunchSecurityProtection()` は `EXTENDED_FLAG_MISSING_CREATOR_OR_INVALID_TOKEN` を消し、creator token info を削除する opt-out API として公開されている。

<a id="適用条件applicability"></a>

##### 適用条件

<a id="os-アップデート時の挙動os-update-behavior"></a>

###### OS アップデート時の挙動

- Android 16 にアップデートしただけで適用されるか: Yes / Conditional。
- targetSdkVersion に依存しない根拠: AOSP の `ActivityStarter` / `ActivityManagerService` / `Intent` で targetSdkVersion 36 gate は見つからない。公式ページも all apps ページ。
- Android 15 以前での挙動: `android-15.0.0_r36` にも flagged implementation は存在する。ただし公式 Android 16 Behavior Change としての説明、Android 16 diff の enforcement 強化、API 36 compile guidance を踏まえると、顧客説明では Android 16 OS 上の既定 hardening として扱う。Android 15 実機 / flag state は別途検証が必要。

<a id="targetsdkversion-36-以上での挙動targetsdkversion-36-behavior"></a>

###### targetSdkVersion 36 以上での挙動

- targetSdkVersion 36 以上で適用されるか: targetSdkVersion 36 は必要条件ではない。
- Android 16 以外で targetSdkVersion 36 にした場合の挙動: AOSP evidence だけでは Android 15 device 上の targetSdkVersion 36 が同じ enforcement を受けるとは結論できない。
- opt-out / temporary override の有無: `Intent#removeLaunchSecurityProtection()`。compileSdkVersion 36 以上なら直接 API、compileSdkVersion 35 以下は reflection fallback と公式文書にあるが非推奨。

<a id="その他の条件other-conditions"></a>

###### その他の条件

- 端末・形態: 条件なし。
- permission: URI grant / component permission / exported state / IntentFirewall / PermissionPolicy と相互作用する。
- API usage: `startActivity()` / `startActivityForResult()` / `startActivities()` 等の Activity launch path で確認。
- manifest attribute: private / non-exported component、permission-protected component、exported component の違いが影響する。
- component boundary: untrusted source から nested Intent を受け取り、別 component を launch する場合。

<a id="影響分析impact-analysis"></a>

#### 影響分析

<a id="影響を受けるアプリaffected-apps"></a>

##### 影響を受けるアプリ

- deep link router / navigation router を持つアプリ
- OAuth / SSO / authentication redirect handler を持つアプリ
- notification click / workflow router を持つアプリ
- share target / file open / document handoff を扱うアプリ
- nested Intent extras を受け取って launch するアプリ
- external app から受け取った Intent extras を信頼しているアプリ
- private / non-exported component を内部 Intent で起動するアプリ
- URI permission grant / ClipData を伴う Intent forwarding を行うアプリ
- plugin framework / mini app / SDK dispatcher / cross-app workflow を持つアプリ
- WebView / browser / custom tabs / URL router と Intent launch を連携するアプリ
- SDK / library が nested Intent forwarding を内部利用するアプリ

<a id="影響を受けない--低影響のアプリnon-affected-apps"></a>

##### 影響を受けない / 低影響のアプリ

- nested / forwarded Intent を launch しないアプリ
- 外部入力に由来しない自前生成の explicit Intent だけを launch するアプリ
- nested Intent を launch 前に allowlist validation しているアプリ
- component / package / action / data / categories / flags / ClipData / URI grants を検証・削除しているアプリ
- `IntentSanitizer` または同等の sanitizer を使うアプリ
- opt-out を使わず Android 16 hardening 下で動作するアプリ

<a id="顧客影響customer-impact"></a>

#### 顧客影響

##### Android 16 へ OS アップデートしただけの影響

Android 16 端末上では、targetSdkVersion 35 のままでも unsafe nested Intent forwarding が Activity launch 時に block / exception / abort / log の対象になる可能性がある。影響は Intent redirection pattern を持つ機能に限定される。

##### targetSdkVersion 36 化した時の影響

この項目自体は targetSdkVersion 36 化で有効になる変更ではない。targetSdkVersion 36 への移行影響として説明しない。

##### compileSdkVersion 36 化した時の影響

compileSdkVersion 36 以上では `Intent#removeLaunchSecurityProtection()` を直接参照できる。ただしこれは opt-out API の利用可否であり、runtime enforcement の適用条件ではない。

<a id="opt-out-risk"></a>

##### 一時回避のリスク

`removeLaunchSecurityProtection()` は nested Intent の launch security protection を外す。互換性回避のために必要な場合でも、first-party / allowlisted flow に限定し、security review と regression test を必須にすべきである。

<a id="期待挙動マトリクスexpected-behavior-matrix"></a>

#### 期待挙動の比較

<a id="os--targetsdkversion-matrix"></a>

##### OS・targetSdkVersionによる比較

| シナリオ | 期待挙動 | 根拠 / 備考 |
| --- | --- | --- |
| Android 16 / targetSdkVersion 35 | nested Intent activity launch hardening の対象になり得る | targetSdkVersion gate は見つからない |
| Android 16 / targetSdkVersion 36 | targetSdkVersion 35 と同様に対象になり得る | targetSdkVersion 36 固有ではない |
| Android 15 / targetSdkVersion 36 | 要検証 | Android 15 tag に flagged implementation はあるが、公式 Android 16 behavior としての既定適用は別扱い |

<a id="detailed-matrix"></a>

##### 詳細比較

| シナリオ | 期待挙動 / 影響 |
| --- | --- |
| Android 16 / targetSdkVersion 35 / normal Intent launch | 通常は影響なし |
| Android 16 / targetSdkVersion 36 / normal Intent launch | 通常は影響なし |
| Android 16 / targetSdkVersion 35 / nested Intent from untrusted extras | hardening 対象になり得る |
| Android 16 / targetSdkVersion 36 / nested Intent from untrusted extras | hardening 対象になり得る |
| Android 16 / attacker-controlled top-level Intent | nested Intent が含まれる場合に risk |
| Android 16 / sub-level Intent in extras | creator token / missing token check の対象 |
| Android 16 / explicit private component launch via nested Intent | creator 側の launch 権限が再検証され、block / exception 対象になり得る |
| Android 16 / exported component launch via nested Intent | 通常は launch 可能だが creator / permission / firewall policy に依存 |
| Android 16 / URI grant forwarding via nested Intent | creator UID でも URI grant が再検証され、失敗時は exception 対象になり得る |
| Android 16 / ClipData forwarding via nested Intent | ClipData 内 Intent も token verification 対象 |
| Android 16 / startActivity with nested Intent | confirmed enforcement path |
| Android 16 / startService with nested Intent | `prepareToLeaveProcess()` は確認。ActivityStarter 相当 enforcement は未確認 |
| Android 16 / bindService with nested Intent | `prepareToLeaveProcess()` は確認。ActivityStarter 相当 enforcement は未確認 |
| Android 16 / sendBroadcast with nested Intent | 今回の AOSP 確認範囲では未確定 |
| Android 16 / removeLaunchSecurityProtection() not called | default hardening 維持 |
| Android 16 / removeLaunchSecurityProtection() called | missing / invalid token flag と creator token info が削除され、protection が弱まる |
| Android 16 / compileSdkVersion 36 / direct removeLaunchSecurityProtection() | 直接 API 呼び出し可能 |
| Android 16 / compileSdkVersion 35 or lower / reflection opt-out | 公式は技術的に可能とするが非推奨 |
| Android 16 / app validates nested Intent before launch | 推奨対応。compat risk と security risk を下げる |
| Android 16 / app does not validate nested Intent before launch | block / exception / security risk の両方がある |
| Android 16 / IntentSanitizer or equivalent allowlist used | 推奨 |
| Android 16 / legitimate flow requiring opt-out | first-party / allowlisted flow に限定して要 review |
| Android 16 / malicious flow blocked by default hardening | 期待される security improvement |
| Android 15 / targetSdkVersion 36 / same app behavior if technically comparable | 要実機検証 |
| app migrates away from unsafe intent forwarding | 推奨 |
| app opts out without validation | 非推奨。脆弱性 risk が残る |

### 対応と検証

<a id="推奨対応候補recommended-action-candidates"></a>

#### 対応候補

- 外部入力由来の `Intent` extras / ClipData から `Intent` を取り出して launch している箇所を棚卸しする。
- nested Intent を launch する前に component / package / action / data scheme / host / categories / flags / ClipData / URI grants を allowlist validation する。
- private / non-exported component を nested Intent 経由で起動する設計を見直す。
- URI grant flags は必要最小限にし、untrusted nested Intent からの grant forwarding を避ける。
- `IntentSanitizer` または同等の sanitizer を導入する。
- `removeLaunchSecurityProtection()` は互換性上どうしても必要な first-party flow のみに限定し、security review とテストを行う。
- compileSdkVersion 35 以下で reflection opt-out を使う設計は避け、可能なら compileSdkVersion 36 へ更新する。

<a id="テスト観点test-matrix--qa"></a>

#### テスト観点

- Android 15 端末上の targetSdkVersion 35
- Android 16 端末上の targetSdkVersion 35
- Android 16 端末上の targetSdkVersion 36
- Android 15 端末上の targetSdkVersion 36 が検証可能な場合の比較
- compileSdkVersion 36
- compileSdkVersion 35 or lower
- normal explicit / implicit Intent launch
- attacker-controlled top-level Intent
- nested / sub-level Intent stored in extras
- nested Intent to exported component
- nested Intent to non-exported / private component
- nested Intent with action / data / categories / package / component variations
- nested Intent with URI grants
- nested Intent with ClipData
- startActivity / startActivityForResult
- startService / bindService
- sendBroadcast / ordered broadcast, if relevant
- removeLaunchSecurityProtection() not called
- removeLaunchSecurityProtection() called directly
- removeLaunchSecurityProtection() accessed by reflection
- IntentSanitizer / allowlist validation
- malicious input blocked / sanitized / logged
- legitimate flow still works
- exception type / logcat message / stack trace / user-visible failure
- security regression test for intent redirection
- URI access leakage test
- private component launch prevention test
- opt-out review / threat model / user data exposure review
- graceful fallback / error handling

<a id="evidence-gaps--follow-up"></a>

#### 不足根拠と追加確認

- 公式 compat framework changes page では `29623414` を確認できなかった。AOSP source 上は `@ChangeId` / `@Overridable`。
- Android 15 tag に flagged implementation が存在するため、Android 15 実機上の default flag state / SDK exposure / behavior は端末 build で別途確認が必要。
- service / bind / broadcast path については request の対象に含まれているが、ActivityStarter と同じ enforcement path は未確認。実機・CTS・追加 AOSP 調査が必要。
- `IntentSanitizer` は app-side mitigation guidance として有用だが、この platform hardening の enforcement 実装そのものではない。

### 調査の根拠

<a id="公式ドキュメント確認original-documentation"></a>

#### 公式ドキュメント確認

<a id="原文statement"></a>

##### 原文

公式文書は以下を説明している。

- Android 16 は一般的な Intent redirection attack に対して既定の security hardening を提供する。
- 多くの通常の Intent 利用では互換性問題は起きない見込みであり、開発中に breakage の metrics を監視していた。
- Intent redirection は、攻撃者が top-level Intent の内容を部分的または完全に制御し、被害アプリが extras 内の untrusted sub-level Intent を launch する場合に起きる。
- これにより、被害アプリの context で private component が起動されたり、privileged action が実行されたり、URI access を得たりする可能性がある。
- Android 16 は launch security protections から opt out する新 API を導入する。
- Android 16 SDK / API 36 以上で compile するアプリは `Intent#removeLaunchSecurityProtection()` を直接使える。
- Android 15 SDK / API 35 以下で compile するアプリは reflection でアクセスできるが、推奨されない。

<a id="解釈interpretation"></a>

##### 解釈

この Behavior Change は、app が外部由来の nested Intent をそのまま launch する unsafe forwarding pattern を platform 側で検知 / 抑止するもの。`targetSdkVersion` ではなく Android 16 OS の実装差分として扱う。

ただし、opt-out API をソースコードから直接参照できるかは `compileSdkVersion 36` の API availability の話であり、`targetSdkVersion 36` の runtime gate とは別である。

<a id="aosp-調査aosp-investigation"></a>

#### AOSP 調査

<a id="関連ファイルrelated-files"></a>

##### 関連ファイル

- `frameworks-base/core/java/android/content/Intent.java`
- `frameworks-base/core/java/android/content/ClipData.java`
- `frameworks-base/core/java/android/os/Bundle.java`
- `frameworks-base/core/java/android/app/ContextImpl.java`
- `frameworks-base/core/java/android/app/Instrumentation.java`
- `frameworks-base/core/java/android/app/IntentSender.java`
- `frameworks-base/services/core/java/com/android/server/am/ActivityManagerService.java`
- `frameworks-base/services/core/java/com/android/server/wm/ActivityStarter.java`
- `frameworks-base/services/core/java/com/android/server/wm/ActivityStartController.java`
- `frameworks-base/core/java/android/security/responsible_apis_flags.aconfig`
- `frameworks-base/core/api/current.txt`
- `frameworks-base/core/tests/coretests/src/android/content/IntentTest.java`
- `frameworks-base/services/tests/mockingservicestests/src/com/android/server/am/ActivityManagerServiceTest.java`

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Android 15 の基準挙動（baseline） | Android 16 の挙動 | このコードパスを根拠にする理由 |
| --- | --- | --- | --- |
| `Intent#collectExtraIntentKeys()` | flagged implementation は存在するが、client-side collection が中心。 | `collectExtraIntentKeys(boolean forceUnparcel)` が追加され、system server 側で fallback collection できる。parceled value を不用意に unparcel しない分岐も追加。 | nested Intent の key を収集し、creator token を付与する入口。 |
| `Intent#checkCreatorToken()` / `maybeMarkAsMissingCreatorToken()` | extras の token verification は存在。 | ClipData の token verification も追加。foreign Intent かつ trusted creator token がない場合に missing / invalid flag を付ける。 | target app process で nested Intent を取り出す時に、不正 token を flag 化する経路。 |
| `Intent#removeLaunchSecurityProtection()` | flagged public API surface に存在。 | 同じく `@FlaggedApi("android.security.prevent_intent_redirect")`。missing / invalid flag を消し、creator token info を削除する。 | 公式 opt-out API の実体。 |
| `ContextImpl#startActivityAsUser()` / `Instrumentation#execStartActivity()` | Activity launch 前に `collectExtraIntentKeys()` / `prepareToLeaveProcess()` を呼ぶ。 | 同様の path により nested Intent keys が収集される。 | app API から ActivityTaskManager へ行く前の preparation path。 |
| `ActivityManagerService#addCreatorToken()` | nested Intent に creator token を付与。未収集時は `intent.collectExtraIntentKeys()`。 | 未収集時は `EXTRA_INTENT_KEYS_COLLECTED_ON_SERVER` を stats log し、`intent.collectExtraIntentKeys(true)` により server-side collection。 | top-level Intent の nested Intent に creator UID/package を紐づける server-side path。 |
| `ActivityStarter#executeRequest()` | missing token / creator URI grant / permission check failure で log / exception / abort path が存在。 | `INTENT_REDIRECT_BLOCKED` stats logging と structured error code が追加。creator の start permission / IntentFirewall / PermissionPolicy / URI grant を再検証。 | Activity launch の実 enforcement path。 |
| `ActivityStartController#startActivities()` | creator token を見て creator UID を考慮する。 | 同様。 | 複数 Activity launch path でも creator token を見る根拠。 |
| `ContextImpl#startServiceCommon()` / bind service | `prepareToLeaveProcess()` は呼ぶ。 | 同様。ActivityStarter 相当の creator-token enforcement は確認できない。 | request には service / bind / broadcast も含まれるが、実 enforcement は activity path と分ける必要があるため。 |

必須記入項目（Required context）:
- 入口 / 呼出元: `ContextImpl.startActivity*()` / `Instrumentation.execStartActivity()` -> `ActivityTaskManagerService` -> `ActivityStarter`。
- 関連クラス・サービスの責務: `Intent` は nested Intent keys / creator token metadata を保持し、`ActivityManagerService` は creator token を付与し、`ActivityStarter` は launch 時に権限・URI grant を再検証する。
- アプリAPI・システムイベントから変更箇所への経路: app が top-level Intent を launch 前に `prepareToLeaveProcess()` し、nested Intent keys が収集され、system server で creator token が付与され、target app が nested Intent を取り出して再 launch する時に token / grant check が走る。
- 関連しない経路を除外した理由: call redirection / profile redirection / Ravenwood redirection は別機能。service / broadcast path は `prepareToLeaveProcess()` 以外の ActivityStarter 相当 enforcement が見つからないため、今回の confirmed behavior からは分けた。

<a id="差分解釈diff-interpretation"></a>

##### 差分解釈

| 確認した差分 | 解釈 | Behavior Change との関係 | 信頼度 |
| --- | --- | --- | --- |
| `Intent#collectExtraIntentKeys(boolean forceUnparcel)` 追加 | nested Intent key collection を system server fallback でも可能にする changed behavior。 | default hardening の取りこぼしを減らす。 | High |
| `ClipData.Item#getIntent()` が token verification enabled 時のみ `maybeMarkAsMissingCreatorToken()` を呼ぶよう変更 | ClipData 内 nested Intent の token verification を明示的に制御する changed condition。 | ClipData 経由の nested Intent も hardening 対象に含める。 | High |
| `ActivityManagerService#addCreatorToken()` が未収集時に stats logging し `collectExtraIntentKeys(true)` を呼ぶ | server-side safety net の追加。 | client-side collection 不備を補う。 | High |
| `ActivityStarter` が error code と `INTENT_REDIRECT_BLOCKED` stats logging を追加 | blocked / exception / abort の observability 強化。 | 公式文書の metrics / hardening と整合する。 | Medium-High |
| `removeLaunchSecurityProtection()` が missing flag と creator token info を削除 | opt-out API。 | 公式 opt-out guidance の実装根拠。 | High |
| targetSdkVersion 36 gate が見つからない | OS update / all apps 変更として解釈。 | classification を `OS_UPDATE_ALL_APPS` とする根拠。 | Medium-High |
| Android 15 tag にも flagged implementation が存在 | Android 15 baseline は単純な「完全に存在しない」ではない。 | Android 16 公式挙動としての既定適用と、Android 15 前段実装を混同しない。 | Medium |

必須分類（Required interpretation）:
- Added behavior: Android 16 diff で server-side nested key collection、ClipData token verification、stats logging / error code 化が追加。
- Removed behavior: 今回の主機能に関する明確な removal は確認していない。
- Changed condition / gate: `collectExtraIntentKeys` に `forceUnparcel` 条件、ClipData token verification enabled 条件が追加。
- Changed default: 公式上は Android 16 で by-default hardening。AOSP tag diff だけでは flag default の Android 15/16差は直接確認できない。
- No behavior change found: `removeLaunchSecurityProtection()` method 自体は `android-15.0.0_r36` `current.txt` にも flagged API として見えるため、API symbol の単純追加だけを Android 16 diff としては扱わない。

<a id="事実facts"></a>

##### 事実

- 公式文書はこの項目を Android 16 all apps / Security として掲載している。
- `Intent#removeLaunchSecurityProtection()` は `@FlaggedApi("android.security.prevent_intent_redirect")` で public API surface に存在する。
- `Intent#removeLaunchSecurityProtection()` は `EXTENDED_FLAG_MISSING_CREATOR_OR_INVALID_TOKEN` を clear し、`removeCreatorTokenInfo()` を呼ぶ。
- `Intent#prepareToLeaveProcess(..., isTopLevel=true)` は top-level Intent に対して `collectExtraIntentKeys()` を呼ぶ。
- `ActivityManagerService.IntentCreatorToken` は creator UID / package と Intent key fields を保持する Binder token。
- `ActivityStarter` は missing / invalid token、creator URI grant failure、creator start permission failure、IntentFirewall failure、PermissionPolicy failure を intent redirect error として扱う。
- `ActivityStarter` の action-taking path は `ENABLE_PREVENT_INTENT_REDIRECT_TAKE_ACTION = 29623414` と `preventIntentRedirectAbortOrThrowException()` に依存する。
- `ActivityStarter` に targetSdkVersion 36 gate は見つからない。
- `IntentTest` / `ActivityManagerServiceTest` は nested Intent key collection、creator token 付与、foreign Intent の missing token flag を検証している。

<a id="観察observations"></a>

##### 観察

- 公式文書の「Android 16 introduces a new API」は SDK availability / documentation の観点で妥当だが、AOSP `android-15.0.0_r36` tag には flagged API symbol と関連実装の一部が存在する。
- Android 16 diff は「完全新規実装」よりも「既存 flagged hardening の強化・公開・既定化」に近い。
- `startService()` / `bindService()` / broadcast は `Intent.prepareToLeaveProcess()` により nested key collection には関与し得るが、確認できた block / throw / URI grant creator check は Activity launch path である。
- `removeLaunchSecurityProtection()` は app-wide opt-out ではなく、その Intent object の creator-token protection を削除する局所的 opt-out である。

<a id="仮説hypotheses"></a>

##### 仮説

- Android 15 tag に含まれる flagged implementation は、Android 16 公開前の feature flag / staged rollout / metrics collection 用の前段実装だった可能性がある。
- 公式文書の「metrics」は、AOSP の `INTENT_REDIRECT_BLOCKED` / `INTENT_CREATOR_TOKEN_ADDED` / `EXTRA_INTENT_KEYS_COLLECTED_ON_SERVER` stats logging と関連する可能性がある。
- service / broadcast については nested Intent preparation は共有されるが、ActivityStarter と同等の redirection block は activity-specific である可能性が高い。

<a id="結論conclusions"></a>

##### 調査上の結論

- 顧客向け分類は `OS_UPDATE_ALL_APPS`。Android 16 OS 上で nested Intent forwarding pattern がある場合、targetSdkVersion 35 のままでも影響し得る。
- targetSdkVersion 36 は適用条件ではない。compileSdkVersion 36 は `removeLaunchSecurityProtection()` を直接呼べるかどうかの条件である。
- 影響の中心は Activity launch。service / bind / broadcast については同じ enforcement を確認できないため、実機・CTS で追加検証が必要。
- 推奨対応は opt-out ではなく、nested Intent を launch する前の allowlist validation / IntentSanitizer / component・package・action・data・flags・ClipData・URI grant の検証である。

<a id="適用ゲート根拠applicability-gate-evidence"></a>

##### 適用ゲート根拠

- targetSdkVersionによる適用条件: 見つからない。
- CompatChanges.isChangeEnabled / ChangeId: `ActivityStarter` の `ENABLE_PREVENT_INTENT_REDIRECT_TAKE_ACTION = 29623414`。
- @EnabledAfter / @EnabledSince / default state: 見つからない。`@ChangeId` / `@Overridable` のみ確認。
- Build.VERSION / SDK_INT gate: enforcement path には見つからない。
- DeviceConfig / resources config: `android.security.Flags` aconfig flags を確認。`prevent_intent_redirect` は `is_fixed_read_only: true` / `is_exported: true`。
- Permission/AppOps gate: nested Intent creator の launch permission / URI permission / IntentFirewall / PermissionPolicy が再検証される。
- Manifest/property gate: opt-out manifest property は確認していない。API opt-out は `Intent#removeLaunchSecurityProtection()`。
- No gate found: targetSdkVersion gate は見つからない。
- Gate conclusion: Android 16 OS 上で、nested Intent activity launch pattern を持つ全アプリに影響し得る。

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
- AOSP checkout `frameworks-base` は clean で、`android-15.0.0_r36` / `android-16.0.0_r4` tag の存在を確認した。

以前のtargetSdkVersion:
- 35

対象targetSdkVersion:
- 36

<a id="behavior-change-文書behavior-change-source"></a>

##### Behavior Change 文書

文書:
- https://developer.android.com/about/versions/16/behavior-changes-all#intent-redirect-attacks

Page:
- Behavior changes: all apps

カテゴリ:
- Security

セクション:
- Improved security against Intent redirection attacks

Subsections:
- Opt out of Intent redirection handling
- For applications compiling against Android 16 (API level 36) SDK or higher
- For applications compiling against Android 15 (API level 35) or lower

<a id="調査日investigation-date"></a>

##### 調査日

2026-07-06

<a id="信頼度confidence"></a>

##### 信頼度

- Medium

理由:
- 公式文書は all apps 変更として明記している。
- AOSP では `Intent#removeLaunchSecurityProtection()`、nested Intent key collection、creator token、Activity launch 時の token / permission / URI grant 再検証、blocking / exception path を確認した。
- Android 15 tag にも `prevent_intent_redirect` flagged implementation と `removeLaunchSecurityProtection()` の痕跡が存在するため、Android 15 baseline は「前段実装あり」として扱う。Android 16 では公式 Behavior Change として公開され、AOSP diff では server-side collection、ClipData token verification、stats logging が強化されている。
- `startService()` / `bindService()` / broadcast では `Intent.prepareToLeaveProcess()` 呼び出しは確認したが、Activity launch と同じ creator-token enforcement path は確認できなかった。このため activity launch 以外は evidence gap とする。

### 所有者の判断

<a id="人間の判断欄human-decision"></a>


最終優先度:
- Critical / High / Medium / Low

判断（Decision）:
- Explain / Monitor / Ignore / Further investigation required

顧客説明優先度:
- TBD by human

リリース判定（Release readiness decision）:
- TBD by human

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


<a id="ソース文脈差分解釈の再確認source-context-reviewed--diff-interpretation"></a>

##### ソース文脈・差分解釈の再確認

- 各 official remote で Android 15 / 16 の最新通常リリースタグが `android-15.0.0_r36` / `android-16.0.0_r4` のままであることを確認した。
- 上表の project-level `--name-only` 比較を再実行し、既存本文の path / symbol 別 source context、gate、追加・削除・条件変更・既定値変更・差分なしの解釈を再確認した。
- タグと解決済み commit が既存調査の比較対象から変わっていないため、本文の evidence record を別タグへ機械的に置換していない。
- 実機 Observed は新規実施していない。既存の「未実施」「未確認」および不足根拠はそのまま維持した。

<a id="事実facts-1"></a>

##### 事実

- `android-15.0.0_r36` と `android-16.0.0_r4` は 2026-08-22 時点の最新通常リリースタグである。
- 上表に再検証時の working tree 状態を記録し、official remote、両タグ、解決済み commit を確認した。展開中または dirty の working tree は根拠に使用していない。
- 公式 section と AOSP evidence の比較 pair は一致している。

<a id="観察observations-1"></a>

##### 観察

- 最新タグが変わっていないため、今回の再検証で既存の source diff 解釈を変更する新しい AOSP tag evidence は生じなかった。
- report 内に残る Medium / Low confidence、OEM / Mainline / QPR 条件、未確認の module enforcement は解消したものとして扱わない。

<a id="仮説hypotheses-1"></a>

##### 仮説

- 新しい仮説は追加しない。既存本文で仮説または可能性として記載した事項は、実機・製品 build・未確認 module の evidence が得られるまで事実へ昇格しない。

<a id="結論conclusions-1"></a>

##### 調査上の結論

- 既存本文の主分類、confidence、対応候補を維持する。既存の不足根拠がある場合はその制約も維持する。
- 全件再検証の横断記録は [`android16/analysis/REVALIDATION_2026-08-22.md`](../../../analysis/REVALIDATION_2026-08-22.md) を参照する。

<a id="human-decision"></a>

##### 所有者の判断

- この再検証では最終 priority、severity、release readiness、顧客説明優先度を変更していない。
- 人間の判断は [Android 16 Decision Log](../../../decisions/DECISION_LOG.md) を正とする。

### 要約の補足記録

[関連要約](../../../summaries/all/security/improved-security-against-intent-redirection-attacks-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

<a id="対象target"></a>

#### 対象

Android 16 Behavior Change

比較元:
- android-15.0.0_r36

比較先:
- android-16.0.0_r4

Behavior Change:
- Improved security against Intent redirection attacks

公式文書:
- https://developer.android.com/about/versions/16/behavior-changes-all#intent-redirect-attacks

カテゴリ:
- Security

<a id="早見マトリクスat-a-glance-matrix"></a>

#### 早見表

| シナリオ | 影響 |
| --- | --- |
| Android 16 / targetSdkVersion 35 | nested Intent activity launch hardening の対象になり得る |
| Android 16 / targetSdkVersion 36 | targetSdkVersion 35 と同様。targetSdkVersion 36 固有ではない |
| Android 15 / targetSdkVersion 36 | 要検証。AOSP tag には flagged implementation があるが、Android 16 公式挙動とは分ける |
| compileSdkVersion 36 | `Intent#removeLaunchSecurityProtection()` を直接呼べる |
| compileSdkVersion 35 以下 | reflection fallback は可能と公式文書にあるが非推奨 |
| removeLaunchSecurityProtection() called | その Intent object の launch security protection を弱めるため要 security review |

<a id="テストマトリクスtest-matrix"></a>

#### 検証の比較表

| 端末 OS（Device OS） | targetSdkVersion | 期待挙動 |
| --- | --- | --- |
| Android 15 | 35 | Android 16 公式挙動とは分けて baseline を確認 |
| Android 16 | 35 | unsafe nested Intent Activity launch が hardening 対象になり得る |
| Android 16 | 36 | targetSdkVersion 35 と同様 |
| Android 15 | 36 | 技術的に検証可能なら比較。Android 16 OS update impact と混同しない |

追加テスト:
- nested Intent in extras / Parcelable array / Parcelable list / ClipData
- exported / non-exported / permission-protected component
- URI grant flags / ClipData URI
- `removeLaunchSecurityProtection()` called / not called
- compileSdkVersion 36 direct API / compileSdkVersion 35 reflection fallback
- malicious input blocked / legitimate flow still works

<a id="顧客向け説明explanation-for-customers"></a>

#### 顧客向け説明

この変更は targetSdkVersion 36 化だけで発生するものではなく、Android 16 OS 上で unsafe nested Intent forwarding を行う場合に影響します。外部アプリから受け取った Intent の extras に入っている Intent をそのまま `startActivity()` するような実装は、Android 16 で block / exception / abort の対象になる可能性があります。

対応は opt-out API の利用ではなく、nested Intent を launch する前に allowlist validation することが基本です。`removeLaunchSecurityProtection()` は互換性上どうしても必要な例外 flow に限定し、security review を行ってください。

<a id="根拠evidence"></a>

#### 根拠

- 公式文書: Android 16 all apps / Security / Improved security against Intent redirection attacks
- AOSP files:
  - `core/java/android/content/Intent.java`
  - `core/java/android/content/ClipData.java`
  - `core/java/android/app/ContextImpl.java`
  - `core/java/android/app/Instrumentation.java`
  - `services/core/java/com/android/server/am/ActivityManagerService.java`
  - `services/core/java/com/android/server/wm/ActivityStarter.java`
  - `core/java/android/security/responsible_apis_flags.aconfig`
  - `core/tests/coretests/src/android/content/IntentTest.java`
  - `services/tests/mockingservicestests/src/com/android/server/am/ActivityManagerServiceTest.java`
- AOSP source context:
  - `Intent#collectExtraIntentKeys()` / `checkCreatorToken()` / `removeLaunchSecurityProtection()`
  - `ActivityManagerService#addCreatorToken()`
  - `ActivityStarter` Activity launch permission / URI grant / token enforcement
- 差分解釈:
  - Android 16 diff adds server-side nested-key collection, ClipData token verification, structured stats logging.
  - targetSdkVersion 36 gate は見つからない。
  - Android 15 tag にも flagged implementation があるため baseline は要注意。
- Gate conclusion:
  - Android 16 OS 上、nested Intent Activity launch pattern を持つ全アプリに影響し得る。

#### 再検証記録（2026-08-22）

- Android 16 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](improved-security-against-intent-redirection-attacks.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
