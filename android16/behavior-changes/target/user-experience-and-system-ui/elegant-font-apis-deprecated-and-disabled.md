<a id="elegant-font-apis-deprecated-and-disabled-調査レポート"></a>

<a id="elegant-font-api-deprecated-and-disabled-調査レポート"></a>

# Elegant font APIの非推奨化と無効化 - 調査レポート

## 結論と対応

target36でelegantTextHeight属性は無視され、制御対象UI fontは廃止される。 主要gate/false override抑止はr36にも同じで、r4での新規追加とは断定しない。API非推奨とcompact font metricsへ戻せなくなる条件を分ける。

- 主分類: TARGET_SDK_36_CONDITIONAL
- 信頼度: Medium
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- `android:elegantTextHeight="false"`、`setElegantTextHeight(false)`、`Paint#setElegantTextHeight(false)` の利用箇所を棚卸しする。
- false 指定を layout 調整目的で使っている場合、固定高さ container、line spacing、padding、baseline alignment を見直す。
- Arabic、Lao、Myanmar、Tamil、Gujarati、Kannada、Malayalam、Odia、Telugu、Thai で visual regression を実施する。

### 主な未確認・制約

- Android 15にも同じ主要ゲートがあるため、targetSdkVersion 36アプリの実行可否と既定適用は端末・SDK条件の追加確認が必要である。Composeのみの画面を含む実表示の差は、原調査のplatform根拠だけで確定しない。
- Android15/target36製品実行・font/module/flagとCompose実表示は未検証。全字体が常時置換される保証ではない。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Android16上/target36以上、対象言語のTextView等で属性使用。 349519475は@EnabledSince(36)、deprecateElegantTextHeightApi flag有効かつfalse指定時にreturn。279646685はtarget35で既定metrics変更を制御する別gate。

### OS更新・targetSdkVersion・Compat条件

349519475は@EnabledSince(36)、deprecateElegantTextHeightApi flag有効かつfalse指定時にreturn。279646685はtarget35で既定metrics変更を制御する別gate。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- `android:elegantTextHeight="false"`、`setElegantTextHeight(false)`、`Paint#setElegantTextHeight(false)` の利用箇所を棚卸しする。
- false 指定を layout 調整目的で使っている場合、固定高さ container、line spacing、padding、baseline alignment を見直す。
- Arabic、Lao、Myanmar、Tamil、Gujarati、Kannada、Malayalam、Odia、Telugu、Thai で visual regression を実施する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-15.0.0_r36` の期待挙動: Android15 r36にも279646685のtarget35既定metrics変更と349519475のtarget36強制ゲートがある。後者とdeprecateElegantTextHeightApiフラグが有効ならsetElegantTextHeight(false)を反映しない。主要実装はr4と同じで、Android15製品での実効フラグは未確認。
- 比較先・旧target（35）の期待挙動: Android16 r4／targetSdkVersion 35では既定metrics側の変更は有効だが、349519475は既定無効で、通常はfalseによるoverrideを使用できる。端末のfont構成や別overrideによる実表示までは確定しない。
- 比較先・新target（36）の期待挙動: Android16 r4／targetSdkVersion 36では349519475が既定有効で、対応フラグも有効ならfalse指定は無視される。文字の行高や切れを再検証する必要があるが、すべてのフォントやCompose表示に同一の差が出るとは未確認。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- Android 15にも同じ主要ゲートがあるため、targetSdkVersion 36アプリの実行可否と既定適用は端末・SDK条件の追加確認が必要である。Composeのみの画面を含む実表示の差は、原調査のplatform根拠だけで確定しない。
- Android15/target36製品実行・font/module/flagとCompose実表示は未検証。全字体が常時置換される保証ではない。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Elegant font APIs deprecated and disabled](https://developer.android.com/about/versions/16/behavior-changes-16#elegant-text-height)
- 検証対象の説明: target36でelegantTextHeight属性は無視され、制御対象UI fontは廃止される。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/frameworks/base` / `graphics/java/android/graphics/Paint.java` — `DEPRECATE_UI_FONT_ENFORCE|setElegantTextHeight\(boolean|deprecateElegantTextHeightApi|resetElegantTextHeight`。349519475 target36 gateとfalse overrideを無視する処理。

### 差分解釈

主要gate/false override抑止はr36にも同じで、r4での新規追加とは断定しない。API非推奨とcompact font metricsへ戻せなくなる条件を分ける。

比較元で確認した挙動: Android15 r36にも279646685のtarget35既定metrics変更と349519475のtarget36強制ゲートがある。後者とdeprecateElegantTextHeightApiフラグが有効ならsetElegantTextHeight(false)を反映しない。主要実装はr4と同じで、Android15製品での実効フラグは未確認。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「349519475は@EnabledSince(36)、deprecateElegantTextHeightApi flag有効かつfalse指定時にreturn。279646685はtarget35で既定metrics変更を制御する別gate。」であり、分類 `TARGET_SDK_36_CONDITIONAL` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

Android 15にも同じ主要ゲートがあるため、targetSdkVersion 36アプリの実行可否と既定適用は端末・SDK条件の追加確認が必要である。Composeのみの画面を含む実表示の差は、原調査のplatform根拠だけで確定しない。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

target36でelegantTextHeight属性は無視され、制御対象UI fontは廃止される。 主要gate/false override抑止はr36にも同じで、r4での新規追加とは断定しない。API非推奨とcompact font metricsへ戻せなくなる条件を分ける。 信頼度はMedium。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 15 → Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 要約: [Elegant font APIの非推奨化と無効化 - 調査レポートの要約](../../../summaries/target/user-experience-and-system-ui/elegant-font-apis-deprecated-and-disabled-summary.md)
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
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- graphics/java/android/graphics/Paint.java
```

## 所有者の判断

最終優先度:
- 未判断

判断（Decision）:
- 未判断

所有者のメモ:
- 最終優先度、severity、release readiness、顧客 communication priority は repository owner が判断する。

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `TARGET_SDK_36_CONDITIONAL` → `TARGET_SDK_36_CONDITIONAL`。信頼度: Medium → Medium。
- 今回の差分解釈: 主要gate/false override抑止はr36にも同じで、r4での新規追加とは断定しない。API非推奨とcompact font metricsへ戻せなくなる条件を分ける。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

Android 16 では、targetSdkVersion 36 以上のアプリで `elegantTextHeight=false` による compact font / compact metrics への opt-out が無効化される。
Android 16 へ OS アップデートしただけで、targetSdkVersion 35 以下のアプリにこの override 無効化が適用される根拠は確認していない。
影響があるのは、`elegantTextHeight=false` や `setElegantTextHeight(false)` に依存し、Arabic、Lao、Myanmar、Tamil、Gujarati、Kannada、Malayalam、Odia、Telugu、Thai などの行高・クリッピング・固定高さ表示を厳密に調整しているアプリである。
対応候補は、compact metrics 前提の固定高さ layout を見直し、対象言語で行高、baseline、複数行、固定高さ container 内表示を再検証することである。

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- 信頼度: Medium

#### 最初に確認する対応候補

- `android:elegantTextHeight="false"`、`setElegantTextHeight(false)`、`Paint#setElegantTextHeight(false)` の利用箇所を棚卸しする。

- false 指定を layout 調整目的で使っている場合、固定高さ container、line spacing、padding、baseline alignment を見直す。

- Arabic、Lao、Myanmar、Tamil、Gujarati、Kannada、Malayalam、Odia、Telugu、Thai で visual regression を実施する。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- Android 15にも同じ主要ゲートがあるため、targetSdkVersion 36アプリの実行可否と既定適用は端末・SDK条件の追加確認が必要である。Composeのみの画面を含む実表示の差は、原調査のplatform根拠だけで確定しない。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- `TARGET_SDK_36_CONDITIONAL`

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 16 に OS アップデートしただけで適用されるか | No | 公式文書は apps targeting Android 16 / API level 36 の Behavior Change として掲載。AOSP では `DEPRECATE_UI_FONT_ENFORCE` が targetSdkVersion 36 以上で default enabled |
| targetSdkVersion 36 以上が必要か | Yes | `Paint.DEPRECATE_UI_FONT_ENFORCE` / 349519475 が `@EnabledSince(targetSdkVersion = 36)` |
| 追加の実行時条件があるか | Yes | `elegantTextHeight=false` の指定、`TextView#setElegantTextHeight(false)` / `Paint#setElegantTextHeight(false)` の呼び出し、または対象言語の行高・クリッピングに依存する UI で実質影響が出る |
| Compat Change ID が関係するか | Yes | AOSP: `DEPRECATE_UI_FONT` / 279646685、`DEPRECATE_UI_FONT_ENFORCE` / 349519475。公開 compat framework changes ページでは該当 ID / name は検索で見つからなかった |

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
- Androidバージョン: 公式 Behavior Change としては Android 16 以上。指定 Android 15 tag にも同じ core gate が存在するため、Android 15 / targetSdkVersion 36 の評価は実機・SDK 条件つきで要確認。
- targetSdkVersion: 36 以上で `elegantTextHeight=false` の override が無効化される。
- 端末・形態: 特定 form factor 条件なし。
- 権限・API・コンポーネント条件: `android:elegantTextHeight="false"`、`TextView#setElegantTextHeight(false)`、`Paint#setElegantTextHeight(false)`、`TextAppearanceSpan` 等で elegant text height を false にする経路。
- アプリ・プロセス状態の条件: TextView / Paint によるテキスト描画・測定時。対象言語や固定高さ layout で影響が顕在化しやすい。

Compat framework:
- Change ID: 279646685
- 変更名: `DEPRECATE_UI_FONT`
- 既定状態: `@EnabledSince(targetSdkVersion = Build.VERSION_CODES.VANILLA_ICE_CREAM)`。targetSdkVersion 35 以上で default enabled。
- テスト時の切替可否: AOSP compat ChangeId として存在するため compat override 対象になり得る。

Compat framework:
- Change ID: 349519475
- 変更名: `DEPRECATE_UI_FONT_ENFORCE`
- 既定状態: `@EnabledSince(targetSdkVersion = 36)`。targetSdkVersion 36 以上で default enabled。
- テスト時の切替可否: AOSP compat ChangeId として存在するため compat override 対象になり得る。ただし Android Developers の公開 compat framework changes ページでは該当 entry は見つからなかった。

分類信頼度:
- Medium

分類根拠:
- 公式文書ページ: `behavior-changes-16` の `User experience and system UI` セクション。
- 適用条件の公式記述: apps targeting Android 16 / API level 36 では `elegantTextHeight` attribute が deprecated になり、target すると ignored。
- AOSPのtargetSdkVersion条件: `Paint.DEPRECATE_UI_FONT_ENFORCE` が `@EnabledSince(targetSdkVersion = 36)`。
- Compat frameworkの項目: AOSP annotation あり。公開 compat page は `279646685`、`349519475`、`DEPRECATE_UI_FONT`、`DEPRECATE_UI_FONT_ENFORCE`、`elegant` で検索したが該当 entry は見つからなかった。

<a id="変更内容what-changed"></a>

#### 変更内容

- targetSdkVersion 35 以上では、`Paint` の `DEPRECATE_UI_FONT` compat change により elegant text height の default が true 相当になる。
- targetSdkVersion 36 以上では、`Paint` の `DEPRECATE_UI_FONT_ENFORCE` compat change により `setElegantTextHeight(false)` が warning を出して return し、native paint へ disabled state を設定しない。
- `TextView` は XML / style / TextAppearance の `elegantTextHeight` を読み取り、`TextView#setElegantTextHeight()` 経由で `TextPaint#setElegantTextHeight()` に渡す。したがって attribute false 指定も最終的には `Paint#setElegantTextHeight(false)` の enforce gate に到達する。
- `TextAppearanceSpan` も `elegantTextHeight` を読み取り、`TextPaint#setElegantTextHeight()` を呼ぶため同じ gate の影響を受ける。
- API surface では `Paint#isElegantTextHeight()` と `Paint#setElegantTextHeight(boolean)` が `@Deprecated` かつ `@FlaggedApi("com.android.text.flags.deprecate_elegant_text_height_api")` として公開されている。`TextView#setElegantTextHeight(boolean)` は public API として残るが、内部の `Paint` gate により false 指定は targetSdkVersion 36 以上で効かない。

<a id="適用条件applicability"></a>

##### 適用条件

<a id="os-アップデート時の挙動os-update-behavior"></a>

###### OS アップデート時の挙動

- Android 16 にアップデートしただけで適用されるか: 原則 No。
- targetSdkVersion に依存しない根拠: なし。AOSP の false override 無効化は `@EnabledSince(targetSdkVersion = 36)` の compat change で制御される。
- Android 15 以前での挙動: targetSdkVersion 35 以上では default true。targetSdkVersion 35 のアプリは `elegantTextHeight=false` により override 可能。

<a id="targetsdkversion-36-以上での挙動targetsdkversion-36-behavior"></a>

###### targetSdkVersion 36 以上での挙動

- targetSdkVersion 36 以上で適用されるか: Yes。
- Android 16 以外で targetSdkVersion 36 にした場合の挙動: 指定 Android 15 tag にも `DEPRECATE_UI_FONT_ENFORCE` / `@EnabledSince(targetSdkVersion = 36)` は存在するため、技術的には同じ gate が見える。ただし Android 15 端末で targetSdkVersion 36 アプリを実際に評価するには、SDK / package install / compat framework の実機条件を別途確認する必要がある。
- opt-out / temporary override の有無: 公式文書上、`elegantTextHeight=false` による opt-out は Android 16 target で無視される。AOSP compat override によるテスト上の切り替えは可能な可能性があるが、公開 compat page には該当 entry は見つからなかったため、顧客向けの正式な回避策としては扱わない。

<a id="その他の条件other-conditions"></a>

###### その他の条件

- 端末・形態: 条件なし。
- permission: 条件なし。
- API usage: `android:elegantTextHeight`、`TextView#setElegantTextHeight`、`Paint#setElegantTextHeight`、`TextAppearanceSpan` など。
- manifest attribute: 条件なし。
- component boundary: Android View / TextView / Paint のテキスト描画経路。Compose-only UI は Android View の `TextView` attribute には直接依存しないが、platform text rendering / font metrics を使う箇所があれば対象言語で確認が必要。

<a id="影響分析impact-analysis"></a>

#### 影響分析

<a id="影響を受けるアプリaffected-apps"></a>

##### 影響を受けるアプリ

- `android:elegantTextHeight="false"` を指定している Android View / TextView ベースのアプリ。
- `TextView#setElegantTextHeight(false)` または `Paint#setElegantTextHeight(false)` を呼んでいるアプリ。
- `TextAppearanceSpan` などで `elegantTextHeight=false` を指定しているテキスト表示。
- Arabic、Lao、Myanmar、Tamil、Gujarati、Kannada、Malayalam、Odia、Telugu、Thai の表示で、固定高さ、baseline、line spacing、複数行 clipping を厳密に調整している UI。

<a id="影響を受けないまたは影響が小さいアプリnon-affected-apps"></a>

##### 影響を受けない、または影響が小さいアプリ

- `elegantTextHeight` を未指定で、targetSdkVersion 35 以降の default true を受け入れているアプリ。
- 対象言語を表示しない、または text container に十分な余白があるアプリ。
- Android View / TextView を使わず、Compose の text layout のみで実装しているアプリ。ただし platform font metrics 依存がある箇所は確認対象に残る。

##### アプリ種別別の影響

| アプリ種別 | 影響 |
| --- | --- |
| elegantTextHeight 未指定 | targetSdkVersion 35 以上では既に default true。targetSdkVersion 36 化による差分は通常小さい |
| `android:elegantTextHeight="false"` 指定 | Android 16 / targetSdkVersion 36 で false 指定が効かず、行高や clipping が変わる可能性がある |
| `TextView#setElegantTextHeight(false)` 呼び出し | Android 16 / targetSdkVersion 36 で call が no-op になり、warning のみになる |
| 対象言語の固定高さ UI | line height 増加・baseline 差・text clipping 解消または layout overflow の可能性がある |
| Compose-only | `TextView` attribute 直接影響は小さいが、対象言語の visual regression は推奨 |

<a id="顧客影響customer-impact"></a>

#### 顧客影響

<a id="影響度impact-level"></a>

##### 影響度

- 要確認。

理由:
- 影響は API / attribute 使用と対象言語 UI 依存に限定される。
- ただし該当する場合、固定高さのボタン、リスト行、入力欄、ラベル、複数行テキストで表示崩れや baseline 差が出る可能性がある。

##### OS アップデートだけの影響

Android 16 へ OS アップデートしただけで、targetSdkVersion 35 以下のアプリに `elegantTextHeight=false` 無効化が適用されるとは判断しない。
targetSdkVersion 35 のアプリでは、Android 15 で導入された default true はあるが、false override は維持される想定である。

##### targetSdkVersion 36 化の影響

targetSdkVersion 36 以上に上げると、Android 16 端末上では `elegantTextHeight=false` による compact font / compact metrics への opt-out が無視される。
その結果、対象言語の文字がより大きい vertical metrics で測定・描画され、固定高さ layout で高さ、baseline、折り返し、クリッピングの見え方が変わる可能性がある。

<a id="期待挙動マトリクスexpected-behavior-matrix"></a>

#### 期待挙動の比較

| 端末 OS | targetSdkVersion | `elegantTextHeight` 未指定 | `elegantTextHeight=false` / API false | 判定 |
| --- | --- | --- | --- | --- |
| Android 15 | 35 | default true | override 可能 | Android 15 の default true 変更は受けるが、false opt-out は可能 |
| Android 16 | 35 | default true | override 可能 | OS update だけでは false override 無効化は適用されない想定 |
| Android 16 | 36 | true / always enabled | ignored / no-op | 本 Behavior Change の主対象 |
| Android 15 | 36 | 技術的には `DEPRECATE_UI_FONT_ENFORCE` gate が Android 15 tag にも存在 | 技術的には no-op になる可能性 | 実機・SDK 条件つきで要確認。公式 Behavior Change としては Android 16 target の項目 |

### 対応と検証

<a id="推奨対応候補recommended-action-candidates"></a>

#### 対応候補

- `android:elegantTextHeight="false"`、`setElegantTextHeight(false)`、`Paint#setElegantTextHeight(false)` の利用箇所を棚卸しする。
- false 指定を layout 調整目的で使っている場合、固定高さ container、line spacing、padding、baseline alignment を見直す。
- Arabic、Lao、Myanmar、Tamil、Gujarati、Kannada、Malayalam、Odia、Telugu、Thai で visual regression を実施する。
- `TextView` / `EditText` / custom view / span / precomputed text を分けて確認する。
- 一時的な compat override はテスト用途に限定し、顧客向けの恒久回避策として案内しない。

<a id="テスト観点test-considerations"></a>

#### 検証観点

| 端末 OS（Device OS） | targetSdkVersion | 条件 | 期待挙動 |
| --- | --- | --- | --- |
| Android 15 | 35 | `elegantTextHeight=false` | compact 側に override 可能 |
| Android 16 | 35 | `elegantTextHeight=false` | compact 側に override 可能な想定 |
| Android 16 | 36 | `elegantTextHeight=false` | false 指定が ignored。elegant text height が有効 |
| Android 16 | 36 | false 指定なし | default true / elegant 側 |
| Android 16 | 36 | 対象言語 | 行高、baseline、クリッピング、複数行、固定高さ container 内表示を確認 |

確認対象:
- `android:elegantTextHeight="false"` 指定あり / なし。
- `TextView#setElegantTextHeight(false)` 呼び出しあり / なし。
- 対象言語ごとの単一行・複数行・EditText 空文字・固定高さボタン・RecyclerView 行。
- Android 15 端末上の targetSdkVersion 36 は、実行可能な検証環境がある場合に Android 16 端末との差を確認する。

### 調査の根拠

<a id="公式ドキュメント確認original-documentation"></a>

#### 公式ドキュメント確認

<a id="原文statement"></a>

##### 原文

検証対象 statement:

```text
Apps targeting Android 15 (API level 35) have the elegantTextHeight TextView attribute set to true by default
```

```text
You could override this by setting the elegantTextHeight attribute to false.
```

```text
Android 16 deprecates the elegantTextHeight attribute, and the attribute will be ignored once your app targets Android 16.
```

```text
The "UI fonts" controlled by these APIs are being discontinued
```

```text
you should adapt any layouts to ensure consistent and future proof text rendering in Arabic, Lao, Myanmar, Tamil, Gujarati, Kannada, Malayalam, Odia, Telugu or Thai.
```

図の caption では、compact 側の挙動は Android 14 以下を target するアプリ、または Android 15 target で default を `false` override したアプリの挙動として説明されている。elegant 側の挙動は Android 16 target、または Android 15 target で `false` override していないアプリの挙動として説明されている。

<a id="解釈interpretation"></a>

##### 解釈

公式文書は、Android 15 / targetSdkVersion 35 で `TextView` の `elegantTextHeight` default が true になったこと、Android 16 / targetSdkVersion 36 で false override が無視されることを分けて説明している。
したがって、本件の互換性リスクは「Android 16 へ OS アップデートしただけ」ではなく、「targetSdkVersion 36 化により `false` 指定が効かなくなる」点である。
実質影響はすべてのアプリではなく、対象 API / attribute の利用、または対象言語の表示レイアウトへの依存がある場合に顕在化する。

<a id="aosp-調査aosp-investigation"></a>

#### AOSP 調査

<a id="関連ファイルrelated-files"></a>

##### 関連ファイル

- `graphics/java/android/graphics/Paint.java`
- `libs/hwui/jni/Paint.cpp`
- `core/java/android/widget/TextView.java`
- `core/java/android/text/style/TextAppearanceSpan.java`
- `core/java/android/text/TextLine.java`
- `core/java/android/text/PrecomputedText.java`
- `core/res/res/values/attrs.xml`
- `core/api/current.txt`
- `core/java/android/text/flags/flags.aconfig`
- `core/java/android/os/Build.java`

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Android 15 の基準挙動（baseline） | Android 16 の挙動 | このコードパスを根拠にする理由 |
| --- | --- | --- | --- |
| `Paint.DEPRECATE_UI_FONT` / 279646685 | `@EnabledSince(targetSdkVersion = VANILLA_ICE_CREAM)`。targetSdkVersion 35 以上で default true 相当 | 同じ。Android 16 tag では `@NoLogging` 追加のみ | Android 15 target で default true になる公式 statement の gate |
| `Paint.DEPRECATE_UI_FONT_ENFORCE` / 349519475 | `@EnabledSince(targetSdkVersion = 36)` が存在 | 同じ | Android 16 target で false override が ignored になる gate |
| `Paint#setElegantTextHeight(boolean)` | `Flags.deprecateElegantTextHeightApi()` かつ `!elegant` かつ `CompatChanges.isChangeEnabled(DEPRECATE_UI_FONT_ENFORCE)` の場合 return | 同じ | `setElegantTextHeight(false)` が native paint に反映されなくなる直接根拠 |
| `Paint#resetElegantTextHeight()` | `DEPRECATE_UI_FONT` enabled なら native state を `ELEGANT_TEXT_HEIGHT_UNSET`、それ以外は disabled にする | 同じ | default true / compact default の分岐を決める初期化経路 |
| `TextView#readTextAppearance()` / `applyTextAppearance()` | `elegantTextHeight` を読み取り `setElegantTextHeight(attributes.mElegant)` を呼ぶ | 同じ | XML / style / TextAppearance attribute が `Paint` gate に到達する経路 |
| `TextView#setElegantTextHeight(boolean)` | `mTextPaint.setElegantTextHeight(elegant)` 後、layout を破棄して再測定・再描画 | 同じ | View API 利用時の runtime path |
| `TextAppearanceSpan#updateMeasureState()` | span に `elegantTextHeight` があれば `TextPaint#setElegantTextHeight()` を呼ぶ | 同じ | span 経由の text rendering も同じ gate に入る |
| `Paint.cpp` JNI | Java state を minikin `FamilyVariant::ELEGANT` / `DEFAULT` / unset に変換 | 同じ周辺実装 | `elegantTextHeight` が font family variant selection に影響する根拠 |
| `TextLine` / `PrecomputedText` | `isElegantTextHeight()` が measurement / cache equality / hash に入る | 同じ | 行測定・precomputed text cache に関係する根拠 |

必須記入項目（Required context）:
- 入口 / 呼出元: XML/style inflation -> `TextView.readTextAppearance()` -> `TextView.applyTextAppearance()` -> `TextView#setElegantTextHeight()` -> `TextPaint/Paint#setElegantTextHeight()` -> JNI `Paint.cpp#setElegantTextHeight()` -> minikin family variant selection。
- 関連クラス・サービスの責務: `TextView` は app UI の文字 attribute を読み取り、`Paint` は text drawing / measuring の font metrics と font family variant を保持する。
- アプリAPI・システムイベントから変更箇所への経路: app が `android:elegantTextHeight="false"` または `setElegantTextHeight(false)` を指定すると、最終的に `Paint#setElegantTextHeight(false)` に到達し、targetSdkVersion 36 以上では `DEPRECATE_UI_FONT_ENFORCE` により return する。
- 関連しない経路を除外した理由: `Window` / edge-to-edge、input method、font update service、test-only assets は本件の target gate や `elegantTextHeight` false override の有効性を決めないため除外した。

<a id="差分解釈diff-interpretation"></a>

##### 差分解釈

| 確認した差分 | 解釈 | Behavior Change との関係 | 信頼度 |
| --- | --- | --- | --- |
| 指定 tag 間の `Paint#setElegantTextHeight()` / `DEPRECATE_UI_FONT_ENFORCE` に実質差分なし | No behavior change found between selected tags for core gate | 変更は Android 16 tag に初めて現れた差分というより、compat gate と公式 targetSdkVersion 36 policy の組み合わせとして説明される | Medium |
| `DEPRECATE_UI_FONT` は `@EnabledSince(VANILLA_ICE_CREAM)` | Changed default | Android 15 target で default true になる根拠 | High |
| `DEPRECATE_UI_FONT_ENFORCE` は `@EnabledSince(targetSdkVersion = 36)` | Changed condition / gate | targetSdkVersion 36 以上で false override を無効化する根拠 | High |
| `Paint#setElegantTextHeight(false)` は enforce change enabled 時に warning を出して return | Removed behavior | compact font / compact metrics への opt-out が効かなくなる | High |
| `core/api/current.txt` で `Paint` API が `@Deprecated` | API surface change | 公式文書の deprecated statement と一致 | High |

必須分類（Required interpretation）:
- Added behavior: targetSdkVersion 35 以上で elegant text height default true、targetSdkVersion 36 以上で false override enforced no-op になる compat behavior が存在する。
- Removed behavior: targetSdkVersion 36 以上では `elegantTextHeight=false` / `setElegantTextHeight(false)` による compact UI font 選択ができなくなる。
- Changed condition / gate: `DEPRECATE_UI_FONT` は targetSdkVersion 35、`DEPRECATE_UI_FONT_ENFORCE` は targetSdkVersion 36。
- Changed default: targetSdkVersion 35 以上では default が false/compact から true/elegant 相当に変わる。
- No behavior change found: 指定 tag 間では core `Paint` gate 自体の差分は `@NoLogging` 追加程度で、Android 16 r4 で初めて追加された実装差分としては確認できなかった。

<a id="事実facts"></a>

##### 事実

- 公式文書は、この項目を apps targeting Android 16 / API level 36 の Behavior Change として掲載している。
- 公式文書は、Android 15 target では `elegantTextHeight` の default が true で、false に override できたと説明している。
- AOSP の `Paint.DEPRECATE_UI_FONT` は Change ID 279646685 で、targetSdkVersion 35 以上で default enabled。
- AOSP の `Paint.DEPRECATE_UI_FONT_ENFORCE` は Change ID 349519475 で、targetSdkVersion 36 以上で default enabled。
- `Paint#setElegantTextHeight(false)` は `DEPRECATE_UI_FONT_ENFORCE` が enabled の場合、warning を出して native state を更新せず return する。
- `Paint.cpp` は elegant text height state を minikin の `FamilyVariant::ELEGANT` / `DEFAULT` / unset に変換する。
- `TextView` と `TextAppearanceSpan` は attribute / span 指定を `TextPaint#setElegantTextHeight()` に流す。
- Android 16 の `Build.VERSION_CODES.BAKLAVA` は 36。Android 15 tag では `BAKLAVA` は `CUR_DEVELOPMENT` として存在する。
- 公開 compat framework changes ページでは、`279646685` / `349519475` / `DEPRECATE_UI_FONT` / `DEPRECATE_UI_FONT_ENFORCE` / `elegant` の該当 entry は見つからなかった。

<a id="観察observations"></a>

##### 観察

- 本件の primary gate は OS version literal ではなく compat framework の targetSdkVersion gate である。
- 実質影響は `false` override がある場合に最も明確である。未指定アプリは targetSdkVersion 35 以上で既に default true のため、targetSdkVersion 36 化による差分は小さい。
- `TextView#setElegantTextHeight(false)` は public API として残るが、内部 `Paint` の gate により targetSdkVersion 36 以上では false の効果が反映されない。
- `TextLine` / `PrecomputedText` が `isElegantTextHeight()` を比較・hash に使うため、行測定・precomputed text cache にも font metrics state が関係する。

<a id="仮説hypotheses"></a>

##### 仮説

- Android 15 端末上で targetSdkVersion 36 アプリを動かす場合も、同じ compat gate が有効になる可能性がある。ただし Android 15 安定端末における targetSdkVersion 36 アプリの実行可否・compat default は、実機 image と package manager / SDK 条件で確認する必要がある。
- Compose-only UI は `TextView` attribute の直接影響は受けにくいが、platform text rendering の font metrics に依存する箇所では対象言語の visual regression が必要になる可能性がある。

<a id="結論conclusions"></a>

##### 調査上の結論

- 主分類は `TARGET_SDK_36_CONDITIONAL`。
- Android 16 / targetSdkVersion 35 では、`elegantTextHeight=false` override は引き続き有効と判断する。
- Android 16 / targetSdkVersion 36 では、`elegantTextHeight=false` override は無視され、elegant text height が常に有効になる。
- 顧客向けには「Android 16 へ OS アップデートしただけの影響」と「targetSdkVersion 36 化により false override が効かなくなる影響」を分けて説明する必要がある。

<a id="適用ゲート根拠applicability-gate-evidence"></a>

##### 適用ゲート根拠

- targetSdkVersionによる適用条件: `DEPRECATE_UI_FONT` は targetSdkVersion 35 以上、`DEPRECATE_UI_FONT_ENFORCE` は targetSdkVersion 36 以上。
- CompatChanges.isChangeEnabled / ChangeId: `CompatChanges.isChangeEnabled(DEPRECATE_UI_FONT)`、`CompatChanges.isChangeEnabled(DEPRECATE_UI_FONT_ENFORCE)`。
- @EnabledAfter / @EnabledSince / default state: `@EnabledSince(targetSdkVersion = Build.VERSION_CODES.VANILLA_ICE_CREAM)`、`@EnabledSince(targetSdkVersion = 36)`。
- Build.VERSION / SDK_INT gate: `Paint` の該当実装に明示的な runtime `SDK_INT` gate は確認していない。
- DeviceConfig / resources config: 該当なし。
- Permission/AppOps gate: 該当なし。
- Manifest/property gate: 該当なし。
- No gate found: OS update only / all apps を示す gate は確認していない。
- Gate conclusion: 公式 Behavior Change としては Android 16 以上かつ targetSdkVersion 36 以上。実質影響は `false` override または対象言語の font metrics 依存がある場合。
- Reasoning from source context: XML / API 指定は `TextView` / `TextPaint` 経由で `Paint#setElegantTextHeight(false)` に到達し、compat change enabled 時は native state 更新前に return するため、attribute / API 指定が ignored になる。

<a id="traceability-checklist"></a>

#### 根拠の追跡確認

- Investigated Android versions: `android-15.0.0_r36` -> `android-16.0.0_r4`
- Related Behavior Change document: https://developer.android.com/about/versions/16/behavior-changes-16#elegant-text-height
- Original statement being verified: 上記「公式ドキュメント確認」に記載。
- Evidence from AOSP source: `Paint.java`、`TextView.java`、`Paint.cpp`、`attrs.xml`、`current.txt`、`flags.aconfig`。
- 確認したAOSPソースの文脈: XML/style -> TextView -> TextPaint/Paint -> JNI/minikin の経路。
- 差分解釈: changed default、changed condition / gate、removed behavior、no behavior change found between specified tags for core gate。
- 適用条件分類: `TARGET_SDK_36_CONDITIONAL`
- Confidence level: Medium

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

<a id="behavior-change-文書behavior-change-source"></a>

##### Behavior Change 文書

文書:
- https://developer.android.com/about/versions/16/behavior-changes-16#elegant-text-height

セクション:
- Elegant font APIs deprecated and disabled

<a id="調査日investigation-date"></a>

##### 調査日

2026-06-30

<a id="信頼度confidence"></a>

##### 信頼度

- Medium

理由:
- 公式文書、AOSP の `@ChangeId` / `@EnabledSince`、`Paint#setElegantTextHeight(false)` の no-op 化、`TextView` の attribute 適用経路は一致している。
- 一方で、指定 tag 間の `Paint` core gate には実質的な挙動差分がほぼなく、Android 15 tag 側にも targetSdkVersion 36 enforce 用の compat change が存在する。Android 15 端末上で targetSdkVersion 36 アプリを動かす実運用可能性は SDK / Play / device image 条件にも依存するため、Android 15 / targetSdkVersion 36 の期待挙動は「技術的には同じ gate が存在するが、公式 Behavior Change としての適用対象は Android 16」として扱う。

### 所有者の判断

<a id="人間の判断欄human-decision-placeholder"></a>


最終優先度:
- 未判断

判断（Decision）:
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

[関連要約](../../../summaries/target/user-experience-and-system-ui/elegant-font-apis-deprecated-and-disabled-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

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

| シナリオ | 影響 |
| --- | --- |
| Android 16 / targetSdkVersion 35 | `elegantTextHeight` default true。`false` override は維持される想定 |
| Android 16 / targetSdkVersion 36 | `elegantTextHeight=false` が ignored / no-op になり、elegant text height が常に有効 |
| Android 16 / targetSdkVersion 36 + 必須条件 | 対象言語の行高、baseline、固定高さ container、複数行表示が変わる可能性 |
| Android 15 / targetSdkVersion 36 | 指定 Android 15 tag にも enforce gate は存在するが、実機・SDK 条件つきで要確認 |

<a id="テストマトリクスtest-matrix"></a>

#### 検証の比較表

| 端末 OS（Device OS） | targetSdkVersion | 期待挙動 |
| --- | --- | --- |
| Android 15 | 35 | default true。`false` override は可能 |
| Android 16 | 35 | OS update だけでは false override 無効化は適用されない想定 |
| Android 16 | 36 | `false` override は ignored / no-op。elegant text height が有効 |

追加テスト:
- `android:elegantTextHeight="false"` 指定あり / なし。
- `TextView#setElegantTextHeight(false)` 呼び出しあり / なし。
- Arabic、Lao、Myanmar、Tamil、Gujarati、Kannada、Malayalam、Odia、Telugu、Thai の単一行、複数行、固定高さ container、EditText、RecyclerView 行。
- Android 15 / targetSdkVersion 36 は、検証可能な環境があれば Android 16 / targetSdkVersion 36 と比較する。

<a id="顧客向け説明explanation-for-customers"></a>

#### 顧客向け説明

Android 16 へ OS アップデートしただけで、targetSdkVersion 35 以下のアプリに `elegantTextHeight=false` 無効化が適用されるとは判断しません。
targetSdkVersion 36 以上に上げると、Android 16 端末上では `elegantTextHeight=false` や `setElegantTextHeight(false)` が効かなくなり、対象言語の文字は elegant text height 前提で描画・測定されます。
固定高さの UI、複数行テキスト、入力欄、ボタン、リスト行などで対象言語の表示崩れがないか確認してください。

<a id="根拠evidence"></a>

#### 根拠

- 公式文書: https://developer.android.com/about/versions/16/behavior-changes-16#elegant-text-height
- AOSP files: `graphics/java/android/graphics/Paint.java`、`libs/hwui/jni/Paint.cpp`、`core/java/android/widget/TextView.java`、`core/java/android/text/style/TextAppearanceSpan.java`、`core/res/res/values/attrs.xml`、`core/api/current.txt`
- AOSP source context: XML/style -> `TextView` -> `TextPaint/Paint#setElegantTextHeight()` -> JNI/minikin family variant selection。
- 差分解釈: targetSdkVersion 35 で default true、targetSdkVersion 36 で false override no-op。指定 tag 間の core gate 自体には実質差分なし。
- Gate conclusion: 公式 Behavior Change としては Android 16 以上かつ targetSdkVersion 36 以上。実質影響は false override または対象言語の font metrics 依存がある場合。

#### 再検証記録（2026-08-22）

- Android 16 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](elegant-font-apis-deprecated-and-disabled.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
