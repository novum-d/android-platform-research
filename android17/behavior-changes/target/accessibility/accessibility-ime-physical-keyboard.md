

# 複雑な IME 物理キーボード入力のアクセシビリティ対応

## 結論と対応

Android17はCJKV IMEの変換候補選択・確定状態をaccessibility eventへ伝えるAPIを追加する。公式は標準TextViewでtarget37以上に既定有効と説明する一方、r2の確認経路はa11yTextChangeTypesApi flagのみでtarget37 gateを特定できなかった。

- 主分類: UNKNOWN_NEEDS_MORE_EVIDENCE
- 信頼度: Medium
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- IMEは候補選択状態、custom InputConnectionはイベントtype設定、serviceはgetTextChangeTypesの利用を検討する。

### 主な未確認・制約

- 公式target37条件に対応するsource gateは未特定。分類UNKNOWNとMediumを維持し、全target適用へ読み替えない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- CJKV IME、標準TextViewまたはcustom InputConnection、TYPE_VIEW_TEXT_CHANGEDを扱うaccessibility service。
- API採用機会と既定挙動変更を分ける。

### OS更新・targetSdkVersion・Compat条件

EditableInputConnection.setComposingText/commitText→TextView.setTextChangeTypes→AccessibilityEvent。a11yTextChangeTypesApi flag。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- IMEは候補選択状態、custom InputConnectionはイベントtype設定、serviceはgetTextChangeTypesの利用を検討する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-16.0.0_r4` の期待挙動: Android16r4のTextViewに今回のa11yTextChangeTypesApi/setTextChangeTypes経路は見つからない。従来のTYPE_VIEW_TEXT_CHANGED通知は存在し、新しいcomposition/selection/commit typeとは分ける。
- 比較先・旧target（36）の期待挙動: 公式の標準TextView default対象はtarget37以上だが、r2 sourceではfeature flagのみを確認。target36における自動設定の実際のdefaultを断定できず未確認。
- 比較先・新target（37）の期待挙動: 公式は標準TextViewでtarget37以上に既定有効と説明。r2はTextAttribute→EditableInputConnection→TextView→AccessibilityEventの連携を確認したが、対応target37 gateは未特定。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- 公式target37条件に対応するsource gateは未特定。分類UNKNOWNとMediumを維持し、全target適用へ読み替えない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Accessibility support of complex IME physical keyboard typing](https://developer.android.com/about/versions/17/behavior-changes-17#a11y-ime-pk)
- 検証対象の説明: CJKV IME変換状態をTextAttribute/AccessibilityEvent APIで伝え、標準TextViewはtarget37以上で既定対応と公式が説明する。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/frameworks/base` / `core/java/android/view/inputmethod/TextAttribute.java` — `Builder.setTextSuggestionSelected / isTextSuggestionSelected`。IMEが選択候補状態をInputConnectionへ渡すAPI契約。API追加と標準TextViewの既定適用target条件を分ける。
- `platform/frameworks/base` / `core/java/com/android/internal/inputmethod/EditableInputConnection.java` — `setComposingText / commitText`。IMEからTextAttributeを受け、TextViewの候補選択・commit状態へ変換する入口。a11yTextChangeTypesApi flagは確認、target37 gateはこの経路で未特定。
- `platform/frameworks/base` / `core/java/android/widget/TextView.java` — `setTextChangeTypes / sendAccessibilityEventTypeViewTextChanged`。composition/selection/commitからTYPE_VIEW_TEXT_CHANGEDへ変更typeを設定する。公式の標準TextView自動対応と対応する経路だがsourceのtarget37判定は未確認。
- `platform/frameworks/base` / `core/java/android/view/accessibility/AccessibilityEvent.java` — `setTextChangeTypes / getTextChangeTypes / TEXT_CHANGE_TYPE_*`。accessibility serviceが変更の性質を識別するイベント契約。実機でのspoken feedbackやtarget gateの証拠ではない。

### 差分解釈

Android 16側の該当pathを明示diffし、Android 17で追加または更新された条件と比較した。

比較元で確認した挙動: Android16r4のTextViewに今回のa11yTextChangeTypesApi/setTextChangeTypes経路は見つからない。従来のTYPE_VIEW_TEXT_CHANGED通知は存在し、新しいcomposition/selection/commit typeとは分ける。

Android 17 r1 → r2で再確認した点: TextAttribute.isTextSuggestionSelected等のAPIとframework event連携はr2でも維持。確認したpathにtarget37ゲートの追加はない。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「EditableInputConnection.setComposingText/commitText→TextView.setTextChangeTypes→AccessibilityEvent。a11yTextChangeTypesApi flag。」であり、分類 `UNKNOWN_NEEDS_MORE_EVIDENCE` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

公式target37条件に対応するsource gateは未特定。分類UNKNOWNとMediumを維持し、全target適用へ読み替えない。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

Android17はCJKV IMEの変換候補選択・確定状態をaccessibility eventへ伝えるAPIを追加する。公式は標準TextViewでtarget37以上に既定有効と説明する一方、r2の確認経路はa11yTextChangeTypesApi flagのみでtarget37 gateを特定できなかった。 信頼度はMedium。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 16 → Android 17
- 比較元タグ: `android-16.0.0_r4`
- 比較先タグ: `android-17.0.0_r2`
- 要約: [複雑な IME 物理キーボード入力のアクセシビリティ対応の要約](../../../summaries/target/accessibility/accessibility-ime-physical-keyboard-summary.md)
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
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/com/android/internal/inputmethod/EditableInputConnection.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/com/android/internal/inputmethod/EditableInputConnection.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/view/accessibility/AccessibilityEvent.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/view/accessibility/AccessibilityEvent.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/widget/Editor.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/widget/Editor.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/widget/TextView.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/widget/TextView.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/view/inputmethod/TextAttribute.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/view/inputmethod/TextAttribute.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/api/current.txt
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/api/current.txt
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/view/inputmethod/EditorInfo.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/view/inputmethod/EditorInfo.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/view/accessibility/flags/accessibility_flags.aconfig
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/view/accessibility/flags/accessibility_flags.aconfig
```

## 所有者の判断

最終優先度:
- 人間による判断が必要

最終影響度:
- 人間による判断が必要

リリース判断:
- 人間による判断が必要

顧客通知優先度:
- 人間による判断が必要

次に必要な人間の判断:
- 公式 targetSdkVersion 37 条件と AOSP の flag-only implementation の差分を、追加ソースまたは実機検証でどう扱うか。

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `UNKNOWN_NEEDS_MORE_EVIDENCE` → `UNKNOWN_NEEDS_MORE_EVIDENCE`。信頼度: Medium → Medium。
- 今回の差分解釈: TextAttribute.isTextSuggestionSelected等のAPIとframework event連携はr2でも維持。確認したpathにtarget37ゲートの追加はない。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

Android 17 では、CJKV IME の入力中に、変換候補の選択、composition 中の変更、commit による確定入力を AccessibilityService が識別できるようにする API と `TextView` のイベント設定処理が追加されている。

AOSP では、`AccessibilityEvent` に `TEXT_CHANGE_TYPE_IN_COMPOSITION`、`TEXT_CHANGE_TYPE_COMMITTED_BY_IME`、`TEXT_CHANGE_TYPE_CONVERSION_SUGGESTION_SELECTED_BY_IME` と `setTextChangeTypes()` / `getTextChangeTypes()` が追加されている。`TextAttribute` には `setTextSuggestionSelected()` / `isTextSuggestionSelected()` が追加され、`EditableInputConnection` が IME から受け取った `TextAttribute` を `TextView` の候補選択状態へ反映する。`TextView` は `TYPE_VIEW_TEXT_CHANGED` を送る時に composition / commit / suggestion selected の種別を設定する。

一方で、確認できた実装は `a11yTextChangeTypesApi()` flag によって制御されており、targetSdkVersion 37 の直接 gate は見つからない。公式文書の target 37 条件と AOSP 実装の対応が未解決のため、分類は `UNKNOWN_NEEDS_MORE_EVIDENCE`、信頼度は Medium とする。

- 主分類: UNKNOWN_NEEDS_MORE_EVIDENCE
- 信頼度: Medium

#### 最初に確認する対応候補

- 独自の `InputConnection` を実装した編集フィールドが存在するか確認する。

- 独自に `TYPE_VIEW_TEXT_CHANGED` を送出している箇所が存在するか確認する。

- CJKV IME、独自エディタ、AccessibilityService を提供している場合は、Android 17 環境での入力・読み上げテストを計画する。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- `a11y_text_change_types_api` flagは確認済みだが、targetSdkVersion 37の直接ゲートは未確認。公式文書の対象条件と実装の対応が未解決のため、分類は`UNKNOWN_NEEDS_MORE_EVIDENCE`。
- 2026-08-22の再検証では、実機観測を新規実施していない。

### 対象条件と影響

#### 分類スナップショット

主分類:
- UNKNOWN_NEEDS_MORE_EVIDENCE

公式文書からの初期適用条件判断:
- 公式ドキュメントでは、Android 17 および `targetSdkVersion 37` 以上を対象としたページで説明されている。
- 標準 `TextView` を使用する `targetSdkVersion 37` 以上のアプリでは、IME から candidate selection data を取得し、アクセシビリティイベントの text change type を設定する動作がデフォルトで有効になると説明されている。
- AOSP では `AccessibilityEvent` / `TextAttribute` / `TextView` / `EditableInputConnection` の実装差分を確認できた。
- ただし、確認した `frameworks-base` の該当実装には `Build.VERSION_CODES.CINNAMON_BUN`、`targetSdkVersion 37`、`CompatChanges.isChangeEnabled()` による明示的な target gate が見つからなかった。公式文書の target 37 条件と AOSP gate の対応が閉じていないため、確定分類は保留する。

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 17 に OS アップデートしただけで適用されるか | 未確定 | `TextView` 実装は `a11yTextChangeTypesApi()` flag で動作し、targetSdkVersion ゲートは見つからない。flag default / rollout の確認が必要。 |
| `targetSdkVersion 37` 以上が必要か | 公式文書上は Yes / AOSP gate は未検出 | target 37 ページに掲載されているが、該当コードに targetSdkVersion 37 分岐を確認できない。 |
| 追加の実行時条件があるか | ある | CJKV IME、`TextAttribute`、標準 `TextView` / `EditableInputConnection`、`TYPE_VIEW_TEXT_CHANGED`、AccessibilityService が関係する。 |
| Compat Change ID が関係するか | 確認できず | `@ChangeId` / `@EnabledSince(CINNAMON_BUN)` / `CompatChanges.isChangeEnabled()` は該当実装で確認できない。 |

#### 適用条件分類

適用される条件:

- [ ] Android 17 上の全アプリ（targetSdkVersion に依存しない）
- [ ] Android 17 以上で targetSdkVersion >= 37
- [ ] targetSdkVersion 37 以上かつ追加の実行時条件を満たす場合に適用
- [ ] Mainline / Google Play system update に依存
- [ ] API 追加のみであり、挙動変更ではない
- [x] 未確認 / 追加根拠が必要

必要な実行時条件:

- Androidバージョン: Android 17 (`android-17.0.0_r1`)。
- targetSdkVersion: 公式文書上は 37 以上。ただし AOSP の該当 Java 実装では targetSdkVersion 37 gate は未検出。
- 端末・形態: 物理キーボード入力や CJKV IME composition が関係するが、特定 form factor の gate は確認していない。
- 権限・API・コンポーネント条件: CJKV IME、標準 `TextView` / `EditableInputConnection`、独自 `InputConnection`、`TextAttribute`、`AccessibilityEvent.TYPE_VIEW_TEXT_CHANGED`、AccessibilityService。
- アプリ・プロセス状態の条件: IME composition、候補選択、commit を伴うテキスト入力中。

Compat framework:

- Change ID: 確認できず
- 変更名: 確認できず
- 既定状態: `android.view.accessibility.a11y_text_change_types_api` flag に依存
- テスト時の切り替え可否: aconfig flag 側の切り替えが必要。Compat ChangeId は未検出。

分類信頼度:

- Medium

分類根拠:

- `core/java/android/view/accessibility/AccessibilityEvent.java`
- `core/java/android/view/inputmethod/TextAttribute.java`
- `core/java/android/view/inputmethod/EditorInfo.java`
- `core/java/android/widget/TextView.java`
- `core/java/com/android/internal/inputmethod/EditableInputConnection.java`
- `core/java/android/view/accessibility/flags/accessibility_flags.aconfig`

#### 変更内容

AOSP で確認した変更点:
- `AccessibilityEvent` に text change type constants と `setTextChangeTypes()` / `getTextChangeTypes()` が追加された。
- `TextAttribute` に `mTextSuggestionSelected`、`isTextSuggestionSelected()`、`Builder.setTextSuggestionSelected()` が追加された。
- `EditorInfo` の input type bit に `TYPE_TEXT_FLAG_ENABLE_TEXT_SUGGESTION_SELECTED` が追加された。
- `TextView.onCreateInputConnection()` は `a11yTextChangeTypesApi()` が true の場合に `EditorInfo.TYPE_TEXT_FLAG_ENABLE_TEXT_SUGGESTION_SELECTED` を `inputType` に追加する。
- `EditableInputConnection.setComposingText(..., TextAttribute)` は `TextAttribute.isTextSuggestionSelected()` を `TextView.setSuggestionSelection()` に反映する。
- `EditableInputConnection.commitText(..., TextAttribute)` は commit 中フラグを `TextView.beginCommitText()` / `endCommitText()` で管理し、commit 後に suggestion selection を reset する。
- `TextView.sendAccessibilityEventTypeViewTextChanged()` は `a11yTextChangeTypesApi()` が true の場合、`setTextChangeTypes(event)` により composition / commit / suggestion selected を event に設定する。

##### 適用条件

###### OS アップデート時の挙動

- Android 17 にアップデートしただけで適用されるか: 未確定。
- targetSdkVersion に依存しない根拠: 確認した `TextView` / `EditableInputConnection` 実装には targetSdkVersion ゲートが見つからず、`a11yTextChangeTypesApi()` flag で制御される。
- Android 16 以前での挙動: `AccessibilityEvent` の text change type API、`TextAttribute` の suggestion selected field、`TextView` の text change type 設定処理は Android 17 tag で追加されている。

###### targetSdkVersion 37 以上での挙動

- `targetSdkVersion 37` 以上で適用されるか: 公式文書上は Yes。ただし AOSP の該当 Java path に targetSdkVersion 37 gate は未検出。
- Android 17 / targetSdkVersion 36 と Android 17 / targetSdkVersion 37 の差分: AOSP 根拠 だけでは差分を確定できない。
- opt-out / temporary override の有無: Compat ChangeId は未検出。feature flag `a11y_text_change_types_api` の状態に依存する。

###### その他の条件

- API usage: IME が `TextAttribute.Builder.setTextSuggestionSelected()` を使う、または app / framework が `AccessibilityEvent.setTextChangeTypes()` を使う。
- 標準 `TextView`: flag enabled 時、IME へ suggestion selected support を伝え、`TYPE_VIEW_TEXT_CHANGED` に text change type を設定する。
- Custom editor: 独自 `InputConnection` は `TextAttribute` を明示的に処理しない限り、標準 `TextView` と同等の情報を event に載せられない可能性がある。
- AccessibilityService: `AccessibilityEvent.getTextChangeTypes()` を読むことで、composition / commit / suggestion selected を区別できる。

#### 影響分析

##### 影響を受けるアプリ

- CJKV 言語入力を扱う IME アプリ。
- 独自の `InputConnection` を実装した編集フィールドを持つアプリ。
- 標準 `TextView` ではなく、独自の編集フィールドやカスタムテキストエディタを実装しているアプリ。
- `TYPE_VIEW_TEXT_CHANGED` イベントを明示的に送出しているアプリ。
- `TYPE_VIEW_TEXT_CHANGED` を処理し、読み上げや入力フィードバックを調整する AccessibilityService。
- targetSdkVersion 37 以上で標準 `TextView` を利用するアプリ。

##### 影響を受けにくいアプリ

- CJKV IME の変換処理や物理キーボード入力と関係しない入力フローのみを持つアプリ。
- AccessibilityService や IME ではなく、text changed 系のアクセシビリティイベントを直接扱わないアプリ。
- 標準 `TextView` に任せ、読み上げ内容の厳密な差分を検証対象にしていないアプリ。

#### 顧客影響

##### 影響度

- 人間による判断が必要

##### ビジネス影響

- ユーザー影響: CJKV 言語入力時のスクリーンリーダー読み上げ精度が向上し、変換候補の選択状態、composition 中の変更、確定入力による変更の違いがより適切に伝わる可能性がある。
- 運用影響: IME、独自エディタ、AccessibilityService を提供している場合は、Android 17 対応の一環として新 API の採用可否や読み上げ挙動の検証が必要になる。
- 開発影響: 標準 `TextView` を利用している場合は framework 側で対応されるが、独自 `InputConnection` や独自 accessibility event dispatch を持つ場合は明示的な対応が必要になる可能性がある。

#### サービス影響例

このセクションは、公式文書と AOSP 根拠から導いた「起こりうる影響例」を記録する。特定サービスで実際に発生確認した事実ではない。

<a id="例1example-1-google-docs--microsoft-word--notion-のような文書編集アプリ"></a>

##### 例1: Google Docs / Microsoft Word / Notion のような文書編集アプリ

- 具体サービス例: Google Docs、Microsoft Word、Notion、Evernote。
- 影響を受ける実装パターン: 標準 `TextView` ではなく独自 editor / custom `InputConnection` で CJKV 変換入力を扱う実装。
- 発生条件: Android 17 の TextView / InputConnection / AccessibilityEvent path で CJKV IME の text change type が伝わる一方、独自 editor が同等の event 情報を出さない場合。
- ユーザーに見える症状: TalkBack などの読み上げで、変換中・候補選択・確定入力の違いが伝わりにくい可能性。
- 技術的に起きていること: framework は `TextAttribute` / `AccessibilityEvent` の追加情報を扱うが、custom editor は明示的に対応しない限り新しい分類を伝えない。
- 推奨対応シーン: 日本語・中国語・韓国語・ベトナム語入力を独自 editor で扱う文書編集機能。
- 検証観点: TalkBack 有効時の CJKV composition、candidate selection、commit の読み上げ差分。
- 根拠: `TextAttribute`、`EditableInputConnection`、`TextView`、`AccessibilityEvent` の AOSP source context。
- Confidence（信頼度）: Medium。targetSdkVersion gate は未確認のため分類は未確定。
- 注意: 上記サービスで発生確認した事実ではない。実際の影響は custom editor 実装と accessibility event dispatch に依存する。

<a id="例2example-2-gboard--simeji--atok-と-talkback-の組み合わせ"></a>

##### 例2: Gboard / Simeji / ATOK と TalkBack の組み合わせ

- 具体サービス例: Gboard、Simeji、ATOK、Google TalkBack。
- 影響を受ける実装パターン: IME または AccessibilityService が CJKV 変換中の text change type を使って feedback を最適化する実装。
- 発生条件: Android 17 の新 API / flag-enabled path が有効で、IME / AccessibilityService が追加情報を送受信する場合。
- ユーザーに見える症状: 変換候補の選択、composition 中の変更、確定入力の読み上げがより区別される可能性。未対応の組み合わせでは期待どおり改善しない可能性。
- 技術的に起きていること: `TextAttribute` の suggestion selected field などが AccessibilityEvent に反映され、サービス側がそれを解釈できる。
- 推奨対応シーン: IME、screen reader、入力支援 SDK の Android 17 対応確認。
- 検証観点: 物理キーボード / ソフトキーボード、CJKV 各言語、標準 TextView / custom editor の組み合わせ。
- 根拠: 公式 Behavior Change statement と AOSP の TextView / InputConnection / AccessibilityEvent path。
- Confidence（信頼度）: Medium。
- 注意: 上記サービスで発生確認した事実ではない。IME と AccessibilityService のバージョン差分を個別に確認する必要がある。

### 対応と検証

#### 対応候補

<a id="必須対応must"></a>

##### 必須対応

- 独自の `InputConnection` を実装した編集フィールドが存在するか確認する。
- 独自に `TYPE_VIEW_TEXT_CHANGED` を送出している箇所が存在するか確認する。
- CJKV IME、独自エディタ、AccessibilityService を提供している場合は、Android 17 環境での入力・読み上げテストを計画する。

<a id="推奨対応recommended"></a>

##### 対応候補

- IME アプリは、composing text 設定時に `TextAttribute.Builder.setTextSuggestionSelected()` を利用できるか検討する。
- 独自の編集フィールドは、`TextAttribute.isTextSuggestionSelected()` の利用、および `AccessibilityEvent.setTextChangeTypes()` による text change type 設定を検討する。
- AccessibilityService は、`AccessibilityEvent.getTextChangeTypes()` を利用し、composition・commit・候補選択状態に応じたフィードバック戦略を検討する。
- 標準 `TextView` を利用しているアプリでも、targetSdkVersion 37 移行時には CJKV 入力とスクリーンリーダーを組み合わせた回帰テストを実施する。

#### 検証方法

##### 検証マトリクス

| 端末 OS | targetSdkVersion | flag / gate | 期待される挙動 |
| --- | --- | --- | --- |
| Android 16 | 36 | default | text change type API / TextView default handling は存在しない。 |
| Android 17 | 36 | `a11y_text_change_types_api` enabled | AOSP 実装上は TextView が text change type を設定する可能性。target gate 未確認。 |
| Android 17 | 37 | `a11y_text_change_types_api` enabled | 公式文書上の対象。標準 `TextView` では text change type が設定される。 |
| Android 17 | 37 | flag disabled | `TextAttribute` suggestion selected field と `TextView` event 設定は無効化される可能性。 |

##### 手順

- targetSdkVersion 36 / 37 のテストアプリを用意し、標準 `TextView` と独自 `InputConnection` を比較する。
- CJKV IME と物理キーボードで、composition、candidate selection、commit を行う。
- AccessibilityService または instrumentation で `TYPE_VIEW_TEXT_CHANGED` の `getTextChangeTypes()` を記録する。
- `TextAttribute.Builder.setTextSuggestionSelected(true)` を送る IME / テスト IME で `TEXT_CHANGE_TYPE_CONVERSION_SUGGESTION_SELECTED_BY_IME` が設定されるか確認する。

### 調査の根拠

#### 公式ドキュメント確認

<a id="原文statement"></a>

##### 原文

Page title:
- Behavior changes: Apps targeting Android 17 or higher

Page URL:
- https://developer.android.com/about/versions/17/behavior-changes-17

ページ種別:
- Apps targeting Android 17

Section title:
- Accessibility support of complex IME physical keyboard typing

検証対象の原文:
- CJKV language input の screen reader feedback を改善するため、新しい `AccessibilityEvent` と `TextAttribute` API が導入される。
- CJKV IME は候補選択状態を通知できる。
- 編集フィールドを持つアプリは `TYPE_VIEW_TEXT_CHANGED` event の text change type を指定できる。
- AccessibilityService は text change type を読み、composition / commit / candidate selection を区別できる。
- 標準 `TextView` を使用する targetSdkVersion 37 以上のアプリでは既定で処理されると説明されている。

##### 解釈

この変更は、IME、編集フィールド、AccessibilityService の三者にまたがるアクセシビリティ品質改善である。互換性リスクは、独自 `InputConnection` や独自 `TYPE_VIEW_TEXT_CHANGED` event を実装している場合、Android 17 の新 API と整合しない可能性がある点にある。

#### AOSP 調査

<a id="checkout-状態"></a>

##### チェックアウト状態

根拠を採用する前に確認したコマンド:

```bash
git -C frameworks-base status --short
git -C frameworks-base tag --list android-16.0.0_r4
git -C frameworks-base tag --list android-17.0.0_r1
```

結果:
- `frameworks-base` の working tree は調査時点で clean。
- `android-16.0.0_r4` tag は存在する。
- `android-17.0.0_r1` tag は存在する。

##### 関連ファイル

- `core/java/android/view/accessibility/AccessibilityEvent.java`
- `core/java/android/view/inputmethod/TextAttribute.java`
- `core/java/android/view/inputmethod/EditorInfo.java`
- `core/java/android/widget/TextView.java`
- `core/java/android/widget/Editor.java`
- `core/java/com/android/internal/inputmethod/EditableInputConnection.java`
- `core/java/android/view/accessibility/flags/accessibility_flags.aconfig`
- `core/api/current.txt`

##### 確認したソース文脈

| ファイル / シンボル | Android 16 基準挙動 | Android 17 挙動 | このコードパスを根拠にする理由 |
| --- | --- | --- | --- |
| `AccessibilityEvent.TEXT_CHANGE_TYPE_*` | text change type constants は存在しない | composition / committed by IME / conversion suggestion selected constants が追加 | AccessibilityService が変更種別を読むための API surface |
| `AccessibilityEvent.setTextChangeTypes()` / `getTextChangeTypes()` | 存在しない | `TYPE_VIEW_TEXT_CHANGED` event に text change type bitmask を設定・取得できる | 公式文書の AccessibilityEvent API 追加に対応 |
| `TextAttribute.Builder.setTextSuggestionSelected()` / `isTextSuggestionSelected()` | 存在しない | IME が候補選択中であることを editor へ伝えられる | 公式文書の candidate selection data に対応 |
| `EditorInfo.TYPE_TEXT_FLAG_ENABLE_TEXT_SUGGESTION_SELECTED` | input type bit に存在しない | IME に suggestion selected support を伝える bit として追加 | `TextView` が IME から候補選択情報を受ける前提 |
| `EditableInputConnection.setComposingText(..., TextAttribute)` | suggestion selected state を `TextView` へ反映しない | `textAttribute.isTextSuggestionSelected()` を `TextView.setSuggestionSelection()` に反映 | IME から editor への runtime path |
| `EditableInputConnection.commitText(..., TextAttribute)` | commit 中状態を accessibility event 用に保持しない | `beginCommitText()` / `endCommitText()` で commit state を管理し、suggestion selection を reset | commit と composition を区別する根拠 |
| `TextView.setTextChangeTypes()` | 存在しない | composing span、suggestion selected、commit state を見て event bitmask を設定 | 標準 `TextView` の既定処理の根拠 |
| `accessibility_flags.aconfig` | `a11y_text_change_types_api` flag なし | flag が追加され、説明は text change types を AccessibilityEvent に送る機能 | 実装 gate の根拠 |

必須記入項目:

- 入口 / 呼出元: IME -> `InputConnection.setComposingText(..., TextAttribute)` / `commitText(..., TextAttribute)` -> `EditableInputConnection` -> `TextView` state -> `sendAccessibilityEventTypeViewTextChanged()` -> `AccessibilityEvent.setTextChangeTypes()` -> AccessibilityService。
- 関連クラス・サービスの責務: `TextAttribute` は IME から editor へ候補選択情報を渡し、`TextView` は text change type を event に設定し、`AccessibilityEvent` は service が読む bitmask を保持する。
- アプリAPI・システムイベントから変更箇所への経路: CJKV IME が composition / suggestion selection / commit を行う -> `TextAttribute` 付き InputConnection call -> `TextView` が internal state を更新 -> text changed accessibility event に change type を付与する。
- 除外した無関係なコードパス: accessibility cache、window info、keyboard layout resource、controller glyph map、generic accessibility service changes は、この Behavior Change の API / TextView event path を直接説明しないため除外した。

##### 差分解釈

| 確認した差分 | 解釈 | 挙動変更との関係 | 信頼度 |
| --- | --- | --- | --- |
| `AccessibilityEvent` text change type API 追加 | API addition | AccessibilityService が composition / commit / suggestion selected を区別可能になる | High |
| `TextAttribute` suggestion selected field 追加 | API addition / data propagation | IME から editor へ候補選択状態を伝える | High |
| `EditableInputConnection` が `TextAttribute` を `TextView` 状態へ反映 | added behavior | 標準 TextView が IME data retrieval を行う根拠 | High |
| `TextView` が `TYPE_VIEW_TEXT_CHANGED` に text change type を設定 | changed default behavior when flag enabled | 標準 TextView の accessibility event 内容が変わる | High |
| `a11y_text_change_types_api` flag | feature gate | targetSdk gate ではなく flag gate として確認 | Medium |
| targetSdkVersion 37 gate 未検出 | unresolved gate mismatch | 公式 target 37 条件と AOSP 実装の対応が未解決 | Medium |

#### 事実 / 観察 / 仮説 / 結論

##### 事実

- Android 17 tag の `AccessibilityEvent` に text change type API が追加されている。
- Android 17 tag の `TextAttribute` に suggestion selected API が追加されている。
- Android 17 tag の `TextView` は `a11yTextChangeTypesApi()` が true の時、`TYPE_VIEW_TEXT_CHANGED` event に text change type を設定する。
- Android 17 tag の `EditableInputConnection` は `TextAttribute.isTextSuggestionSelected()` を `TextView` へ反映する。
- 該当ファイルの検索では、CINNAMON_BUN / targetSdkVersion 37 / compat ChangeId による gate は確認できない。

##### 観察

- AOSP 実装は公式文書の API / TextView behavior を裏付ける。
- 一方で、公式文書が述べる targetSdkVersion 37 条件は、少なくとも確認した Java path では直接表現されていない。
- flag が disabled の場合、`TextAttribute` の suggestion selected field の parcel read/write や `TextView` event 設定は動作しない。

##### 仮説

- targetSdkVersion 37 条件は API surface / SDK availability と公式 documentation policy に由来し、runtime implementation は feature flag によって制御されている可能性がある。
- または、flag default / build configuration / module boundary 側で target 37 相当の rollout が管理されている可能性がある。

##### 結論

- AOSP 根拠 は十分に更新できたが、targetSdkVersion 37 gate は確認できない。
- そのため、顧客向けの確定分類は `UNKNOWN_NEEDS_MORE_EVIDENCE` のままとする。
- 実装上の影響説明としては、「Android 17 の flag-enabled TextView / InputConnection / AccessibilityEvent path で CJKV IME 入力の text change type が AccessibilityService に伝わる」と説明できる。

##### 適用ゲート根拠

- targetSdkVersion 適用ゲート: 未検出。`TextView`、`TextAttribute`、`AccessibilityEvent`、`EditableInputConnection` の該当 path では `Build.VERSION_CODES.CINNAMON_BUN` や targetSdkVersion 37 check を確認できない。
- CompatChanges.isChangeEnabled / Change ID: 未検出。
- @EnabledAfter / @EnabledSince / default state: 該当実装では未検出。
- Build.VERSION / SDK_INT 適用ゲート: Android 17 platform API / flag として追加。
- DeviceConfig / resources config: 未確認。
- Permission/AppOps 適用ゲート: なし。
- Manifest/property 適用ゲート: なし。
- 適用ゲートの結論: `a11y_text_change_types_api` feature flag は確認。targetSdkVersion 37 gate は未確認。

### 調査情報と参照

#### 基本情報

##### 調査対象 Android バージョン

比較元:
- android-16.0.0_r4

比較先:
- android-17.0.0_r1

以前の targetSdkVersion:
- 36

対象 targetSdkVersion:
- 37

<a id="behavior-change-文書"></a>

##### 挙動変更の公式文書

文書:
- https://developer.android.com/about/versions/17/behavior-changes-17

関連文書:
- https://developer.android.com/reference/android/view/accessibility/AccessibilityEvent
- https://developer.android.com/reference/android/view/inputmethod/TextAttribute
- https://developer.android.com/reference/android/view/inputmethod/EditorInfo

セクション:
- Accessibility support of complex IME physical keyboard typing

ページ種別:
- Apps targeting Android 17 or higher

##### 調査日

2026-06-18

##### 信頼度

- Medium

<a id="one-page-summary"></a>

#### 関連要約

- [summary](../../../summaries/target/accessibility/accessibility-ime-physical-keyboard-summary.md)

### 所有者の判断

<a id="人間の判断欄"></a>


最終優先度:
- 人間による判断が必要

最終影響度:
- 人間による判断が必要

リリース判断:
- 人間による判断が必要

顧客通知優先度:
- 人間による判断が必要

次に必要な人間の判断:
- 公式 targetSdkVersion 37 条件と AOSP の flag-only implementation の差分を、追加ソースまたは実機検証でどう扱うか。

### 更新・再検証履歴

#### 再検証記録（2026-08-22）

<a id="調査日investigation-date"></a>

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

[関連要約](../../../summaries/target/accessibility/accessibility-ime-physical-keyboard-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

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
| Android 16 / targetSdkVersion 36 | 新しい text change type API / TextView default handling は存在しない。 |
| Android 17 / targetSdkVersion 36 | AOSP 実装上は flag enabled 時に TextView が text change type を設定する可能性。target gate は未確認。 |
| Android 17 / targetSdkVersion 37 | 公式文書上の対象。標準 `TextView` が IME data retrieval と text change type 設定を処理する。 |

<a id="テストマトリクス"></a>

#### 検証の比較表

| 端末 OS | targetSdkVersion | 期待挙動 |
| --- | --- | --- |
| Android 16 | 36 | baseline。text change type API はない。 |
| Android 17 | 36 | flag enabled 時に TextView event が変わるか確認。 |
| Android 17 | 37 | 公式文書上の期待どおり text change type が設定されるか確認。 |

#### 顧客向け説明

Android 17 では、CJKV 入力中のスクリーンリーダー読み上げを改善するため、IME、edit field、AccessibilityService の間で text composition、commit、候補選択の意味を伝える仕組みが追加されます。標準 `TextView` では framework 側の処理が追加されていますが、独自 editor や AccessibilityService は新 API への対応を確認してください。

#### 根拠

- 公式ドキュメント: https://developer.android.com/about/versions/17/behavior-changes-17
- AOSP ファイル:
  - `core/java/android/view/accessibility/AccessibilityEvent.java`
  - `core/java/android/view/inputmethod/TextAttribute.java`
  - `core/java/android/view/inputmethod/EditorInfo.java`
  - `core/java/android/widget/TextView.java`
  - `core/java/com/android/internal/inputmethod/EditableInputConnection.java`
  - `core/java/android/view/accessibility/flags/accessibility_flags.aconfig`
- 差分解釈: API 追加と `TextView` の event 設定処理追加は確認。targetSdkVersion 37 gate は未検出。
- 適用ゲートの結論: `a11y_text_change_types_api` feature flag は確認。`TextView` / `TextAttribute` / `AccessibilityEvent` / `EditableInputConnection` では targetSdkVersion 37 gate は未検出。

#### 再検証記録（2026-08-22）

- Android 17 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](accessibility-ime-physical-keyboard.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
