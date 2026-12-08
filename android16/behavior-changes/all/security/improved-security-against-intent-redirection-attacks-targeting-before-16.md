

# For applications compiling against Android 15 (API level 35) or lower 調査レポート

## 結論と対応

API35以下でコンパイルしてもreflectionで除外APIへアクセスする案内があるが非推奨。 条件変更・補強。creator token/opt-outはr36にもあり、r4ではserver catch-all key収集などが拡張される。Activity起動時のcreator権限/URI grant確認を再読した。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- まず nested Intent forwarding を棚卸しし、untrusted source 由来の Intent をそのまま launch しない。
- component / package / action / data / categories / flags / ClipData / URI grants を allowlist validation する。
- reflection fallback は first-party / allowlisted flow に限定し、広範な catch-all opt-out にしない。

### 主な未確認・制約

- 当初調査では、API 35 SDKの実物とAndroid 15端末でのreflection・直接呼出しの利用可否は別途確認としている。Activity以外の経路やビルド最適化を含め、回避策の成功を一律に保証しない。
- flagの製品既定値とService/Broadcastを含む全起動経路を確認したActivity経路だけでは保証できない。reflectionと外部SDK連携は未実行。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Android16実行時、compile35以下で直接参照できない場合の明示除外。 確認したActivity経路にtarget36 gateなし。preventIntentRedirectやabort/throw flag、token有効性、creator/launcher UIDが条件。compile35以下向けreflection案内はcompileSDK条件。

### OS更新・targetSdkVersion・Compat条件

確認したActivity経路にtarget36 gateなし。preventIntentRedirectやabort/throw flag、token有効性、creator/launcher UIDが条件。compile35以下向けreflection案内はcompileSDK条件。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- まず nested Intent forwarding を棚卸しし、untrusted source 由来の Intent をそのまま launch しない。
- component / package / action / data / categories / flags / ClipData / URI grants を allowlist validation する。
- reflection fallback は first-party / allowlisted flow に限定し、広範な catch-all opt-out にしない。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-15.0.0_r36` の期待挙動: Android 15 r36にもflaggedの保護除外methodとcreator token処理があるが、compileSdk35以下でそのAPIを直接参照できることまでは確認していない。この節の条件は実行時targetSdkではなく、コンパイル時のSDKからAPIを参照できるかに関する。
- 比較先・旧target（35）の期待挙動: Android16上でtargetSdkVersion 35のアプリにも、確認した起動保護経路は適用され得る。compileSdk35以下では公式はreflectionによる除外例を示すが非推奨で、reflectionの実行・将来互換性は未検証。
- 比較先・新target（36）の期待挙動: Android16上でtargetSdkVersion 36でも、SDKのコンパイル条件と実行時target条件を分ける。compileSdk36で直接APIを利用する場合も明示呼出しが必要であり、target36だけで保護を外すことはない。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- 当初調査では、API 35 SDKの実物とAndroid 15端末でのreflection・直接呼出しの利用可否は別途確認としている。Activity以外の経路やビルド最適化を含め、回避策の成功を一律に保証しない。
- flagの製品既定値とService/Broadcastを含む全起動経路を確認したActivity経路だけでは保証できない。reflectionと外部SDK連携は未実行。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [For applications compiling against Android 15 (API level 35) or lower](https://developer.android.com/about/versions/16/behavior-changes-all#targeting-before-16)
- 検証対象の説明: API35以下でコンパイルしてもreflectionで除外APIへアクセスする案内があるが非推奨。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/frameworks/base` / `core/java/android/content/Intent.java` — `removeLaunchSecurityProtection|maybeMarkAsMissingCreatorTokenInternal|collectExtraIntentKeys\(|EXTENDED_FLAG_MISSING_CREATOR_OR_INVALID_TOKEN`。nested foreign Intentのcreator token採取/検証と明示opt-out API。
- `platform/frameworks/base` / `services/core/java/com/android/server/am/ActivityManagerService.java` — `if \(!preventIntentRedirect|collectExtraIntentKeys|IntentCreatorToken`。server側token付与・検証。
- `platform/frameworks/base` / `services/core/java/com/android/server/wm/ActivityStarter.java` — `IntentCreatorToken.isValid|EXTENDED_FLAG_MISSING_CREATOR_OR_INVALID_TOKEN|logAndThrowExceptionForIntentRedirect|preventIntentRedirectAbortOrThrowException`。Activity起動時のcreator UID権限/URI grant再確認とfail/abort flag。
- `platform/frameworks/base` / `core/java/android/security/responsible_apis_flags.aconfig` — `name: "prevent_intent_redirect|name: "content_uri_permission_apis"`。個別flag定義。flag定義だけで製品既定有効を断定しない。

### 差分解釈

条件変更・補強。creator token/opt-outはr36にもあり、r4ではserver catch-all key収集などが拡張される。Activity起動時のcreator権限/URI grant確認を再読した。

比較元で確認した挙動: Android 15 r36にもflaggedの保護除外methodとcreator token処理があるが、compileSdk35以下でそのAPIを直接参照できることまでは確認していない。この節の条件は実行時targetSdkではなく、コンパイル時のSDKからAPIを参照できるかに関する。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「確認したActivity経路にtarget36 gateなし。preventIntentRedirectやabort/throw flag、token有効性、creator/launcher UIDが条件。compile35以下向けreflection案内はcompileSDK条件。」であり、分類 `OS_UPDATE_ALL_APPS` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

当初調査では、API 35 SDKの実物とAndroid 15端末でのreflection・直接呼出しの利用可否は別途確認としている。Activity以外の経路やビルド最適化を含め、回避策の成功を一律に保証しない。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

API35以下でコンパイルしてもreflectionで除外APIへアクセスする案内があるが非推奨。 条件変更・補強。creator token/opt-outはr36にもあり、r4ではserver catch-all key収集などが拡張される。Activity起動時のcreator権限/URI grant確認を再読した。 信頼度はMedium。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 15 → Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 要約: [For applications compiling against Android 15 (API level 35) or lower 調査レポートの要約](../../../summaries/all/security/improved-security-against-intent-redirection-attacks-targeting-before-16-summary.md)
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

reflection fallback 許可方針（Reflection fallback approval policy）:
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

- この subsection の主な結論は、compileSdkVersion 35 以下でも reflection で `removeLaunchSecurityProtection()` を呼べる可能性があるが、非推奨で壊れやすく、security review が必須という点である。
- 分類は親項目に合わせて `OS_UPDATE_ALL_APPS` とする。ただしこの subsection 固有の適用条件として `compileSdkVersion 35 以下`、`reflection fallback`、`explicit opt-out` を必ず併記する。
- 顧客向け説明では、Android 16 OS update による default hardening、targetSdkVersion 36 migration、compileSdkVersion 35 以下の direct API 不可、reflection fragility、opt-out による security protection removal を分離する。
- 推奨対応は reflection fallback の恒久利用ではなく、compileSdkVersion 36 への移行、nested Intent validation、必要最小限の first-party flow への限定である。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: Medium

#### 最初に確認する対応候補

- まず nested Intent forwarding を棚卸しし、untrusted source 由来の Intent をそのまま launch しない。

- component / package / action / data / categories / flags / ClipData / URI grants を allowlist validation する。

- reflection fallback は first-party / allowlisted flow に限定し、広範な catch-all opt-out にしない。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- 当初調査では、API 35 SDKの実物とAndroid 15端末でのreflection・直接呼出しの利用可否は別途確認としている。Activity以外の経路やビルド最適化を含め、回避策の成功を一律に保証しない。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- `OS_UPDATE_ALL_APPS`

追加条件（Additional conditions）:
- この subsection は Android 16 default Intent redirection hardening そのものではなく、compileSdkVersion 35 以下のアプリが `Intent#removeLaunchSecurityProtection()` を直接参照できない場合の reflection fallback guidance である。
- 実行時に意味を持つのは、Android 16 上で nested / sub-level Intent launch が default hardening 対象になり、かつアプリが対象 Intent object に reflection で `removeLaunchSecurityProtection()` を呼ぶ場合。
- `targetSdkVersion 36` は reflection fallback の実行時 gate ではない。
- `compileSdkVersion 35 以下` は直接 API 参照の可否に関係する compile-time 条件であり、runtime behavior gate ではない。

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| この subsection は default hardening そのものか | No | `Opt out` 内の compileSdkVersion 35-or-lower 向け呼び出し方法。 |
| Android 16 OS 上の all-apps 変更に関係するか | Yes / Conditional | 親項目は Android 16 all-apps Security 変更。reflection fallback は nested Intent hardening を明示的に opt out する場合のみ関係する。 |
| targetSdkVersion 36 が必要か | No | AOSP Activity launch enforcement / opt-out method に targetSdkVersion 36 gate は見つからない。 |
| compileSdkVersion 35 以下が条件か | Yes, for this subsection | 公式文書は API 35 以下で compile する場合に reflection fallback を示している。 |
| reflection は推奨か | No | 公式文書は not recommended / fragile と説明し、可能なら compile SDK 36 以上で direct API を使うよう促す。 |
| Android 15 baseline で method が存在しないか | Not conclusive | `android-15.0.0_r36` の `core/api/current.txt` にも flagged method が見える。製品 SDK / device image / flag exposure は実機検証が必要。 |

<a id="適用条件applicability"></a>

#### 適用条件

##### Android 16 / targetSdkVersion 35

- default hardening: nested Intent Activity launch pattern では適用され得る。
- compileSdkVersion 35 以下: direct API 参照ができない場合、公式文書上 reflection fallback が示される。
- reflection opt-out: method lookup / invocation が成功した場合のみ opt-out として機能する。

##### Android 16 / targetSdkVersion 36

- default hardening: targetSdkVersion 35 と同様。
- reflection opt-out: targetSdkVersion 36 固有ではない。
- compileSdkVersion 35 以下のまま targetSdkVersion 36 にする構成では、direct API ではなく reflection fallback を検討する余地があるが非推奨。

##### Android 15 / targetSdkVersion 36

- Android 16 公式挙動とは分ける。
- AOSP tag では Android 15 側にも flagged method が見えるが、実機 / SDK artifact / flag state の検証なしに reflection success は保証しない。
- Android 15 runtime で compileSdkVersion 36 direct API compiled app を実行する場合も、method resolution risk を実機で確認する。

<a id="期待挙動マトリクスexpected-behavior-matrix"></a>

#### 期待挙動の比較

| シナリオ | 期待挙動 / 調査結論 |
| --- | --- |
| Android 16 / targetSdkVersion 35 / compileSdkVersion 35 or lower / no opt-out | default hardening が残る。nested Intent Activity launch が block / exception 対象になり得る。 |
| Android 16 / targetSdkVersion 36 / compileSdkVersion 35 or lower / no opt-out | targetSdkVersion 35 と同様。 |
| Android 16 / targetSdkVersion 35 / compileSdkVersion 35 or lower / reflection opt-out | reflection 成功時のみ対象 Intent object の protection を外す。 |
| Android 16 / targetSdkVersion 36 / compileSdkVersion 35 or lower / reflection opt-out | targetSdkVersion 35 と同様。 |
| Android 16 / compileSdkVersion 36 or higher / direct API call | sibling subsection の direct API path。reflection は不要。 |
| Android 16 / compileSdkVersion 35 or lower / reflection call | 公式上は可能だが非推奨。 |
| Android 16 / reflection succeeds | `removeLaunchSecurityProtection()` method body が実行され、missing flag / creator token info が削除され得る。 |
| Android 16 / reflection fails | opt-out されない。fallback / error handling が必要。 |
| Android 16 / `NoSuchMethodException` | method 不在 / signature change として扱う。 |
| Android 16 / `InvocationTargetException` or `IllegalAccessException` | reflection failure として扱い、security-sensitive telemetry に残す。 |
| Android 15 / targetSdkVersion 36 / compileSdkVersion 35 or lower / reflection call | 技術的比較が必要。AOSP tag の symbol presence だけでは保証しない。 |
| Android 15 / targetSdkVersion 36 / compileSdkVersion 36 direct API compiled app | method resolution risk を実機確認。 |
| Android 16 / top-level Intent only | 通常は reflection opt-out 不要。 |
| Android 16 / nested Intent from trusted in-app source | allowlist validation を優先。reflection opt-out は必要最小限。 |
| Android 16 / nested Intent from untrusted external source | reflection opt-out すべきではない。 |
| Android 16 / nested Intent with explicit component | private / permission-protected component targeting を検証。 |
| Android 16 / nested Intent with implicit action | action / category / data allowlist が必要。 |
| Android 16 / nested Intent with package set | package allowlist が必要。 |
| Android 16 / nested Intent with URI grant flags | URI grant leakage risk があるため opt-out は高リスク。 |
| Android 16 / nested Intent with ClipData URI | ClipData URI も validation / grant stripping 対象。 |
| Android 16 / startActivity nested Intent | confirmed Activity launch enforcement path。 |
| Android 16 / startActivityForResult nested Intent | Activity launch path として検証対象。 |
| Android 16 / PendingIntent-based flow | PendingIntent creator semantics と nested Intent forwarding を分けて確認。 |
| Android 16 / chooser / selector Intent flow | selector / chooser 内の Intent state と opt-out scope を個別確認。 |
| Android 16 / startService / bindService nested Intent, if relevant | Activity launch と同等 enforcement は未確認。 |
| Android 16 / sendBroadcast nested Intent, if relevant | 要検証。 |
| Android 16 / app validates nested Intent before launch | 推奨対応。 |
| Android 16 / app forwards nested Intent without validation | default hardening の block / exception 対象になり得る。 |
| Android 16 / app uses reflection opt-out only for allowlisted first-party flows | 例外対応候補。ただし threat model / code review 必須。 |
| Android 16 / app broadly uses reflection opt-out for all nested Intents | 非推奨。security regression risk が高い。 |
| app migrates from reflection fallback to compileSdkVersion 36 direct API | reflection fragility は減るが opt-out risk は残る。 |
| app removes opt-out after fixing nested Intent validation | 最も望ましい長期対応。 |

<a id="影響対象affected-app-categories"></a>

#### 影響対象

- compileSdkVersion 35 以下のアプリ
- compileSdkVersion 36 へまだ更新できないアプリ
- Intent router / dispatcher Activity を持つアプリ
- deep link / app link / auth callback を中継するアプリ
- SSO / login / payment / identity verification flow を扱うアプリ
- notification / shortcut / widget から nested Intent を起動するアプリ
- third-party SDK から渡された Intent を起動するアプリ
- plugin / mini-app / dynamic feature / modular navigation を持つアプリ
- file picker / document provider / media sharing など URI grant を扱うアプリ
- enterprise / companion / device management flow で Intent forwarding を使うアプリ
- legacy code で `getParcelableExtra()` した Intent をそのまま `startActivity()` するアプリ
- reflection fallback を検討しているアプリ
- compileSdkVersion 36 へ更新して direct API へ移行すべきアプリ
- セキュリティレビューなしに reflection opt-out すると危険なアプリ

### 対応と検証

<a id="推奨対応候補recommended-action-candidates"></a>

#### 対応候補

- まず nested Intent forwarding を棚卸しし、untrusted source 由来の Intent をそのまま launch しない。
- component / package / action / data / categories / flags / ClipData / URI grants を allowlist validation する。
- reflection fallback は first-party / allowlisted flow に限定し、広範な catch-all opt-out にしない。
- reflection failure を握りつぶさず、failure type と affected flow を telemetry / log に残す。
- compileSdkVersion 36 へ移行できる場合は direct API に移行する。ただし direct API 化は security risk を解消しないため、validation fix を優先する。
- 長期的には opt-out を削除し、nested Intent validation / IntentSanitizer 相当の sanitizer で対応する。

<a id="テスト観点test-viewpoints"></a>

#### 検証観点

- Android 15 端末上の targetSdkVersion 35
- Android 16 端末上の targetSdkVersion 35
- Android 16 端末上の targetSdkVersion 36
- Android 15 端末上の targetSdkVersion 36 が検証可能な場合の比較
- compileSdkVersion 35 以下 reflection fallback
- compileSdkVersion 36 direct API build
- default hardening enabled / no opt-out
- `removeLaunchSecurityProtection()` called by reflection / not called
- reflection `getDeclaredMethod()` success / failure
- `NoSuchMethodException` / `InvocationTargetException` / `IllegalAccessException` handling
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
- reflection fallback が想定 flow だけに限定されていること
- security regression testing for Intent redirection attacks
- compileSdkVersion 36 へ移行後に direct API で同等挙動になること
- opt-out を削除して validation fix へ移行できること

<a id="evidence-gaps"></a>

#### 不足している根拠

- 現行公式 HTML で `#targeting-before-16` anchor literal は確認できなかった。該当 subsection 本文は確認済み。
- Android 15 AOSP tag の `current.txt` にも flagged method が見えるため、API 35 SDK artifact で direct reference が実際に不可か、flagged API exposure がどう扱われるかは別途 SDK 実物で確認が必要。
- Android 15 device 上で reflection / direct API compiled app がどう動くかは実機検証が必要。
- service / bind / broadcast path の enforcement は Activity launch と同等とは確認できない。
- reflection fallback を使う場合の hidden API / flagged API / verifier / optimizer 影響は app build / device image 条件で確認が必要。

### 調査の根拠

<a id="公式ドキュメント確認original-documentation"></a>

#### 公式ドキュメント確認

<a id="原文要旨statements-verified"></a>

##### 原文要旨

公式文書は、Android 15 / API 35 SDK 以下で compile しているアプリについて、以下を説明している。

- 推奨はしないが、reflection で `removeLaunchSecurityProtection()` にアクセスできる。
- reflection は将来 Android version で underlying API が変わると壊れやすく、エラーを起こしやすい。
- 可能なら compile SDK を Android 16 / API 36 以上に更新し、API を直接使うべきである。

<a id="anchor-validation"></a>

##### 公式セクションの確認

- Requested URL: `https://developer.android.com/about/versions/16/behavior-changes-all#targeting-before-16`
- 現行公式 HTML では `targeting-before-16` 文字列を確認できなかった。
- 最寄りの公式 content は `Opt out of Intent redirection handling` 配下の “For applications compiling against Android 15 (API level 35) or lower” subsection である。

<a id="documentation-drift"></a>

##### 公式本文との差分

- Original statements と現行公式本文に実質的な差分は見つからなかった。
- 差分として、requested anchor の literal id は確認できなかった点を記録する。

<a id="facts"></a>

#### 事実

- 公式文書は compileSdkVersion 35 以下のアプリについて、reflection による `removeLaunchSecurityProtection()` 呼び出しを非推奨 fallback として示している。
- Android 16 tag の `Intent#removeLaunchSecurityProtection()` は `@FlaggedApi(FLAG_PREVENT_INTENT_REDIRECT)` 付き public method として存在する。
- Android 16 実装では `removeLaunchSecurityProtection()` が `EXTENDED_FLAG_MISSING_CREATOR_OR_INVALID_TOKEN` をクリアし、`removeCreatorTokenInfo()` を呼んで creator token info を削除する。
- Android 16 `core/api/current.txt` では `removeLaunchSecurityProtection()` が `@FlaggedApi("android.security.prevent_intent_redirect")` の public method として現れる。
- Android 15 `core/api/current.txt` にも同じ flagged method が見えるため、今回の AOSP tag comparison では「Android 15 tag に method が存在しない」とは言えない。
- `ActivityStarter` には `ENABLE_PREVENT_INTENT_REDIRECT_TAKE_ACTION = 29623414` が `@ChangeId` / `@Overridable` として定義され、missing / invalid token、URI grant、start permission などの hardening path で参照される。
- `ActivityStarter` の確認範囲では targetSdkVersion 36 gate は見つからない。
- `IntentTest` は creator token info removal、nested key collection、fillIn merge を検証している。
- `ActivityManagerServiceTest` は creator token 付与、不正に差し込まれた nested Intent への missing / invalid flag 設定を検証している。

<a id="observations"></a>

#### 観察

- この subsection は `removeLaunchSecurityProtection()` の安全性を保証するものではなく、直接 API を参照できない compileSdkVersion 35 以下アプリ向けの暫定的な呼び出し方法を示すだけである。
- reflection fallback は source compatibility の回避策であり、runtime で method が存在しない場合は `NoSuchMethodException` / `MethodNotFound` 相当の failure が発生し得る。
- `getDeclaredMethod()` / `invoke()` は、method lookup failure、access failure、invocation target exception を app 側で扱う必要がある。
- broad reflection opt-out は、Android 16 Intent redirection hardening を弱めるため、security regression の原因になり得る。
- compileSdkVersion 36 へ移行して direct API を使っても、opt-out が security protection を外すこと自体は変わらない。
- service / bind / broadcast path では `prepareToLeaveProcess()` は確認したが、Activity launch と同等の creator-token enforcement は未確認である。

<a id="hypotheses"></a>

#### 仮説

- compileSdkVersion 35 以下のアプリが Android 16 実機上で reflection fallback を呼ぶ場合、method lookup は成功し、direct API と同様に対象 Intent object の creator token protection を外す可能性が高い。
- Android 15 実機では、AOSP tag 上の symbol presence だけでは reflection / direct call の成功を保証できない。製品 SDK、flag state、device image により method lookup / invocation が異なる可能性がある。
- 正当な first-party nested Intent flow で一時的に reflection opt-out が必要な場合でも、長期的には nested Intent validation を修正し、opt-out 自体を削除する方が安全である。

<a id="aosp-調査aosp-investigation"></a>

#### AOSP 調査

<a id="関連ファイルrelated-files"></a>

##### 関連ファイル

- `frameworks-base/core/java/android/content/Intent.java`
- `frameworks-base/core/api/current.txt`
- `frameworks-base/core/java/android/security/responsible_apis_flags.aconfig`
- `frameworks-base/services/core/java/com/android/server/wm/ActivityStarter.java`
- `frameworks-base/services/core/java/com/android/server/am/ActivityManagerService.java`
- `frameworks-base/core/tests/coretests/src/android/content/IntentTest.java`
- `frameworks-base/services/tests/mockingservicestests/src/com/android/server/am/ActivityManagerServiceTest.java`

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Android 15の基準動作 | Android 16の調査対象動作 | relevance |
| --- | --- | --- | --- |
| `Intent#removeLaunchSecurityProtection()` | `android-15.0.0_r36` の API surface に flagged symbol が見える。 | `@FlaggedApi(FLAG_PREVENT_INTENT_REDIRECT)`。missing flag と creator token info を削除。 | reflection fallback が呼ぶ method の実体。 |
| `core/api/current.txt` | flagged method が存在。 | flagged method が存在。 | compile SDK guidance と AOSP tag evidence の差分注意点。 |
| `Intent#maybeMarkAsMissingCreatorTokenInternal()` | foreign parcel 由来かつ trusted creator token がない場合に missing / invalid flag を付ける実装がある。 | 同様。 | opt-out 前に何が hardening 対象になるかの根拠。 |
| `Intent#writeToParcel()` / `readFromParcel()` | Intent state を parcel する。 | `mExtendedFlags` と creator token info を parcel state として扱う。 | opt-out が per Intent object/state である根拠。 |
| `ActivityStarter` | creator token / missing token check path がある。 | `ENABLE_PREVENT_INTENT_REDIRECT_TAKE_ACTION` と URI grant / permission check path を確認。 | default hardening と opt-out の意味を説明する根拠。 |
| `responsible_apis_flags.aconfig` | `prevent_intent_redirect` family が存在。 | 同様。 | opt-out API / hardening が flagged API / feature flag family に属する根拠。 |
| `IntentTest` | N/A | creator token info removal、extra key collection、fillIn merge を検証。 | Intent state behavior の test evidence。 |
| `ActivityManagerServiceTest` | N/A | creator token 付与と missing flag 設定を検証。 | nested Intent hardening の test evidence。 |

<a id="差分解釈diff-interpretation"></a>

##### 差分解釈

| 確認した差分 / 状態 | 解釈 | Behavior Change との関係 | 信頼度 |
| --- | --- | --- | --- |
| `removeLaunchSecurityProtection()` は missing / invalid token flag と creator token info を削除する | reflection で呼ぶと direct API と同じ method body が実行される。 | reflection fallback の実装根拠。 | High |
| Android 15 / Android 16 両 tag の `current.txt` に flagged method が見える | AOSP tag だけでは compileSdkVersion 35 以下で直接参照不可という公式説明を完全には説明できない。 | SDK artifact / flagged API exposure は別途確認が必要。 | Medium |
| `ActivityStarter` が missing token / creator URI grant / permission failure を扱う | opt-out しない default hardening の Activity launch path。 | reflection opt-out が何を回避し得るかの前提。 | High |
| targetSdkVersion 36 gate が見つからない | runtime hardening / opt-out は targetSdkVersion 36 固有ではない。 | `OS_UPDATE_ALL_APPS` + compile SDK condition とする根拠。 | Medium-High |
| service / bind / broadcast の同等 enforcement は未確認 | request の service / broadcast path は evidence gap。 | Activity launch を confirmed path として限定する根拠。 | Medium |

<a id="reflection-failure-model"></a>

##### リフレクション失敗時の挙動

| failure | 発生条件 | app 側の扱い |
| --- | --- | --- |
| `NoSuchMethodException` | 実行 OS / framework に method が存在しない、または name / signature が変わった場合。 | fallback し、default hardening が残る前提で user-visible failure / retry を扱う。 |
| `IllegalAccessException` | reflection access が許可されない場合。 | fallback し、broad catch で握りつぶさず telemetry に残す。 |
| `InvocationTargetException` | method body 実行中の例外が wrapper される場合。 | cause を記録し、security-sensitive flow として扱う。 |
| `NullPointerException` / invalid target | nested Intent が null など、reflection target が不正な場合。 | launch しない。validation failure として扱う。 |

##### Compat framework

| 項目 | 確認結果 |
| --- | --- |
| Change ID | `29623414` |
| Symbol | `ENABLE_PREVENT_INTENT_REDIRECT_TAKE_ACTION` |
| AOSP annotation | `@ChangeId`, `@Overridable` |
| targetSdkVersion gate | 確認範囲では見つからない |
| Default state | `@Disabled` / `@EnabledAfter` は見つからない。公式 compat framework 一覧では未確認 |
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
- https://developer.android.com/about/versions/16/behavior-changes-all#targeting-before-16

Parent section:
- Improved security against Intent redirection attacks

Grandparent section:
- Opt out of Intent redirection handling

Page:
- Behavior changes: all apps

カテゴリ:
- Security

セクション:
- For applications compiling against Android 15 (API level 35) or lower

<a id="調査日investigation-date"></a>

##### 調査日

2026-07-06

<a id="信頼度confidence"></a>

##### 信頼度

- Medium

理由:
- 公式文書の該当 subsection 本文は確認できたが、現行 HTML で `#targeting-before-16` anchor 文字列は確認できなかった。
- AOSP では `Intent#removeLaunchSecurityProtection()` の public flagged API surface、実装、Activity launch hardening path、関連 tests を確認した。
- Android 15 tag にも `removeLaunchSecurityProtection()` flagged symbol があるため、公式の「compile against Android 15 SDK or lower」説明と AOSP tag の API surface を単純に対応づけられない。
- reflection の成功 / 失敗は compile SDK ではなく、実行先 OS image に method が存在するか、API exposure / flag 状態、reflection 呼び出し例外処理に依存するため、実機検証が必要である。

### 所有者の判断

<a id="human-decision-placeholder"></a>


最終優先度:
- TBD by human

最終 severity（Final Severity）:
- TBD by human

顧客説明優先度:
- TBD by human

reflection fallback 許可方針（Reflection fallback approval policy）:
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

[関連要約](../../../summaries/all/security/improved-security-against-intent-redirection-attacks-targeting-before-16-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

<a id="対象target"></a>

#### 対象

Android 16 Behavior Change subsection

比較元:
- android-15.0.0_r36

比較先:
- android-16.0.0_r4

Parent Behavior Change:
- Improved security against Intent redirection attacks

Grandparent subsection:
- Opt out of Intent redirection handling

Subsection:
- For applications compiling against Android 15 (API level 35) or lower

公式文書:
- https://developer.android.com/about/versions/16/behavior-changes-all#targeting-before-16

カテゴリ:
- Security

<a id="anchor--documentation-note"></a>

#### 公式セクションに関する注意

- requested anchor: `#targeting-before-16`
- 現行公式 HTML では `targeting-before-16` 文字列は確認できなかった。
- 最寄りの公式内容は `Opt out of Intent redirection handling` 配下の “For applications compiling against Android 15 (API level 35) or lower” subsection。

<a id="facts--observations--hypotheses--conclusions"></a>

#### 事実・観察・仮説・調査上の結論

事実:
- Android 16 `Intent#removeLaunchSecurityProtection()` は public flagged API として存在する。
- 実装は `EXTENDED_FLAG_MISSING_CREATOR_OR_INVALID_TOKEN` と creator token info を削除する。
- Android 15 / Android 16 の両 AOSP tag の `current.txt` に flagged method が見える。

観察:
- reflection fallback は compile-time API availability の回避策であり、security risk の回避策ではない。
- opt-out は app-wide ではなく specific Intent object/state に対する操作である。

仮説:
- Android 16 実機では reflection lookup / invocation が成功すれば direct API と同等に opt-out し得る。
- Android 15 実機での挙動は SDK artifact / device image / flag state の検証が必要。

調査上の結論:
- reflection fallback は例外的・暫定的対応に限定すべき。
- 長期対応は compileSdkVersion 36 への移行と nested Intent validation、最終的には opt-out 削除である。

<a id="早見マトリクスat-a-glance-matrix"></a>

#### 早見表

| シナリオ | 期待挙動 |
| --- | --- |
| Android 16 / targetSdkVersion 35 / compileSdkVersion 35 以下 / no opt-out | default hardening が残る |
| Android 16 / targetSdkVersion 36 / compileSdkVersion 35 以下 / no opt-out | targetSdkVersion 35 と同様 |
| Android 16 / targetSdkVersion 35 / reflection opt-out | reflection 成功時のみ opt-out |
| Android 16 / targetSdkVersion 36 / reflection opt-out | targetSdkVersion 35 と同様 |
| Android 16 / compileSdkVersion 36 以上 | direct API path。reflection 不要 |
| Android 16 / reflection succeeds | missing flag / creator token info が削除され得る |
| Android 16 / reflection fails | opt-out されない。fallback 必須 |
| Android 16 / untrusted nested Intent | reflection opt-out すべきではない |
| Android 16 / allowlisted first-party nested Intent | 例外候補。security review 必須 |
| Android 15 / targetSdkVersion 36 | 実機比較が必要 |

<a id="テスト観点test-viewpoints-1"></a>

#### 検証観点

- Android 15 / targetSdkVersion 35
- Android 16 / targetSdkVersion 35
- Android 16 / targetSdkVersion 36
- Android 15 / targetSdkVersion 36
- compileSdkVersion 35 以下 reflection fallback
- compileSdkVersion 36 direct API
- `getDeclaredMethod()` success / failure
- `NoSuchMethodException` / `InvocationTargetException` / `IllegalAccessException`
- trusted / untrusted nested Intent
- URI grant flags / ClipData URI
- `startActivity()` / `startActivityForResult()`
- PendingIntent / chooser / selector
- validation before launch / forwarding without validation
- opt-out scope が想定 flow に限定されていること
- compileSdkVersion 36 移行後に同等挙動になること

#### 再検証記録（2026-08-22）

- Android 16 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](improved-security-against-intent-redirection-attacks-targeting-before-16.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
