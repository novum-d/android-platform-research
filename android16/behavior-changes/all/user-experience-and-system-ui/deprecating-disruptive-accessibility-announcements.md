

# Deprecating disruptive accessibility announcements 調査レポート

## 結論と対応

announceForAccessibility/TYPE_ANNOUNCEMENTを非推奨とし、pane title、live region、error表現への移行を案内する。 API非推奨化・推奨利用法の変更。主要View/AccessibilityEventの該当部分はr36にも同じで、r4で一律に送出禁止/例外化されたdiffはない。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- `announceForAccessibility` / `TYPE_ANNOUNCEMENT` usage を棚卸しする。
- screen / window change は `Activity#setTitle` を使う。
- pane / dialog / bottom sheet / major section change は `View#setAccessibilityPaneTitle` または Compose `paneTitle` を使う。

### 主な未確認・制約

- 当初調査ではTalkBackや他の読み上げサービスの内部挙動までは確認していない。AOSPで実行時の一律遮断は確認できておらず、「Android 16で必ず読み上げられなくなる」とは説明しない。
- TalkBack/OEM serviceの読み上げ・Compose代替APIの実表示は未実行。deprecatedを無条件no-opへ読み替えない。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Android16のアクセシビリティAPI非推奨。target36への変更だけが条件ではない。 announceForAccessibility/TYPE_ANNOUNCEMENT利用条件。target36固有のgateは確認できない。

### OS更新・targetSdkVersion・Compat条件

announceForAccessibility/TYPE_ANNOUNCEMENT利用条件。target36固有のgateは確認できない。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- `announceForAccessibility` / `TYPE_ANNOUNCEMENT` usage を棚卸しする。
- screen / window change は `Activity#setTitle` を使う。
- pane / dialog / bottom sheet / major section change は `View#setAccessibilityPaneTitle` または Compose `paneTitle` を使う。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-15.0.0_r36` の期待挙動: Android 15 r36にもannounceForAccessibility()とTYPE_ANNOUNCEMENTのflagged非推奨指定がある。Viewはaccessibility有効かつ親Viewがあればイベントを送出する処理を保持しており、非推奨という理由だけで呼出しを禁止していない。
- 比較先・旧target（35）の期待挙動: Android 16 r4／targetSdkVersion 35でもイベント送出処理は残るが、API説明はservice側が通知を無視し得ることを示す。pane title、live region、state description、error表現等へ移行する案内であり、一律の例外やno-opとは断定しない。
- 比較先・新target（36）の期待挙動: Android 16 r4／targetSdkVersion 36でも35と同じ確認済み実装。target36固有のゲートはなく、実際の読み上げはaccessibility serviceや端末に依存し、未観測。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- 当初調査ではTalkBackや他の読み上げサービスの内部挙動までは確認していない。AOSPで実行時の一律遮断は確認できておらず、「Android 16で必ず読み上げられなくなる」とは説明しない。
- TalkBack/OEM serviceの読み上げ・Compose代替APIの実表示は未実行。deprecatedを無条件no-opへ読み替えない。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Deprecating disruptive accessibility announcements](https://developer.android.com/about/versions/16/behavior-changes-all#disruptive-a11y)
- 検証対象の説明: announceForAccessibility/TYPE_ANNOUNCEMENTを非推奨とし、pane title、live region、error表現への移行を案内する。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/frameworks/base` / `core/java/android/view/View.java` — `void announceForAccessibility|FLAG_DEPRECATE_ACCESSIBILITY_ANNOUNCEMENT_APIS|@deprecated Use one`。deprecated/flaggedだがイベント送出コードは残る。
- `platform/frameworks/base` / `core/java/android/view/accessibility/AccessibilityEvent.java` — `TYPE_ANNOUNCEMENT =|FLAG_DEPRECATE_ACCESSIBILITY_ANNOUNCEMENT_APIS|may choose to ignore`。TYPE_ANNOUNCEMENT非推奨とservice側無視可能のAPI説明。

### 差分解釈

API非推奨化・推奨利用法の変更。主要View/AccessibilityEventの該当部分はr36にも同じで、r4で一律に送出禁止/例外化されたdiffはない。

比較元で確認した挙動: Android 15 r36にもannounceForAccessibility()とTYPE_ANNOUNCEMENTのflagged非推奨指定がある。Viewはaccessibility有効かつ親Viewがあればイベントを送出する処理を保持しており、非推奨という理由だけで呼出しを禁止していない。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「announceForAccessibility/TYPE_ANNOUNCEMENT利用条件。target36固有のgateは確認できない。」であり、分類 `OS_UPDATE_ALL_APPS` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

当初調査ではTalkBackや他の読み上げサービスの内部挙動までは確認していない。AOSPで実行時の一律遮断は確認できておらず、「Android 16で必ず読み上げられなくなる」とは説明しない。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

announceForAccessibility/TYPE_ANNOUNCEMENTを非推奨とし、pane title、live region、error表現への移行を案内する。 API非推奨化・推奨利用法の変更。主要View/AccessibilityEventの該当部分はr36にも同じで、r4で一律に送出禁止/例外化されたdiffはない。 信頼度はMedium。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 15 → Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 要約: [Deprecating disruptive accessibility announcements 調査レポートの要約](../../../summaries/all/user-experience-and-system-ui/deprecating-disruptive-accessibility-announcements-summary.md)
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
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- core/java/android/view/View.java
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- core/java/android/view/accessibility/AccessibilityEvent.java
```

## 所有者の判断

最終優先度:
- Critical / High / Medium / Low

判断（Decision）:
- Explain / Monitor / Ignore / Further investigation required

補足:
- 最終優先度、顧客通知要否、release readiness は repository owner が判断する。

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `OS_UPDATE_ALL_APPS` → `OS_UPDATE_ALL_APPS`。信頼度: Medium → Medium。
- 今回の差分解釈: API非推奨化・推奨利用法の変更。主要View/AccessibilityEventの該当部分はr36にも同じで、r4で一律に送出禁止/例外化されたdiffはない。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

Android 16 の all apps behavior change として、`View#announceForAccessibility()` と `AccessibilityEvent.TYPE_ANNOUNCEMENT` による disruptive accessibility announcements は deprecated pattern として明示された。これは targetSdkVersion 36 化による runtime gate ではなく、Android 16 SDK / documentation / accessibility best practice の変更として扱うのが妥当である。

AOSP `android-16.0.0_r4` では `announceForAccessibility()` は引き続き `TYPE_ANNOUNCEMENT` を生成して親 ViewParent へ送信する。`AccessibilitySecurityPolicy` でも `TYPE_ANNOUNCEMENT` は dispatch 可能な event として扱われており、Android 16 で platform がこの event を強制的に block する実装は確認できない。

顧客向けには、OS アップデートだけで即座に機能が壊れる変更ではなく、compileSdk 36 / API 36 で deprecated warning が見え、accessibility UX の観点で代替 semantics へ移行すべき項目として説明する。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: Medium

#### 最初に確認する対応候補

- `announceForAccessibility` / `TYPE_ANNOUNCEMENT` usage を棚卸しする。

- screen / window change は `Activity#setTitle` を使う。

- pane / dialog / bottom sheet / major section change は `View#setAccessibilityPaneTitle` または Compose `paneTitle` を使う。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- 当初調査ではTalkBackや他の読み上げサービスの内部挙動までは確認していない。AOSPで実行時の一律遮断は確認できておらず、「Android 16で必ず読み上げられなくなる」とは説明しない。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- `OS_UPDATE_ALL_APPS`

補足:
- 公式 all apps ページに掲載されているため `OS_UPDATE_ALL_APPS` と分類する。ただし AOSP evidence では `announceForAccessibility()` / `TYPE_ANNOUNCEMENT` の runtime dispatch を Android 16 で抑制・変換する実装差分は確認できない。本件の実質は API deprecation / SDK documentation guidance / accessibility practice migration である。

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 16 に OS アップデートしただけで runtime 挙動が変わるか | No evidence found | `View#announceForAccessibility()` は Android 16 でも `TYPE_ANNOUNCEMENT` event を生成して親へ dispatch する。`AccessibilitySecurityPolicy` も `TYPE_ANNOUNCEMENT` を常時 dispatch 可能な event として扱う。 |
| Android 16 all apps behavior として開発者対応が必要か | Conditional Yes | 公式 all apps ページは disruptive announcement pattern の deprecation と代替 API への移行を全アプリ向けに案内している。 |
| targetSdkVersion 36 以上が必要か | No | 該当 API / dispatch path に targetSdkVersion 36 gate は見つからない。 |
| compileSdk 36 で影響が見えるか | Yes | `View#announceForAccessibility()` と `AccessibilityEvent.TYPE_ANNOUNCEMENT` は API surface 上 `@Deprecated` として見えるため、compile / lint / IDE warning の対象になる。 |
| Compat Change ID が関係するか | No | 公式 compat framework changes と AOSP code path で本件の toggleable Change ID は確認できない。Aconfig flag `android.view.accessibility.deprecate_accessibility_announcement_apis` は API deprecation 表示を制御する。 |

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
- Androidバージョン: Android 16 以上の all apps guidance。
- targetSdkVersion: 条件なし。35 と 36 の期待 runtime 挙動差は確認できない。
- API usage: `View#announceForAccessibility(CharSequence)` を呼ぶ、または `AccessibilityEvent.TYPE_ANNOUNCEMENT` を直接 dispatch するアプリ。
- Practical impact: compileSdk 36 / API 36 docs / lint / IDE warning、accessibility QA、TalkBack / screen reader UX regression risk。
- Runtime enforcement: Android 16 r4 AOSP では announcement event の dispatch 抑制・変換は確認できない。

Compat framework:
- Change ID: 確認できない。
- 変更名: N/A。
- 既定状態: N/A。
- Force-enable / force-disable: N/A。

Aconfig:
- `android.view.accessibility.deprecate_accessibility_announcement_apis`
  - namespace: `accessibility`
  - description: disruptive accessibility announcements に関係する platform API の deprecation を制御する。
  - exported: true

分類信頼度:
- Medium

分類根拠:
- 公式文書ページ: `behavior-changes-all` の `Deprecating disruptive accessibility announcements`。
- AOSPのtargetSdkVersion条件: `View#announceForAccessibility()`、`AccessibilityEvent.TYPE_ANNOUNCEMENT`、framework dispatch path に targetSdkVersion 36 gate は見つからない。
- Runtime behavior: Android 16 で announcement event を抑制・変換・warning log 化する platform runtime behavior は確認できない。
- Baseline nuance: Android 15 r36 tag にも flagged deprecation annotation と代替 API documentation が存在する。

<a id="変更内容what-changed"></a>

#### 変更内容

##### 変更点

- `View#announceForAccessibility(CharSequence)` は public API surface 上 `@Deprecated` / `@FlaggedApi("android.view.accessibility.deprecate_accessibility_announcement_apis")` として表示される。
- `AccessibilityEvent.TYPE_ANNOUNCEMENT` も `@Deprecated` / `@FlaggedApi("android.view.accessibility.deprecate_accessibility_announcement_apis")` として表示される。
- `View#announceForAccessibility()` の documentation は、announcement event が semantic meaning を持たず accessibility services が ignore し得ること、代替 API を使うことを説明する。
- `AccessibilityEvent.TYPE_ANNOUNCEMENT` の documentation も、`View#announceForAccessibility()` の代替 API を参照する。
- 代替 API として、pane title、activity title、live region、state description、error semantics が documentation 上で整理されている。

<a id="適用条件applicability"></a>

##### 適用条件

<a id="os-アップデート時の挙動os-update-behavior"></a>

###### OS アップデート時の挙動

- Android 16 に OS アップデートしただけで runtime event dispatch が block される evidence はない。
- Android 16 all apps page に掲載されているため、Android 16 で実行される全アプリ向けの compatibility / UX guidance として扱う。
- 影響を受けるのは、manual announcement pattern を使うアプリ、または SDK / UI framework / hybrid framework が内部で同 pattern を使うアプリである。

<a id="targetsdkversion-36-以上での挙動targetsdkversion-36-behavior"></a>

###### targetSdkVersion 36 以上での挙動

- targetSdkVersion 36 gate は見つからない。
- Android 16 / targetSdkVersion 35 と Android 16 / targetSdkVersion 36 で、`announceForAccessibility()` の runtime dispatch path は同じ見込み。
- targetSdkVersion を 36 に上げただけで announcement dispatch が platform block されるとは判断しない。

###### API deprecation / compileSdk 36 の影響

- compileSdk 36 / API 36 docs では `announceForAccessibility()` と `TYPE_ANNOUNCEMENT` が deprecated として見える。
- Java/Kotlin compile warning、IDE inspection、lint / static analysis で usage が検出される可能性がある。
- Android 15 r36 tag にも flagged deprecation が存在するため、tag 差分だけで Android 16 で初めて annotation が追加されたとは扱わない。

<a id="runtime-behavior-change"></a>

###### 実行時の挙動変更

- `View#announceForAccessibility()` は Android 16 r4 でも `AccessibilityEvent.TYPE_ANNOUNCEMENT` を生成し、text を event に追加し、`mParent.requestSendAccessibilityEvent(this, event)` を呼ぶ。
- `AccessibilitySecurityPolicy.canDispatchAccessibilityEventLocked()` は `TYPE_ANNOUNCEMENT` を常時 dispatch 可能な event group に含める。
- Android 16 r4 AOSP では、`TYPE_ANNOUNCEMENT` を抑制・変換・warning log 化する runtime path は確認できない。

<a id="期待挙動マトリクスexpected-behavior-matrix"></a>

#### 期待挙動の比較

##### OS / targetSdkVersion 別

| シナリオ | 期待挙動 |
| --- | --- |
| Android 16 / targetSdkVersion 35 | `announceForAccessibility()` / `TYPE_ANNOUNCEMENT` は deprecated pattern。runtime block は確認できない。 |
| Android 16 / targetSdkVersion 36 | targetSdkVersion 35 と同じ runtime 期待挙動。targetSdkVersion 36 gate はない。 |
| Android 15 / targetSdkVersion 36 | Android 15 r36 tag にも flagged deprecation が存在する。Android 16 公式 all apps guidance とは分けて扱う。 |

##### 詳細シナリオ別

| シナリオ | 期待挙動 |
| --- | --- |
| Android 16 / targetSdkVersion 35 / `View#announceForAccessibility` | deprecated API。event は従来通り生成・dispatch され得る。 |
| Android 16 / targetSdkVersion 36 / `View#announceForAccessibility` | targetSdkVersion 35 と同じ。compile warning / lint 対象になり得る。 |
| Android 16 / targetSdkVersion 35 / `TYPE_ANNOUNCEMENT` dispatch | deprecated constant。framework dispatch block は確認できない。 |
| Android 16 / targetSdkVersion 36 / `TYPE_ANNOUNCEMENT` dispatch | targetSdkVersion 35 と同じ。 |
| Android 16 / `Activity#setTitle` for significant UI change | window / Activity title semantics を提供する推奨代替。 |
| Android 16 / `View#setAccessibilityPaneTitle` | pane title の追加 / 削除 / 変更で pane content change を通知する。 |
| Android 16 / Compose paneTitle semantics | Jetpack Compose semantics として推奨。AOSP platform evidence とは分ける。 |
| Android 16 / `View#setAccessibilityLiveRegion` polite | critical UI update を screen reader へ通知する代替。頻繁な更新には注意。 |
| Android 16 / `View#setAccessibilityLiveRegion` assertive | より緊急度の高い update 用。割り込みリスクがあるため sparingly に使う。 |
| Android 16 / Compose liveRegion polite / assertive | Jetpack Compose semantics として推奨。 |
| Android 16 / live region used for frequently-updating view | 過剰通知になり得る。必要なら throttling / min duration 等を検討。 |
| Android 16 / `AccessibilityEvent.CONTENT_CHANGE_TYPE_ERROR` | error state の content change type として利用。 |
| Android 16 / `AccessibilityNodeInfo#setError` | node に error text を提供する。 |
| Android 16 / `TextView#setError` | error state と accessibility event dispatch を framework widget が管理する。 |
| Android 16 / app depends on announcement ordering or interruption | accessibility service-specific behavior に依存するため移行リスクが高い。 |
| Android 16 / app uses standard widgets only | framework semantics が既にある場合は低リスク。 |
| Android 16 / app uses custom View manual announcements | 代替 semantics への移行対象。 |
| Android 16 / app uses SDK / library that calls `announceForAccessibility` | transitive usage の棚卸しが必要。 |
| Android 15 / targetSdkVersion 36 / same app behavior if technically comparable | Android 15 r36 tag にも deprecation は見える。実機 / SDK 差分を確認する。 |
| compileSdk 36 / deprecated API warning | deprecated API / constant warning が出る可能性がある。 |
| targetSdkVersion changed to 36 without code change | runtime dispatch の変化は確認できないが、compileSdk 変更時の warning と QA 対応は必要。 |

<a id="開発者影響developer-impact"></a>

#### 開発者影響

##### 影響対象

- `View#announceForAccessibility` を使うアプリ。
- `AccessibilityEvent.TYPE_ANNOUNCEMENT` を直接 dispatch するアプリ。
- custom View / custom accessibility behavior を持つアプリ。
- Jetpack Compose UI と手動 announcement を併用しているアプリ。
- screen / pane / dialog / bottom sheet / navigation changes を announcement で通知しているアプリ。
- validation error / form error を announcement で通知しているアプリ。
- loading / progress / snackbar / toast / banner / transient status を announcement で通知しているアプリ。
- accessibility announcement の順序 / 割り込み / TalkBack speech timing に依存するアプリ。
- SDK / library / cross-platform framework が announcement を内部利用するアプリ。
- accessibility QA / inclusive design 要件があるアプリ。
- platform standard widgets と semantics に移行すべきアプリ。

##### 顧客向け説明で混ぜてはいけない点

- Android 16 OS update impact: all apps guidance として disruptive announcement pattern が deprecated と明示される。
- targetSdkVersion 36 impact: runtime gate ではない。
- compileSdk 36 impact: deprecated API / constant warning が見える可能性がある。
- 実行時の挙動変更: Android 16 r4 AOSP では announcement event dispatch の抑制・変換は確認できない。
- TalkBack behavior: Android framework dispatch と TalkBack / screen reader interpretation は別レイヤーである。

##### 用途別の移行候補

| 用途 | 避ける pattern | 推奨候補 |
| --- | --- | --- |
| screen / window change | announcement text を直接読む | `Activity#setTitle(CharSequence)`、Activity label |
| pane / dialog / bottom sheet / major section change | `announceForAccessibility()` | `View#setAccessibilityPaneTitle(CharSequence)`、Compose `paneTitle` |
| critical UI update | `TYPE_ANNOUNCEMENT` | `View#setAccessibilityLiveRegion(int)`、Compose `liveRegion` |
| frequently-updating progress / loading | live region / announcement の乱用 | 更新頻度を下げる、必要なら throttle、semantic state を提供 |
| validation / form error | announcement text の直接 dispatch | `AccessibilityNodeInfo#setError(CharSequence)`、`TextView#setError(CharSequence)`、`CONTENT_CHANGE_TYPE_ERROR` |
| custom View | manual announcement | node info / state / error / pane / live region semantics を実装 |

<a id="推奨対応候補"></a>

##### 対応候補

- app / SDK / hybrid framework 内の `announceForAccessibility` と `TYPE_ANNOUNCEMENT` usage を grep / static analysis で棚卸しする。
- compileSdk 36 で deprecated warning を確認し、warning suppression ではなく用途別 semantics へ置換する。
- TalkBack だけでなく複数 assistive technologies で UX を確認する。
- custom View では `AccessibilityNodeInfo`、pane title、live region、error semantics を正しく提供する。
- standard widgets が提供する semantics を優先し、manual event dispatch を最小化する。

<a id="最終結論conclusion"></a>

#### 最終結論

`Deprecating disruptive accessibility announcements` は Android 16 all apps ページの項目として `OS_UPDATE_ALL_APPS` に分類する。ただし、AOSP `android-16.0.0_r4` で確認できる範囲では runtime enforcement ではなく、`announceForAccessibility()` / `TYPE_ANNOUNCEMENT` の deprecated API guidance として扱うべきである。

開発者は targetSdkVersion 36 化の有無ではなく、manual announcement pattern の有無を基準に影響を判断する。screen / pane changes、critical updates、errors をそれぞれ semantic API へ置き換え、TalkBack 固有の読み上げ timing 依存から脱却することが推奨される。

<a id="human-decision-placeholder"></a>

##### 所有者の判断

最終優先度:
- Critical / High / Medium / Low

判断（Decision）:
- Explain / Monitor / Ignore / Further investigation required

補足:
- 最終優先度、顧客通知要否、release readiness は repository owner が判断する。

### 対応と検証

<a id="テスト観点testing-guidance"></a>

#### テスト観点

| 観点 | 確認内容 |
| --- | --- |
| Android 15 端末上の targetSdkVersion 35 | baseline として announcement / TalkBack behavior を記録。 |
| Android 16 端末上の targetSdkVersion 35 | OS update 後に runtime block がないか、UX 差分がないか確認。 |
| Android 16 端末上の targetSdkVersion 36 | targetSdkVersion 35 と差がないか確認。 |
| Android 15 端末上の targetSdkVersion 36 | targetSdkVersion 36 だけで runtime behavior が変わらないことを比較。 |
| compileSdk 36 | deprecated API warning / lint / IDE inspection を確認。 |
| `View#announceForAccessibility` 呼び出し | event dispatch、TalkBack 読み上げ、重複読み上げを確認。 |
| `TYPE_ANNOUNCEMENT` AccessibilityEvent dispatch | custom event が service に届くか、service が ignore するか確認。 |
| TalkBack 有効時 | ordering / interruption / duplication を確認。 |
| TalkBack 以外の assistive technology | announcement 依存が機能しない場合の UX を確認。 |
| `Activity#setTitle` | screen / window title change が適切に伝わるか確認。 |
| `View#setAccessibilityPaneTitle` | pane / dialog / bottom sheet の表示・消滅・title change を確認。 |
| Compose paneTitle semantics | Compose UI で同等 semantics を確認。 |
| `setAccessibilityLiveRegion` polite / assertive | critical update の通知と過剰通知を確認。 |
| frequently updating live region | progress / timer / loading で過剰通知が起きないか確認。 |
| `AccessibilityNodeInfo#setError` | custom View error state が node info に出るか確認。 |
| `TextView#setError` | error text / content invalid / event sequence を確認。 |
| `CONTENT_CHANGE_TYPE_ERROR` | error content change event が適切に発生するか確認。 |
| custom View accessibility event sequence | announcement から semantic event への置換後の event sequence を確認。 |
| SDK / library 経由 usage | dependency 内 usage を static analysis / runtime event capture で確認。 |
| UI automation / AccessibilityService test | 受信 event type / content change type / node info を検証。 |

#### Evidence Gaps / 注意点

- TalkBack は AOSP framework とは別レイヤーであり、本調査では TalkBack の内部実装や proprietary distribution behavior までは確認していない。
- Jetpack Compose `paneTitle` / `liveRegion` は Android Developers の official documentation evidence として扱った。AOSP platform source evidence ではない。
- Android 15 r36 tag にも flagged deprecation が存在するため、Android 16 r4 tag diff だけでは deprecation annotation の初出は断定しない。
- runtime enforcement は確認できないため、customer-facing 説明では「Android 16 で必ず読み上げられなくなる」と書かない。

### 調査の根拠

<a id="公式ドキュメント確認original-documentation"></a>

#### 公式ドキュメント確認

<a id="原文statement"></a>

##### 原文

公式文書は以下を述べている。

- Android 16 は `announceForAccessibility` の利用や `TYPE_ANNOUNCEMENT` event の dispatch に代表される accessibility announcements を deprecated にする。
- これらは TalkBack と Android screen reader のユーザーに一貫しない体験を生む可能性がある。
- 代替手段は複数の Android assistive technologies にまたがる幅広いユーザー needs に適している。
- window changes など significant UI changes には `Activity.setTitle(CharSequence)` と `View#setAccessibilityPaneTitle(CharSequence)` を使う。
- Compose では `Modifier.semantics { paneTitle = "paneTitle" }` を使う。
- critical UI の変更通知には `View#setAccessibilityLiveRegion(int)` を使う。
- Compose では `Modifier.semantics { liveRegion = LiveRegionMode.[Polite|Assertive] }` を使う。
- live region は View 更新ごとに announcements を生成し得るため sparingly に使う。
- errors には `AccessibilityEvent.CONTENT_CHANGE_TYPE_ERROR`、`AccessibilityNodeInfo#setError(CharSequence)`、または `TextView#setError(CharSequence)` を使う。
- deprecated `announceForAccessibility` API reference に代替 API の詳細がある。

##### 公式本文との差分確認

調査開始時点で公式本文を再確認した。依頼に含まれる Original statements と公式本文は実質的に一致している。

<a id="解釈interpretation"></a>

##### 解釈

この項目は「screen reader に読ませたい文字列を app が直接投げる」実装から、「画面・pane・live region・error state などの意味を UI semantics として提供する」実装へ移行するための guidance である。

ただし AOSP evidence では Android 16 で `TYPE_ANNOUNCEMENT` が platform によって runtime block される挙動は確認できない。したがって、customer-facing impact は「compile / lint warning と accessibility QA / UX 改善のための移行」であり、「Android 16 へ OS アップデートしただけで announcement が必ず読まれなくなる」とは説明しない。

<a id="aosp-調査aosp-investigation"></a>

#### AOSP 調査

<a id="関連ファイルrelated-files"></a>

##### 関連ファイル

- `frameworks-base/core/java/android/view/View.java`
- `frameworks-base/core/java/android/view/accessibility/AccessibilityEvent.java`
- `frameworks-base/core/java/android/view/accessibility/AccessibilityNodeInfo.java`
- `frameworks-base/core/java/android/widget/TextView.java`
- `frameworks-base/core/java/android/app/Activity.java`
- `frameworks-base/core/java/android/view/accessibility/flags/accessibility_flags.aconfig`
- `frameworks-base/core/api/current.txt`
- `frameworks-base/core/res/res/values/attrs.xml`
- `frameworks-base/services/accessibility/java/com/android/server/accessibility/AccessibilitySecurityPolicy.java`
- `frameworks-base/services/tests/servicestests/src/com/android/server/accessibility/AccessibilitySecurityPolicyTest.java`

チェックアウトの状態確認:
- `git -C frameworks-base status --short`: clean。
- `git -C frameworks-base tag --list android-15.0.0_r36`: tag exists。
- `git -C frameworks-base tag --list android-16.0.0_r4`: tag exists。
- evidence は explicit tag (`git show android-16.0.0_r4:<path>` / `git diff android-15.0.0_r36 android-16.0.0_r4 -- <path>`) で確認した。

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Android 15 の基準挙動（baseline） | Android 16 の挙動 | このコードパスを根拠にする理由 |
| --- | --- | --- | --- |
| `View#announceForAccessibility(CharSequence)` | `@Deprecated` / `@FlaggedApi` が存在し、`TYPE_ANNOUNCEMENT` event を生成して dispatch する。 | 同じく deprecated。runtime implementation は event を生成して parent へ送る。 | deprecating announcement API の中心 API。runtime block の有無を確認する entry point。 |
| `AccessibilityEvent.TYPE_ANNOUNCEMENT` | `@Deprecated` / `@FlaggedApi` が存在する。 | 同じく deprecated。値は `1 << 14` / `16384`。 | direct event dispatch の中心 constant。 |
| `accessibility_flags.aconfig` / `deprecate_accessibility_announcement_apis` | flag は存在し exported。 | flag は存在し exported。description は disruptive announcements の platform API deprecation を制御する。 | deprecation annotation の feature flag 根拠。 |
| `current.txt` | `announceForAccessibility()` と `TYPE_ANNOUNCEMENT` は `@Deprecated @FlaggedApi` として現れる。 | 同じく `@Deprecated @FlaggedApi` として現れる。 | API surface 上の deprecation visibility の根拠。 |
| `View#setAccessibilityPaneTitle(CharSequence)` | pane title 変更時に `CONTENT_CHANGE_TYPE_PANE_*` を通知する。 | 同じ。pane title を持つ View は window-like semantics として `TYPE_WINDOW_STATE_CHANGED` を発生させる。 | significant UI / pane changes の推奨代替。 |
| `View#setAccessibilityLiveRegion(int)` | live region mode を設定し、変更時に accessibility state change を通知する。 | 同じ。live region の View では `TYPE_WINDOW_CONTENT_CHANGED` event を即時送信する。 | critical UI updates の推奨代替。 |
| `AccessibilityEvent.CONTENT_CHANGE_TYPE_ERROR` | error content change type として定義される。 | 同じ。`TYPE_WINDOW_CONTENT_CHANGED` と組み合わせる error semantics。 | validation / form error の推奨代替。 |
| `AccessibilityNodeInfo#setError(CharSequence)` | node error text を保持する。 | 同じ。AccessibilityService からは sealed node に対して変更不可。 | error semantics を node に提供する根拠。 |
| `TextView#setError(CharSequence)` | editor error を設定し、`CONTENT_CHANGE_TYPE_ERROR | CONTENT_CHANGE_TYPE_CONTENT_INVALID` を通知する。 | 同じ。`onInitializeAccessibilityNodeInfo()` で `info.setError()` と `setContentInvalid(true)` を反映する。 | standard widget による error semantics の根拠。 |
| `Activity#setTitle(CharSequence)` | activity/window title を変更し、window title と ActionBar title に反映する。 | 同じ。`onTitleChanged()` 経由で `Window#setTitle()` を呼ぶ。 | screen / window title changes の代替。 |
| `AccessibilitySecurityPolicy#canDispatchAccessibilityEventLocked()` | `TYPE_ANNOUNCEMENT` を dispatch 可能 event として扱う。 | 同じく global window state などと同じ group で true を返す。 | platform dispatch path で announcement が block されていない根拠。 |

必須記入項目（Required context）:
- 入口 / 呼出元: app code / library -> `View#announceForAccessibility()` -> `AccessibilityEvent.TYPE_ANNOUNCEMENT` -> `ViewParent#requestSendAccessibilityEvent()` -> accessibility framework dispatch。
- 関連クラス・サービスの責務: `View` は app UI から accessibility event を生成し、`AccessibilityEvent` は event type と content change type を定義し、AccessibilityManager / service 側が event を解釈する。
- アプリAPI・システムイベントから変更箇所への経路: app が API を呼ぶ場合、Android 16 でも event は生成される。deprecation は compile / doc / API annotation の問題であり、runtime enforcement ではない。
- 関連しない経路を除外した理由: accessibility service permission / virtual display / non-SDK hidden API / unrelated a11y selection API / sort direction API は本件の disruptive announcement deprecation とは別機能のため除外した。

<a id="差分解釈diff-interpretation"></a>

##### 差分解釈

| 確認した差分 | 解釈 | Behavior Change との関係 | 信頼度 |
| --- | --- | --- | --- |
| Android 16 公式 all apps page が disruptive accessibility announcements の deprecation を明記。 | Developer-facing guidance の明文化。 | 公式 Behavior Change の主根拠。 | High |
| `View#announceForAccessibility()` / `TYPE_ANNOUNCEMENT` は Android 16 API surface で deprecated。 | API deprecation。 | compileSdk 36 / API docs / IDE warning に影響する。 | High |
| Android 15 r36 tag にも同じ flagged deprecation が存在。 | Baseline nuance。 | Android 16 tag 差分だけでは新規 runtime change と言えない。 | High |
| `announceForAccessibility()` implementation は Android 16 でも `TYPE_ANNOUNCEMENT` を生成して送信。 | No runtime behavior change found。 | OS update で必ず block される変更ではない。 | High |
| `AccessibilitySecurityPolicy` は `TYPE_ANNOUNCEMENT` を dispatch 可能 event として扱う。 | No framework suppression found。 | accessibility service 側が ignore し得るという doc guidance と、framework dispatch の責務を分離する根拠。 | High |
| `setAccessibilityPaneTitle()` / live region / error semantics は既存 API として実装済み。 | Alternative APIs available。 | 推奨移行先の AOSP 実装根拠。 | High |

必須分類（Required interpretation）:
- Added behavior: Android 16 r4 AOSP 差分として announcement dispatch の追加 block は確認できない。
- Removed behavior: `TYPE_ANNOUNCEMENT` dispatch path の削除は確認できない。
- Changed condition: targetSdkVersion 36 gate は確認できない。
- Changed default: runtime default 変更は確認できない。
- Documentation/API annotation behavior: deprecated API / constant として扱われ、代替 API へ移行する guidance が中心。

<a id="facts--observations--hypotheses--conclusions"></a>

#### 事実・観察・仮説・調査上の結論

<a id="facts"></a>

##### 事実

- 公式 all apps ページは Android 16 の全アプリ向け項目として `Deprecating disruptive accessibility announcements` を掲載している。
- 公式文書は `announceForAccessibility` と `TYPE_ANNOUNCEMENT` を disruptive announcement pattern として deprecated と説明する。
- Android API reference では `AccessibilityEvent.TYPE_ANNOUNCEMENT` が API level 36 で deprecated と表示され、accessibility services may choose to ignore と説明される。
- AOSP `android-16.0.0_r4` では `View#announceForAccessibility()` が `@Deprecated` / `@FlaggedApi(FLAG_DEPRECATE_ACCESSIBILITY_ANNOUNCEMENT_APIS)` 付きで定義される。
- AOSP `android-16.0.0_r4` では `AccessibilityEvent.TYPE_ANNOUNCEMENT` が `@Deprecated` / `@FlaggedApi(Flags.FLAG_DEPRECATE_ACCESSIBILITY_ANNOUNCEMENT_APIS)` 付きで定義される。
- `View#announceForAccessibility()` は Android 16 でも `AccessibilityEvent.TYPE_ANNOUNCEMENT` を生成し、text を追加し、`mParent.requestSendAccessibilityEvent()` で dispatch する。
- `AccessibilitySecurityPolicy.canDispatchAccessibilityEventLocked()` は Android 16 でも `TYPE_ANNOUNCEMENT` を dispatch 可能 event として扱う。
- targetSdkVersion 36 gate と compat framework Change ID は確認できない。

<a id="observations"></a>

##### 観察

- Android 15 r36 tag にも `announceForAccessibility()` / `TYPE_ANNOUNCEMENT` の deprecated annotation と documentation が存在する。これは Android 16 公式文書の掲載より前に AOSP tag へ staging / flag guarded deprecation が入っていた可能性を示す。
- Android 16 の実質的な app impact は runtime breakage より、compileSdk 36 adoption、static analysis、accessibility UX review、manual announcement pattern の置換にある。
- TalkBack / screen reader が event をどう扱うかは Android framework dispatch とは別の層である。AOSP framework は event を送信し得るが、accessibility service は ignore し得る。
- Compose `paneTitle` / `liveRegion` は Jetpack Compose semantics であり、本調査では official documentation evidence として扱い、AOSP platform implementation evidence とは分ける。

<a id="hypotheses"></a>

##### 仮説

- Android 16 / API 36 SDK で deprecated warning がより一般の app developer に見えることで、実務上の migration pressure が高まる。
- TalkBack や OEM / third-party screen reader は `TYPE_ANNOUNCEMENT` の扱いを独自に変える可能性があるが、本調査の AOSP evidence だけでは service-specific behavior は確定できない。
- 将来 Android release では `TYPE_ANNOUNCEMENT` をより強く抑制する可能性があるが、Android 16 r4 AOSP ではその enforcement は確認できない。

<a id="conclusions"></a>

##### 調査上の結論

- 主分類は `OS_UPDATE_ALL_APPS`。ただし実態は runtime enforcement ではなく、全アプリ向け API deprecation / accessibility guidance として扱う。
- targetSdkVersion 36 化だけで `announceForAccessibility()` / `TYPE_ANNOUNCEMENT` の runtime behavior が変わる evidence はない。
- Android 16 / targetSdkVersion 35 と Android 16 / targetSdkVersion 36 の runtime dispatch 期待挙動は同じ。
- 顧客向けには、manual announcements を用途別 semantics へ移行する必要があると説明する。screen / pane changes には title / pane title、critical updates には live region、errors には node error / TextView error を使う。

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

以前のtargetSdkVersion:
- 35

対象targetSdkVersion:
- 36

<a id="behavior-change-文書behavior-change-source"></a>

##### Behavior Change 文書

文書:
- https://developer.android.com/about/versions/16/behavior-changes-all#disruptive-a11y

Page:
- Behavior changes: all apps

カテゴリ:
- User experience and system UI

セクション:
- Deprecating disruptive accessibility announcements

<a id="調査日investigation-date"></a>

##### 調査日

2026-07-05

<a id="信頼度confidence"></a>

##### 信頼度

- Medium

理由:
- 公式文書、API reference、AOSP public API / implementation / dispatch path を確認した。
- targetSdkVersion 36 gate と runtime blocking は見つからない。
- 一方で、`android-15.0.0_r36` の `current.txt` と source にも `@Deprecated` / `@FlaggedApi` が存在するため、Android 16 tag 差分だけで「Android 16 で初めて API annotation が追加された」とは断定しない。公式 Android 16 all apps 文書で developer-facing behavior change として明文化された項目として扱う。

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

[関連要約](../../../summaries/all/user-experience-and-system-ui/deprecating-disruptive-accessibility-announcements-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

<a id="対象target"></a>

#### 対象

Android 16 Behavior Change:
- Deprecating disruptive accessibility announcements

比較元:
- android-15.0.0_r36

比較先:
- android-16.0.0_r4

注記:

<a id="早見マトリクスat-a-glance-matrix"></a>

#### 早見表

| シナリオ | 影響 |
| --- | --- |
| Android 16 / targetSdkVersion 35 / `announceForAccessibility` | deprecated pattern。runtime dispatch は継続する見込み。 |
| Android 16 / targetSdkVersion 36 / `announceForAccessibility` | targetSdkVersion 35 と同じ。 |
| Android 16 / `TYPE_ANNOUNCEMENT` dispatch | deprecated constant。framework block は確認できない。 |
| Android 15 / targetSdkVersion 36 | Android 15 r36 tag にも flagged deprecation が見えるため、Android 16 guidance と分けて扱う。 |
| compileSdk 36 | deprecated warning / lint 対象になり得る。 |
| standard widgets only | 低リスク。framework semantics を優先。 |
| custom View manual announcements | 移行対象。semantic event / node info へ置換。 |

<a id="テスト観点test-matrix"></a>

#### 検証観点

| 観点 | 確認内容 |
| --- | --- |
| Android 15 / targetSdkVersion 35 | baseline announcement behavior。 |
| Android 16 / targetSdkVersion 35 | OS update 後の runtime / UX 差分。 |
| Android 16 / targetSdkVersion 36 | targetSdkVersion 35 と差がないか。 |
| Android 15 / targetSdkVersion 36 | targetSdkVersion 36 だけで runtime change がないか。 |
| compileSdk 36 | deprecated warning / lint / IDE inspection。 |
| `announceForAccessibility` | event dispatch、TalkBack 読み上げ、重複。 |
| `TYPE_ANNOUNCEMENT` | custom event が service に届くか。 |
| pane title | pane appear / disappear / title change event。 |
| live region | polite / assertive と過剰通知。 |
| errors | `setError` / `CONTENT_CHANGE_TYPE_ERROR` event。 |
| SDK / library | transitive usage の検出。 |

<a id="顧客向け説明explanation-for-customers"></a>

#### 顧客向け説明

この変更は targetSdkVersion 36 に上げた時だけの runtime change ではありません。Android 16 では、アプリが画面読み上げのために任意の文字列を直接 announcement として投げる pattern が deprecated と明示されます。

既存の announcement が Android 16 で直ちに block される evidence はありませんが、今後の互換性と accessibility UX のため、画面変更、pane 変更、critical update、error をそれぞれ意味のある semantics として提供する実装へ移行してください。

<a id="根拠evidence"></a>

#### 根拠

- 公式文書: https://developer.android.com/about/versions/16/behavior-changes-all#disruptive-a11y
- API reference: https://developer.android.com/reference/android/view/accessibility/AccessibilityEvent#TYPE_ANNOUNCEMENT
- Compose semantics docs: https://developer.android.com/develop/ui/compose/accessibility/semantics
- AOSP files:
  - `frameworks-base/core/java/android/view/View.java`
  - `frameworks-base/core/java/android/view/accessibility/AccessibilityEvent.java`
  - `frameworks-base/core/java/android/view/accessibility/AccessibilityNodeInfo.java`
  - `frameworks-base/core/java/android/widget/TextView.java`
  - `frameworks-base/core/java/android/app/Activity.java`
  - `frameworks-base/core/java/android/view/accessibility/flags/accessibility_flags.aconfig`
  - `frameworks-base/core/api/current.txt`
  - `frameworks-base/services/accessibility/java/com/android/server/accessibility/AccessibilitySecurityPolicy.java`
- 差分解釈:
  - runtime dispatch block は確認できない。
  - targetSdkVersion 36 gate は確認できない。
  - API deprecation / guidance が中心。

#### 再検証記録（2026-08-22）

- Android 16 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](deprecating-disruptive-accessibility-announcements.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

<a id="推奨対応recommended-actions"></a>

#### 対応候補

- `announceForAccessibility` / `TYPE_ANNOUNCEMENT` usage を棚卸しする。
- screen / window change は `Activity#setTitle` を使う。
- pane / dialog / bottom sheet / major section change は `View#setAccessibilityPaneTitle` または Compose `paneTitle` を使う。
- critical UI update は `View#setAccessibilityLiveRegion` または Compose `liveRegion` を sparingly に使う。
- error は `AccessibilityNodeInfo#setError`、`TextView#setError`、`CONTENT_CHANGE_TYPE_ERROR` を使う。
- TalkBack だけでなく他の assistive technology でも regression test する。

</details>
