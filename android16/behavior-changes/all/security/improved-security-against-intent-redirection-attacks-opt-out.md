<a id="opt-out-of-intent-redirection-handling-調査レポート"></a>

# Intentリダイレクト保護の適用除外 調査レポート

## 結論と対応

Intentの起動保護から除外するremoveLaunchSecurityProtection()があり、使用は必要最小限に限る。 条件変更・補強。creator token/opt-outはr36にもあり、r4ではserver catch-all key収集などが拡張される。Activity起動時のcreator権限/URI grant確認を再読した。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- nested Intent を launch する前に、component / package / action / data / categories / flags / extras / ClipData / URI grants を allowlist validation する。
- `IntentSanitizer` または同等の sanitizer を導入し、外部入力由来の Intent をそのまま launch しない。
- URI grant flags と ClipData URI は、必要な allowlisted flow 以外では strip する。

### 主な未確認・制約

- Activity起動と同じ強制適用がservice・bind・broadcast経路にもあるとは確認できていない。Android 15製品上のAPI利用可否と、Intentの複製・転送を経た適用除外の挙動には追加確認が残る。
- flagの製品既定値とService/Broadcastを含む全起動経路を確認したActivity経路だけでは保証できない。reflectionと外部SDK連携は未実行。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Android16上で対象Intentへ明示呼出し。compile36以上で直接API参照。 確認したActivity経路にtarget36 gateなし。preventIntentRedirectやabort/throw flag、token有効性、creator/launcher UIDが条件。compile35以下向けreflection案内はcompileSDK条件。

### OS更新・targetSdkVersion・Compat条件

確認したActivity経路にtarget36 gateなし。preventIntentRedirectやabort/throw flag、token有効性、creator/launcher UIDが条件。compile35以下向けreflection案内はcompileSDK条件。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- nested Intent を launch する前に、component / package / action / data / categories / flags / extras / ClipData / URI grants を allowlist validation する。
- `IntentSanitizer` または同等の sanitizer を導入し、外部入力由来の Intent をそのまま launch しない。
- URI grant flags と ClipData URI は、必要な allowlisted flow 以外では strip する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-15.0.0_r36` の期待挙動: Android 15 r36にもremoveLaunchSecurityProtection()のflagged準備実装があり、欠落／無効tokenを示すextended flagとcreator token情報を除去する。コードの存在はAndroid15の製品SDKで通常公開されていたことを意味しない。
- 比較先・旧target（35）の期待挙動: Android 16 r4／targetSdkVersion 35でも、利用可能なSDKで対象Intentへ明示呼出しすると当該起動保護を除外する。target35だから保護全体が対象外になるわけではなく、個々のIntentへの明示操作が条件となる。
- 比較先・新target（36）の期待挙動: Android 16 r4／targetSdkVersion 36でも35と同じ除外処理。target36化自体が除外を有効にするわけではない。保護を取り去るため、呼出しの必要性と転送先の安全性を個別に確認する。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- Activity起動と同じ強制適用がservice・bind・broadcast経路にもあるとは確認できていない。Android 15製品上のAPI利用可否と、Intentの複製・転送を経た適用除外の挙動には追加確認が残る。
- flagの製品既定値とService/Broadcastを含む全起動経路を確認したActivity経路だけでは保証できない。reflectionと外部SDK連携は未実行。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Opt out of Intent redirection handling](https://developer.android.com/about/versions/16/behavior-changes-all#opt-out)
- 検証対象の説明: Intentの起動保護から除外するremoveLaunchSecurityProtection()があり、使用は必要最小限に限る。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/frameworks/base` / `core/java/android/content/Intent.java` — `removeLaunchSecurityProtection|maybeMarkAsMissingCreatorTokenInternal|collectExtraIntentKeys\(|EXTENDED_FLAG_MISSING_CREATOR_OR_INVALID_TOKEN`。nested foreign Intentのcreator token採取/検証と明示opt-out API。
- `platform/frameworks/base` / `services/core/java/com/android/server/am/ActivityManagerService.java` — `if \(!preventIntentRedirect|collectExtraIntentKeys|IntentCreatorToken`。server側token付与・検証。
- `platform/frameworks/base` / `services/core/java/com/android/server/wm/ActivityStarter.java` — `IntentCreatorToken.isValid|EXTENDED_FLAG_MISSING_CREATOR_OR_INVALID_TOKEN|logAndThrowExceptionForIntentRedirect|preventIntentRedirectAbortOrThrowException`。Activity起動時のcreator UID権限/URI grant再確認とfail/abort flag。
- `platform/frameworks/base` / `core/java/android/security/responsible_apis_flags.aconfig` — `name: "prevent_intent_redirect|name: "content_uri_permission_apis"`。個別flag定義。flag定義だけで製品既定有効を断定しない。

### 差分解釈

条件変更・補強。creator token/opt-outはr36にもあり、r4ではserver catch-all key収集などが拡張される。Activity起動時のcreator権限/URI grant確認を再読した。

比較元で確認した挙動: Android 15 r36にもremoveLaunchSecurityProtection()のflagged準備実装があり、欠落／無効tokenを示すextended flagとcreator token情報を除去する。コードの存在はAndroid15の製品SDKで通常公開されていたことを意味しない。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「確認したActivity経路にtarget36 gateなし。preventIntentRedirectやabort/throw flag、token有効性、creator/launcher UIDが条件。compile35以下向けreflection案内はcompileSDK条件。」であり、分類 `OS_UPDATE_ALL_APPS` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

Activity起動と同じ強制適用がservice・bind・broadcast経路にもあるとは確認できていない。Android 15製品上のAPI利用可否と、Intentの複製・転送を経た適用除外の挙動には追加確認が残る。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

Intentの起動保護から除外するremoveLaunchSecurityProtection()があり、使用は必要最小限に限る。 条件変更・補強。creator token/opt-outはr36にもあり、r4ではserver catch-all key収集などが拡張される。Activity起動時のcreator権限/URI grant確認を再読した。 信頼度はMedium。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 15 → Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 要約: [Intentリダイレクト保護の適用除外 調査レポートの要約](../../../summaries/all/security/improved-security-against-intent-redirection-attacks-opt-out-summary.md)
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
- TBD by human

最終 severity（Final Severity）:
- TBD by human

顧客説明優先度:
- TBD by human

opt-out 許可方針（Opt-out approval policy）:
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

- この subsection の主な結論は、Android 16 Intent redirection hardening には opt-out API があるが、利用は例外的・限定的にすべき、という点である。
- 影響分類は親項目に合わせて `OS_UPDATE_ALL_APPS` とする。ただし opt-out path は、アプリが明示的に `removeLaunchSecurityProtection()` を呼ぶ場合だけ成立する追加条件付き behavior として扱う。
- 顧客向け説明では、Android 16 OS update による default hardening、targetSdkVersion 36 化、compileSdkVersion 36 による直接 API 利用可否、opt-out による security protection removal を分ける必要がある。
- 推奨対応は、広範な opt-out ではなく、nested Intent の origin / component / package / action / data / categories / flags / ClipData / URI grants を allowlist validation することである。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: Medium

#### 最初に確認する対応候補

- nested Intent を launch する前に、component / package / action / data / categories / flags / extras / ClipData / URI grants を allowlist validation する。

- `IntentSanitizer` または同等の sanitizer を導入し、外部入力由来の Intent をそのまま launch しない。

- URI grant flags と ClipData URI は、必要な allowlisted flow 以外では strip する。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- Activity起動と同じ強制適用がservice・bind・broadcast経路にもあるとは確認できていない。Android 15製品上のAPI利用可否と、Intentの複製・転送を経た適用除外の挙動には追加確認が残る。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- `OS_UPDATE_ALL_APPS`

追加条件（Additional conditions）:
- この subsection 自体は、Android 16 の既定 Intent redirection hardening を明示的に opt out する API / guidance である。
- 実行時に影響するのは、アプリが nested / sub-level Intent を launch し、かつ対象 Intent object に `Intent#removeLaunchSecurityProtection()` を呼ぶ、または reflection で同メソッドを呼ぶ場合。
- `targetSdkVersion 36` は opt-out API の実行時 gate ではない。`compileSdkVersion 36` は直接 API 参照の可否に関係する。

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 16 に OS アップデートしただけで default hardening は適用されるか | Yes / Conditional | 親項目は Android 16 all apps ページ掲載。AOSP Activity launch path で targetSdkVersion 36 gate は見つからない。影響は nested Intent forwarding pattern を持つ場合。 |
| opt-out は自動適用されるか | No | `Intent#removeLaunchSecurityProtection()` を対象 Intent object に明示的に呼ぶ必要がある。 |
| targetSdkVersion 36 が opt-out の条件か | No | AOSP の opt-out method / Activity launch enforcement に targetSdkVersion 36 gate は見つからない。 |
| compileSdkVersion 36 が関係するか | Yes | 公式文書は API 36 SDK 以上で `removeLaunchSecurityProtection()` を直接利用、API 35 以下で reflection fallback と説明している。 |
| opt-out は安全な推奨対応か | No / Exceptional | 公式文書は security protection の opt-out は脆弱性リスクを増やすため、絶対に必要な場合だけ使うよう注意している。 |
| Activity 以外の service / broadcast に同じ enforcement があるか | Evidence gap | `prepareToLeaveProcess()` は確認したが、`ActivityStarter` 相当の creator-token enforcement は未確認。 |

<a id="適用条件applicability"></a>

#### 適用条件

##### Android 16 / targetSdkVersion 35

- default hardening: nested Intent Activity launch pattern では適用され得る。
- opt-out: runtime 上 method が存在し、対象 Intent に呼ばれれば opt-out になり得る。
- direct compile access: compileSdkVersion 36 でなければ通常は source から直接参照できない。

##### Android 16 / targetSdkVersion 36

- default hardening: targetSdkVersion 35 と同様。
- opt-out: targetSdkVersion 36 固有ではない。
- direct compile access: compileSdkVersion 36 以上なら直接 API として呼べる。

##### Android 15 / targetSdkVersion 36

- Android 16 公式挙動と同一とは扱わない。
- 今回の AOSP tag では Android 15 側にも flagged API symbol と前段実装が見えるため、Android 15 実機 / SDK / flag state の比較検証が必要。
- Android 15 device で reflection / direct call を使う場合は、対象 device image に method が存在するか、flag 状態、hidden/flagged API exposure を確認する。

<a id="期待挙動マトリクスexpected-behavior-matrix"></a>

#### 期待挙動の比較

| シナリオ | 期待挙動 / 調査結論 |
| --- | --- |
| Android 16 / targetSdkVersion 35 / default hardening / no opt-out | nested Intent Activity launch が hardening 対象になり得る。 |
| Android 16 / targetSdkVersion 36 / default hardening / no opt-out | targetSdkVersion 35 と同様。targetSdkVersion 36 固有ではない。 |
| Android 16 / targetSdkVersion 35 / `removeLaunchSecurityProtection()` opt-out | 対象 Intent object の creator token protection を外す。security review 必須。 |
| Android 16 / targetSdkVersion 36 / `removeLaunchSecurityProtection()` opt-out | targetSdkVersion 35 と同様。 |
| Android 16 / compileSdkVersion 36 / direct API call | source から `Intent#removeLaunchSecurityProtection()` を直接呼べる。 |
| Android 16 / compileSdkVersion 35 or lower / reflection call | 公式は可能だが非推奨。fragile / future breakage risk。 |
| Android 16 / reflection succeeds | 対象 method が runtime に存在し、呼び出しが成功すれば direct API と同等に opt-out し得る。 |
| Android 16 / reflection fails | fallback 失敗。default hardening が残るか、app 側で例外処理が必要。 |
| Android 15 / targetSdkVersion 36 / direct API compiled app | 技術的比較が必要。AOSP tag には symbol があるが、Android 16 公式挙動とは分ける。 |
| Android 15 / targetSdkVersion 36 / reflection call | 技術的比較が必要。method 不在なら reflection failure。 |
| Android 16 / top-level Intent only | 通常の Intent launch なら影響軽微。 |
| Android 16 / nested Intent from trusted in-app source | default hardening にかかる可能性はある。opt-out より allowlist / first-party validation を優先。 |
| Android 16 / nested Intent from untrusted external source | opt-out すべきではない。attack risk が高い。 |
| Android 16 / nested Intent with explicit component | private / permission-protected component targeting は hardening で問題化しやすい。 |
| Android 16 / nested Intent with implicit action | action / category / data allowlist が必要。 |
| Android 16 / nested Intent with package set | package allowlist と component/exported/permission check が必要。 |
| Android 16 / nested Intent with URI grant flags | creator の URI grant 権限も問題になる。opt-out は data exposure risk を増やす。 |
| Android 16 / nested Intent with ClipData URI | ClipData URI も validation / grant stripping 対象。 |
| Android 16 / startActivity nested Intent | confirmed Activity launch enforcement path。 |
| Android 16 / startActivityForResult nested Intent | Activity launch path として同様に検証対象。 |
| Android 16 / PendingIntent-based flow | PendingIntent の creator semantics と混同せず、nested Intent forwarding があるか確認。 |
| Android 16 / chooser / selector Intent flow | selector / chooser 内の nested Intent state と validation を個別確認。 |
| Android 16 / startService / bindService nested Intent | `prepareToLeaveProcess()` は確認。Activity launch と同等 enforcement は未確認。 |
| Android 16 / sendBroadcast nested Intent | 要検証。今回の confirmed enforcement には含めない。 |
| Android 16 / app validates nested Intent before launch | 推奨対応。component / package / action / data / flags / URI grants を allowlist。 |
| Android 16 / app forwards nested Intent without validation | default hardening により block / exception / abort の対象になり得る。 |
| Android 16 / app opts out only for allowlisted first-party flows | 例外対応として許容され得るが、security review と regression test が必要。 |
| Android 16 / app broadly opts out for all nested Intents | 非推奨。Intent redirection vulnerability risk を増やす。 |

<a id="影響対象affected-app-categories"></a>

#### 影響対象

- Intent router / dispatcher Activity を持つアプリ
- deep link / app link / auth callback を中継するアプリ
- SSO / login / payment / identity verification flow を扱うアプリ
- notification / shortcut / widget から nested Intent を起動するアプリ
- third-party SDK から渡された Intent を起動するアプリ
- plugin / mini-app / dynamic feature / modular navigation を持つアプリ
- file picker / document provider / media sharing など URI grant を扱うアプリ
- enterprise / companion / device management flow で Intent forwarding を使うアプリ
- legacy code で `getParcelableExtra()` した `Intent` をそのまま `startActivity()` するアプリ
- compileSdkVersion 36 へ更新して opt-out API を直接使う可能性があるアプリ
- compileSdkVersion 35 以下で reflection fallback を検討しているアプリ
- セキュリティレビューなしに opt-out すると危険なアプリ

### 対応と検証

<a id="推奨対応候補recommended-action-candidates"></a>

#### 対応候補

- nested Intent を launch する前に、component / package / action / data / categories / flags / extras / ClipData / URI grants を allowlist validation する。
- `IntentSanitizer` または同等の sanitizer を導入し、外部入力由来の Intent をそのまま launch しない。
- URI grant flags と ClipData URI は、必要な allowlisted flow 以外では strip する。
- `removeLaunchSecurityProtection()` は、first-party 由来が確認できる互換性 flow に限定して呼ぶ。
- opt-out 呼び出し箇所には threat model、理由、対象 caller、許可 component / action、URI grant 方針を code review で残す。
- compileSdkVersion 35 以下で reflection fallback を使う場合は、method 不在 / invocation failure / future API change に対する fallback を用意する。ただし可能なら compileSdkVersion 36 へ更新して直接 API を使う。

<a id="テスト観点test-viewpoints"></a>

#### 検証観点

- Android 15 端末上の targetSdkVersion 35
- Android 16 端末上の targetSdkVersion 35
- Android 16 端末上の targetSdkVersion 36
- Android 15 端末上の targetSdkVersion 36 が検証可能な場合の比較
- compileSdkVersion 36 direct API build
- compileSdkVersion 35 以下 reflection fallback
- default hardening enabled / no opt-out
- `removeLaunchSecurityProtection()` called / not called
- nested Intent launch from trusted source
- nested Intent launch from untrusted source
- explicit component / implicit action / package set の違い
- `exported=false` component targeting attempt
- permission-protected component targeting attempt
- URI grant flags and ClipData URI access
- `startActivity()` / `startActivityForResult()` / ActivityResult
- PendingIntent / chooser / selector Intent
- service / broadcast path, if applicable
- app-side validation: component allowlist, package allowlist, action allowlist, data scheme/host validation, flag stripping, URI grant stripping
- logcat / security warning / exception / launch failure / successful launch
- user-visible regression and fallback behavior
- opt-out scope regression: opt-out が想定 flow だけに限定されていること
- security regression testing for Intent redirection attacks

<a id="evidence-gaps"></a>

#### 不足している根拠

- `android-15.0.0_r36` tag に flagged symbol があるため、Android 15 実機での default flag state、SDK stub exposure、reflection / direct call の実挙動は別途端末検証が必要。
- 公式 compat framework change list では `29623414` を確認できなかったため、ユーザー向け compat override command は未確認。
- service / bind / broadcast path の enforcement は Activity launch と同等とは確認できない。
- `removeLaunchSecurityProtection()` を呼んだ Intent が clone / parcel / fillIn / selector / chooser を経由する各パターンの最終挙動は、source 上の state propagation に基づく推定を含むため、実機 regression test が必要。

### 調査の根拠

<a id="公式ドキュメント確認original-documentation"></a>

#### 公式ドキュメント確認

<a id="原文要旨statements-verified"></a>

##### 原文要旨

公式文書は以下を説明している。

- Android 16 は launch security protections から opt out する新 API を導入する。
- default security behavior が正当な app use case と干渉する特定ケースでは opt-out が必要になる場合がある。
- opt-out は security vulnerability risk を増やすため、絶対に必要な場合に限り、security impact を評価してから使うべきである。
- Android 16 / API 36 SDK 以上で compile するアプリは `Intent#removeLaunchSecurityProtection()` を直接呼べる。
- Android 15 / API 35 SDK 以下で compile するアプリは reflection で同メソッドにアクセスできるが、推奨されない。
- reflection は将来 API が変わると壊れやすいため、可能なら compile SDK を Android 16 / API 36 以上へ更新して直接 API を使うべきである。

<a id="差分確認documentation-drift"></a>

##### 差分確認

- 2026-07-06 時点で、依頼文の Original statements と公式本文に実質的な差分は見つからなかった。
- `#opt-out` は親項目の subsection であり、独立した default behavior ではなく、Android 16 Intent redirection hardening に対する例外手段として記述されている。

<a id="facts"></a>

#### 事実

- `Intent#removeLaunchSecurityProtection()` は Android 16 tag の `frameworks-base/core/java/android/content/Intent.java` に `@FlaggedApi(FLAG_PREVENT_INTENT_REDIRECT)` 付きで存在する。
- Android 16 の `Intent#removeLaunchSecurityProtection()` は、対象 Intent object の `EXTENDED_FLAG_MISSING_CREATOR_OR_INVALID_TOKEN` をクリアし、`removeCreatorTokenInfo()` により creator token info を削除する。
- `core/api/current.txt` では `removeLaunchSecurityProtection()` が `@FlaggedApi("android.security.prevent_intent_redirect")` の public method として現れる。
- `ActivityStarter` には `ENABLE_PREVENT_INTENT_REDIRECT_TAKE_ACTION = 29623414` が `@ChangeId` / `@Overridable` として定義され、missing / invalid token、URI grant、start permission、IntentFirewall、PermissionPolicy 関連の abort / exception path で参照される。
- `ActivityStarter` の確認範囲では、`targetSdkVersion 36` を条件にする gate は見つからない。
- `Intent` の copy constructor、`cloneForCreatorToken()`、`fillIn()`、parcel read/write は、`mExtendedFlags` と `mCreatorTokenInfo` を Intent state として扱う。opt-out は app-wide 設定ではなく、対象 Intent state に対する操作である。
- `IntentTest` は extra Intent key collection、creator token info removal、fillIn 時の creator token info merge を検証している。
- `ActivityManagerServiceTest` は `addCreatorToken()`、fill-in Intent への token 付与、不正に差し込まれた Intent への `EXTENDED_FLAG_MISSING_CREATOR_OR_INVALID_TOKEN` 設定を検証している。
- `android-15.0.0_r36` の `core/api/current.txt` にも flagged `removeLaunchSecurityProtection()` symbol が見つかるため、今回の tag comparison では「Android 16 tag で初めて symbol が追加された」とは結論しない。

<a id="observations"></a>

#### 観察

- opt-out API は default hardening を無効化する互換性 escape hatch であり、通常の移行策ではない。
- opt-out は「この app 全体を Intent redirection hardening から外す」設定ではなく、launch しようとしている specific Intent object の creator token / missing token state を外す操作として実装されている。
- Android 16 の Activity launch path は、nested Intent の creator token が欠落または不正な場合、または creator 側が URI grant / activity launch 権限を満たさない場合に、SecurityException / abort / logging の対象にできる。
- compileSdkVersion 36 は、Java/Kotlin source から `removeLaunchSecurityProtection()` を直接参照できるかの条件であり、runtime で hardening が適用されるかの targetSdkVersion gate ではない。
- compileSdkVersion 35 以下の reflection fallback は、公式文書上は可能とされるが、将来 API 変更や実行 OS に method が存在しないケースで壊れやすい。
- `startService()` / `bindService()` / broadcast path でも `prepareToLeaveProcess()` は通るが、今回確認した強い enforcement は `ActivityStarter` の Activity launch path である。

<a id="hypotheses"></a>

#### 仮説

- Android 16 実機では、default hardening によって壊れる正当な first-party nested Intent flow がある場合、対象 nested Intent にだけ `removeLaunchSecurityProtection()` を呼ぶと launch が通る可能性が高い。
- Android 15 device 上で API 36 compile app が直接 method を呼ぶ場合、実際の platform SDK / runtime availability と desugaring ではなく通常の framework method resolution に依存するため、対象 OS image に method がなければ実行時エラーになり得る。今回の AOSP tag では Android 15 側にも symbol が見えるが、製品 SDK / device image での挙動は実機検証が必要である。
- service / broadcast で nested Intent forwarding を行うアプリも、将来または別 code path で hardening の影響を受ける可能性はあるが、今回の AOSP evidence だけでは Activity launch と同等とは言えない。

<a id="aosp-調査aosp-investigation"></a>

#### AOSP 調査

<a id="関連ファイルrelated-files"></a>

##### 関連ファイル

- `frameworks-base/core/java/android/content/Intent.java`
- `frameworks-base/core/api/current.txt`
- `frameworks-base/core/java/android/security/responsible_apis_flags.aconfig`
- `frameworks-base/services/core/java/com/android/server/am/ActivityManagerService.java`
- `frameworks-base/services/core/java/com/android/server/wm/ActivityStarter.java`
- `frameworks-base/services/core/java/com/android/server/wm/ActivityStartController.java`
- `frameworks-base/core/java/android/app/ContextImpl.java`
- `frameworks-base/core/java/android/app/Instrumentation.java`
- `frameworks-base/core/tests/coretests/src/android/content/IntentTest.java`
- `frameworks-base/services/tests/mockingservicestests/src/com/android/server/am/ActivityManagerServiceTest.java`

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Android 15の基準動作 | Android 16の調査対象動作 | relevance |
| --- | --- | --- | --- |
| `Intent#removeLaunchSecurityProtection()` | `android-15.0.0_r36` の API surface に flagged symbol が見える。 | `@FlaggedApi(FLAG_PREVENT_INTENT_REDIRECT)`。missing / invalid token flag を消し creator token info を削除。 | 公式 opt-out API の実装根拠。 |
| `Intent#mExtendedFlags` / `mCreatorTokenInfo` | creator token state は Intent 内部状態として扱われる。 | copy / fillIn / parcel path でも Intent state として扱われる。 | opt-out が per Intent object/state である根拠。 |
| `Intent#maybeMarkAsMissingCreatorTokenInternal()` | foreign parcel 由来かつ trusted token がない Intent を missing / invalid と扱う実装がある。 | 同様に `EXTENDED_FLAG_MISSING_CREATOR_OR_INVALID_TOKEN` を付与。 | default hardening が opt-out 前に何を検知するかの根拠。 |
| `ActivityManagerService#addCreatorToken()` | nested Intent に creator token を付与する。 | server-side collection / stats logging の強化を含む。 | top-level Intent から sub-level Intent へ creator 情報を紐づける根拠。 |
| `ActivityStarter` | missing token / creator permission / URI grant check path がある。 | `ENABLE_PREVENT_INTENT_REDIRECT_TAKE_ACTION` により abort / throw path を制御。 | Activity launch の default hardening が実際に使われる根拠。 |
| `ContextImpl#startServiceCommon()` / bind path | `prepareToLeaveProcess()` は呼ぶ。 | 同様。 | service / bind に関する evidence gap を切り分けるために確認。 |
| `IntentTest` | N/A | creator token info removal、nested key collection、fillIn merge を検証。 | opt-out が触る内部 state の test evidence。 |
| `ActivityManagerServiceTest` | N/A | nested Intent token 付与、不正差し込み Intent の missing flag を検証。 | attack pattern 検出の test evidence。 |

<a id="差分解釈diff-interpretation"></a>

##### 差分解釈

| 確認した差分 / 状態（Observed diff/state） | 解釈 | Behavior Change との関係 | 信頼度 |
| --- | --- | --- | --- |
| Android 16 `removeLaunchSecurityProtection()` は missing / invalid token flag と creator token info を外す | opt-out は default hardening の creator token protection を外す API。 | 公式 `Opt out of Intent redirection handling` の直接根拠。 | High |
| Android 16 `ActivityStarter` は missing token / creator URI grant / permission failure を abort / exception 対象にする | opt-out しない場合の default hardening。 | opt-out の意味を説明する前提。 | High |
| `ENABLE_PREVENT_INTENT_REDIRECT_TAKE_ACTION = 29623414` は `@Overridable` | compat override 可能な Change ID として実装されている。 | testing / rollback の可能性はあるが、公式 compat list には未確認。 | Medium |
| Android 15 tag にも flagged API symbol が存在 | API surface の tag diff だけでは「Android 16 で新規追加」とは言えない。 | 公式 SDK guidance と AOSP tag の前段実装を分ける必要がある。 | Medium |
| service / bind / broadcast の同等 enforcement は未確認 | Activity launch に比べて evidence が弱い。 | request の startService / bindService / sendBroadcast は要検証扱い。 | Medium |

##### Compat framework

| 項目 | 確認結果 |
| --- | --- |
| Change ID | `29623414` |
| Symbol | `ENABLE_PREVENT_INTENT_REDIRECT_TAKE_ACTION` |
| AOSP annotation | `@ChangeId`, `@Overridable` |
| targetSdkVersion gate | 確認範囲では見つからない |
| Default state | `@Disabled` / `@EnabledAfter` は見つからない。公式 compat framework 一覧には該当 ID を確認できない |
| opt-out API 自体の compat flag | `@FlaggedApi(FLAG_PREVENT_INTENT_REDIRECT)`。aconfig `prevent_intent_redirect` family と関係 |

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
- https://developer.android.com/about/versions/16/behavior-changes-all#opt-out

Parent document:
- https://developer.android.com/about/versions/16/behavior-changes-all#intent-redirect-attacks

Page:
- Behavior changes: all apps

カテゴリ:
- Security

Parent section:
- Improved security against Intent redirection attacks

セクション:
- Opt out of Intent redirection handling

Subsections:
- For applications compiling against Android 16 (API level 36) SDK or higher
- For applications compiling against Android 15 (API level 35) or lower

<a id="調査日investigation-date"></a>

##### 調査日

2026-07-06

<a id="信頼度confidence"></a>

##### 信頼度

- Medium

理由:
- 公式文書の `#opt-out` / `#targeting-16` / `#targeting-before-16` 節を 2026-07-06 に再確認し、依頼文の Original statements と実質一致することを確認した。
- AOSP では `Intent#removeLaunchSecurityProtection()` の public API surface、実装、creator token / missing token flag、Activity launch path の enforcement、関連 unit test を確認した。
- `android-15.0.0_r36` tag の `core/api/current.txt` にも flagged `removeLaunchSecurityProtection()` が存在するため、AOSP tag 間の単純な API 追加差分としては扱わない。公式 SDK / compile guidance と実機 SDK availability は別途検証対象。
- service / bind / broadcast では同じ protection が activity launch と同等に適用される根拠を確認できていない。

### 所有者の判断

<a id="human-decision-placeholder"></a>


最終優先度:
- TBD by human

最終 severity（Final Severity）:
- TBD by human

顧客説明優先度:
- TBD by human

opt-out 許可方針（Opt-out approval policy）:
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

<a id="human-decision"></a>

##### 所有者の判断

- この再検証では最終 priority、severity、release readiness、顧客説明優先度を変更していない。
- 人間の判断は [Android 16 Decision Log](../../../decisions/DECISION_LOG.md) を正とする。

### 要約の補足記録

[関連要約](../../../summaries/all/security/improved-security-against-intent-redirection-attacks-opt-out-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

<a id="対象target"></a>

#### 対象

Android 16 Behavior Change

比較元:
- android-15.0.0_r36

比較先:
- android-16.0.0_r4

Parent Behavior Change:
- Improved security against Intent redirection attacks

Subsection:
- Opt out of Intent redirection handling

公式文書:
- https://developer.android.com/about/versions/16/behavior-changes-all#opt-out

カテゴリ:
- Security

<a id="早見マトリクスat-a-glance-matrix"></a>

#### 早見表

| シナリオ | 期待挙動 |
| --- | --- |
| Android 16 / targetSdkVersion 35 / no opt-out | nested Intent Activity launch が default hardening 対象になり得る |
| Android 16 / targetSdkVersion 36 / no opt-out | targetSdkVersion 35 と同様 |
| Android 16 / `removeLaunchSecurityProtection()` called | 対象 Intent object の creator token protection を外す |
| Android 16 / compileSdkVersion 36 | direct API call が可能 |
| Android 16 / compileSdkVersion 35 以下 | reflection fallback は可能とされるが非推奨 |
| Android 15 / targetSdkVersion 36 | 要検証。AOSP tag には flagged symbol があるが、Android 16 公式挙動とは分ける |
| nested Intent from untrusted external source | opt-out すべきではない |
| allowlisted first-party nested Intent | 例外的 opt-out 候補。ただし security review 必須 |
| startActivity nested Intent | confirmed Activity launch enforcement path |
| startService / bindService / sendBroadcast nested Intent | Activity と同等 enforcement は未確認 |

<a id="facts--observations--hypotheses--conclusions"></a>

#### 事実・観察・仮説・調査上の結論

事実:
- `Intent#removeLaunchSecurityProtection()` は Android 16 AOSP に public flagged API として存在する。
- 実装は missing / invalid creator token flag と creator token info を削除する。
- `ActivityStarter` には Change ID `29623414` の hardening action path がある。

観察:
- opt-out は app-wide ではなく specific Intent object/state に対する操作である。
- compileSdkVersion 36 は直接 API 参照の条件で、targetSdkVersion 36 gate ではない。

仮説:
- Android 15 実機での direct / reflection call は device image と flag state に依存するため実機確認が必要。
- service / broadcast での同等 enforcement は追加調査が必要。

調査上の結論:
- opt-out は例外的な互換性回避策であり、通常の修正方針ではない。
- broad opt-out は Intent redirection vulnerability risk を増やす。

<a id="テスト観点test-viewpoints-1"></a>

#### 検証観点

- Android 15 / targetSdkVersion 35
- Android 16 / targetSdkVersion 35
- Android 16 / targetSdkVersion 36
- Android 15 / targetSdkVersion 36 が検証可能な場合
- compileSdkVersion 36 direct API
- compileSdkVersion 35 以下 reflection fallback
- trusted / untrusted nested Intent
- explicit component / implicit action / package set
- `exported=false` / permission-protected component targeting
- URI grant flags / ClipData URI
- opt-out called / not called
- validation before launch / forwarding without validation
- logcat / exception / launch failure / user-visible fallback

#### 再検証記録（2026-08-22）

- Android 16 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](improved-security-against-intent-redirection-attacks-opt-out.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
