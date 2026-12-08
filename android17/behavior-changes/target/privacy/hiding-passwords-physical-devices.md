

# 物理デバイス入力時のパスワード非表示

## 結論と対応

Android17/target37以上の標準password fieldでは物理入力とtouch入力の表示設定が分離され、物理入力は既定で非表示になる。利用者が設定を変えた場合や独自password UIは別条件として確認する。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- 物理keyboard/touch両方で標準・独自password fieldを確認する。

### 主な未確認・制約

- 実機入力・利用者設定切替・独自Compose/SDK fieldの挙動は未検証。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- 標準PasswordTransformationMethod、PhysicalInputSpanが付く物理入力、target37以上。
- touch SHOW、physical HIDEが未設定時の既定値。

### OS更新・targetSdkVersion・Compat条件

SPLIT_SHOW_PASSWORDS_TO_TOUCH_AND_PHYSICAL417951523、@EnabledSince(CINNAMON_BUN)。ShowSecretsSetting Secure.TEXT_SHOW_PASSWORD_TOUCH/PHYSICAL。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- 物理keyboard/touch両方で標準・独自password fieldを確認する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-16.0.0_r4` の期待挙動: Android16r4にはShowSecretsSetting classがなく、従来のTEXT_SHOW_PASSWORDに基づく最後の文字の一時表示を使う。設定・独自UIによって挙動は異なる。
- 比較先・旧target（36）の期待挙動: Android17/target36は417951523のdefaultが無効で従来SHOW_PASSWORDを参照する。手動Compat overrideと独自password fieldは別条件。
- 比較先・新target（37）の期待挙動: Android17/target37はtouch/physical設定を分離し、未設定時はtouch SHOW/physical HIDE。利用者設定やPhysicalInputSpanの有無、独自実装は別条件。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- 実機入力・利用者設定切替・独自Compose/SDK fieldの挙動は未検証。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Hiding passwords from physical devices](https://developer.android.com/about/versions/17/behavior-changes-17#hide-pwd-kbd)
- 検証対象の説明: 物理入力機器のpasswordはshow_passwords_physicalで既定全非表示、touchscreenはshow_passwords_touchを使う。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/frameworks/base` / `core/java/android/text/ShowSecretsSetting.java` — `SPLIT_SHOW_PASSWORDS_TO_TOUCH_AND_PHYSICAL / shouldShowTouchInput / shouldShowPhysicalInput`。target37 Compat417951523と設定未指定時のtouch=SHOW/physical=HIDEを確認。公式plural名と実装Secure定数の表記を区別。
- `platform/frameworks/base` / `core/java/android/text/method/PasswordTransformationMethod.java` — `onTextChanged / PhysicalInputSpan`。Compat有効時に入力範囲のPhysicalInputSpanで物理入力を識別し、touch/physicalの設定を選ぶ。r2では旧feature flag条件が撤去される。
- `platform/frameworks/base` / `core/java/android/text/method/BaseKeyListener.java` — `PhysicalInputSpan`。物理keyboard由来の変更範囲へspanを付ける仕組み。全入力を非表示にする単純なOS全体設定ではないことを補足。
- `platform/frameworks/base` / `core/java/android/text/method/TextKeyListener.java` — `SHOW_PASSWORD_TOUCH / SHOW_PASSWORD_PHYSICAL / getPrefs`。設定をTextViewの変換処理へ渡す。既定値と利用者が変更した値、custom password UIを分離する。

### 差分解釈

Android 16側の該当pathを明示diffし、Android 17で追加または更新された条件と比較した。

比較元で確認した挙動: Android16r4にはShowSecretsSetting classがなく、従来のTEXT_SHOW_PASSWORDに基づく最後の文字の一時表示を使う。設定・独自UIによって挙動は異なる。

Android 17 r1 → r2で再確認した点: splitShowPasswordsToTouchAndPhysical feature flag条件を撤去しCompatのみへ。ShowSecretsSettingのFlaggedApi注釈撤去。入力起源判定と既定値は維持。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「SPLIT_SHOW_PASSWORDS_TO_TOUCH_AND_PHYSICAL417951523、@EnabledSince(CINNAMON_BUN)。ShowSecretsSetting Secure.TEXT_SHOW_PASSWORD_TOUCH/PHYSICAL。」であり、分類 `TARGET_SDK_37_CONDITIONAL` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

実機入力・利用者設定切替・独自Compose/SDK fieldの挙動は未検証。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

Android17/target37以上の標準password fieldでは物理入力とtouch入力の表示設定が分離され、物理入力は既定で非表示になる。利用者が設定を変えた場合や独自password UIは別条件として確認する。 信頼度はHigh。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 16 → Android 17
- 比較元タグ: `android-16.0.0_r4`
- 比較先タグ: `android-17.0.0_r2`
- 要約: [物理デバイス入力時のパスワード非表示の要約](../../../summaries/target/privacy/hiding-passwords-physical-devices-summary.md)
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
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- packages/SettingsProvider/src/android/provider/settings/backup/SecureSettings.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- packages/SettingsProvider/src/android/provider/settings/backup/SecureSettings.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- packages/SettingsProvider/src/android/provider/settings/validators/SecureSettingsValidators.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- packages/SettingsProvider/src/android/provider/settings/validators/SecureSettingsValidators.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/text/method/BaseKeyListener.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/text/method/BaseKeyListener.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/text/method/PasswordTransformationMethod.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/text/method/PasswordTransformationMethod.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/text/method/TextKeyListener.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/text/method/TextKeyListener.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/text/ShowSecretsSetting.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/text/ShowSecretsSetting.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/provider/Settings.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/provider/Settings.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- packages/SettingsProvider/src/com/android/providers/settings/SettingsProvider.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- packages/SettingsProvider/src/com/android/providers/settings/SettingsProvider.java
```

## 所有者の判断

- この再検証では最終 priority、severity、release readiness、顧客説明優先度を変更していない。
- 人間の判断は [Android 17 Decision Log](../../../decisions/DECISION_LOG.md) を正とする。

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `TARGET_SDK_37_CONDITIONAL` → `TARGET_SDK_37_CONDITIONAL`。信頼度: High → High。
- 今回の差分解釈: splitShowPasswordsToTouchAndPhysical feature flag条件を撤去しCompatのみへ。ShowSecretsSettingのFlaggedApi注釈撤去。入力起源判定と既定値は維持。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

Android 17 では、targetSdkVersion 37 以上のアプリでユーザーが external keyboard などの physical input device を使って password field に入力する場合、新しい `show_passwords_physical` setting が適用され、既定では password characters がすべて非表示になる、と公式文書は説明している。

従来の「最後に入力した password character を一時表示する」挙動は、物理キーボードと大きな画面では必要性が低く、覗き見リスクが高いという理由で見直される。touchscreen 入力では別の `show_passwords_touch` setting が適用される。

AOSP では `ShowSecretsSetting` が追加され、`show_password_touch` は既定で表示、`show_password_physical` は既定で非表示として読み取られる。`PasswordTransformationMethod` は `PhysicalInputSpan` で physical keyboard 入力を判定し、`SPLIT_SHOW_PASSWORDS_TO_TOUCH_AND_PHYSICAL` が有効な場合に touch / physical の setting を分けて参照する。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High

#### 最初に確認する対応候補

- password field を持つ画面を棚卸しする。

- targetSdkVersion 37 更新前に Android 17 上で physical keyboard と touchscreen の password input をテストする。

- custom password field / custom transformation / 独自 show password UI がある場合、`show_passwords_physical` / `show_passwords_touch` の方針と衝突しないか確認する。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- 2026-08-22の再検証では、実機観測を新規実施していない。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- TARGET_SDK_37_CONDITIONAL

公式文書からの初期適用条件判断:
- 公式文書は、targetSdkVersion 37 以上のアプリで、ユーザーが physical input device を使っている場合に `show_passwords_physical` setting が password field の全文字へ適用されると説明している。
- 追加条件として、password field、physical input device、touchscreen input の場合の `show_passwords_touch` 分岐がある。
- AOSP では `SPLIT_SHOW_PASSWORDS_TO_TOUCH_AND_PHYSICAL = 417951523` が `@EnabledSince(targetSdkVersion = Build.VERSION_CODES.CINNAMON_BUN)` として定義され、targetSdkVersion 37 以上で split setting が有効になる。

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 17 に OS アップデートしただけで適用されるか | No | `SPLIT_SHOW_PASSWORDS_TO_TOUCH_AND_PHYSICAL` は `@EnabledSince(CINNAMON_BUN)` の compat change。 |
| targetSdkVersion 37 以上が必要か | Yes | AOSP の Change ID が targetSdkVersion 37 以上で デフォルト有効。 |
| 追加の実行時条件があるか | Yes | password field 入力、physical input device / touchscreen input の判定、split settings が関係する。 |
| Compat Change ID が関係するか | Yes | `SPLIT_SHOW_PASSWORDS_TO_TOUCH_AND_PHYSICAL = 417951523`。 |

<a id="適用条件分類applicability-classification"></a>

#### 適用条件分類

適用される条件:
- [ ] targetSdkVersion に関係なく Android 17 の全アプリへ適用
- [ ] Android 17 以上かつ targetSdkVersion 37 以上で適用
- [x] targetSdkVersion 37 以上かつ追加の実行時条件を満たす場合に適用
- [ ] Mainline / Google Play system update に依存
- [ ] API 追加のみであり、挙動変更ではない
- [ ] 未確認 / 追加 evidence が必要

必要な実行時条件:
- Androidバージョン: Android 17 以上。
- targetSdkVersion: 37 以上。AOSP の `@EnabledSince(targetSdkVersion = Build.VERSION_CODES.CINNAMON_BUN)` で確認。
- 端末・形態: physical input device、例として external keyboard。large display を伴う device で shoulder surfing risk が高いと説明されている。
- 権限・API・コンポーネント条件: password field、password visibility setting、input method / input device 判定。
- アプリ・プロセス状態の条件: password field への文字入力時。

Compat framework:
- Change ID: `417951523`
- 変更名: `SPLIT_SHOW_PASSWORDS_TO_TOUCH_AND_PHYSICAL`
- 既定状態: targetSdkVersion 37 以上で デフォルト有効。targetSdkVersion 36 では デフォルト無効。
- テスト時に切り替え可能か: compat change として切り替え可能。

分類信頼度:
- High

分類根拠:
- 公式ドキュメントページ: `behavior-changes-17`
- 検証対象の適用条件文: targetSdkVersion 37 以上、physical input device 使用中、password field。
- AOSPのtargetSdkVersion条件: `core/java/android/text/ShowSecretsSetting.java` の `SPLIT_SHOW_PASSWORDS_TO_TOUCH_AND_PHYSICAL` が `@EnabledSince(targetSdkVersion = Build.VERSION_CODES.CINNAMON_BUN)`。
- Compat frameworkの項目: `SPLIT_SHOW_PASSWORDS_TO_TOUCH_AND_PHYSICAL = 417951523`。

<a id="変更内容what-changed"></a>

#### 変更内容

公式文書上の変更点:
- targetSdkVersion 37 以上のアプリで、ユーザーが physical input device を使う場合、password field の全 characters に `show_passwords_physical` setting が適用される。
- `show_passwords_physical` の default は password characters をすべて隠す。
- これまでの最後に入力した password character を表示する挙動は、external keyboard / larger display では必要性が低く、覗き見リスクが高いと説明されている。
- touchscreen を使う場合は `show_passwords_touch` setting が適用される。

AOSP で確認した点:
- `core/java/android/text/ShowSecretsSetting.java` が追加され、touch / physical input ごとの show password setting を扱う。
- `SPLIT_SHOW_PASSWORDS_TO_TOUCH_AND_PHYSICAL = 417951523` は `@ChangeId` かつ `@EnabledSince(targetSdkVersion = Build.VERSION_CODES.CINNAMON_BUN)`。
- `ShowSecretsSetting.shouldShowTouchInput()` は `Settings.Secure.TEXT_SHOW_PASSWORD_TOUCH` を既定 `SHOW` で読む。
- `ShowSecretsSetting.shouldShowPhysicalInput()` は `Settings.Secure.TEXT_SHOW_PASSWORD_PHYSICAL` を既定 `HIDE` で読む。
- `PasswordTransformationMethod.onTextChanged()` は compat change が有効な場合、`BaseKeyListener.PhysicalInputSpan` で physical input を判定し、physical / touch の setting を分岐する。
- `Settings.Secure.TEXT_SHOW_PASSWORD_TOUCH` と `TEXT_SHOW_PASSWORD_PHYSICAL` が追加され、SettingsProvider に backup / validator / migration path が追加された。

##### 適用条件

公式文書と AOSP 根拠 から、Android 17 以上、targetSdkVersion 37 以上、password field への入力時に適用される条件付き変更と分類する。physical input device では `show_password_physical`、touchscreen 入力では `show_password_touch` が参照される。

<a id="os-アップデート時の挙動os-update-behavior"></a>

###### OS アップデート時の挙動

- Android 17 にアップデートしただけで適用されるか: No。targetSdkVersion 36 では compat change が デフォルト有効 ではない。
- targetSdkVersion に依存しない根拠: なし。AOSP は `@EnabledSince(CINNAMON_BUN)` を使う。
- Android 16 以前での挙動: 従来の `TEXT_SHOW_PASSWORD` / `TextKeyListener.SHOW_PASSWORD` による単一 setting を参照する。

<a id="targetsdkversion-37-以上での挙動targetsdkversion-37-behavior"></a>

###### targetSdkVersion 37 以上での挙動

- targetSdkVersion 37 以上で適用されるか: Yes。`SPLIT_SHOW_PASSWORDS_TO_TOUCH_AND_PHYSICAL` が `@EnabledSince(CINNAMON_BUN)` で デフォルト有効。
- Android 17 以外で targetSdkVersion 37 にした場合の挙動: Android 17 platform の `frameworks-base` 実装に依存する。Android 16 platform には本調査対象の split setting 実装はない。
- opt-out / temporary override の有無: compat change としてテスト時に切り替え可能。ユーザー設定として `show_password_touch` / `show_password_physical` が分離される。

<a id="その他の条件other-conditions"></a>

###### その他の条件

- 端末・形態: physical input device、external keyboard。large display を伴う可能性。
- permission: 公式抜粋では条件なし。
- API usage: password field / text input / transformation method / input device source。
- manifest attribute: なし。
- component boundary: app password UI、platform text input、system setting、input device classification にまたがる。

#### 影響分析

<a id="影響を受けるアプリaffected-apps"></a>

##### 影響を受けるアプリ

影響を受ける可能性があるアプリ:
- targetSdkVersion 37 以上への更新を予定しているアプリ。
- password field を持つアプリ。
- external keyboard、Chromebook、tablet keyboard、desktop mode、large display で password input が行われるアプリ。
- custom password field、custom transformation、独自の show / hide password UI を持つアプリ。
- 入力直後の最後の1文字表示を前提とした UI test / screenshot test / accessibility test を持つアプリ。

<a id="影響を受けないアプリnon-affected-apps"></a>

##### 影響を受けないアプリ

影響が限定的と考えられるケース:
- password field を持たないアプリ。
- physical input device での password input を想定しないアプリ。ただし foldable / tablet / Chromebook / desktop mode では想定外に該当する可能性がある。
- touchscreen 入力のみの場合。`show_passwords_touch` の default は `SHOW`。
- targetSdkVersion 37 へ上げないアプリ。AOSP gate 上は targetSdkVersion 36 では デフォルト無効。

#### 顧客影響

##### 影響度

- 人間による判断が必要

※ 最終 severity / priority は人間が判断する。このレポートでは確定しない。

##### ビジネス影響

- ユーザー影響: physical keyboard 入力時に最後の password character が表示されなくなり、入力確認の UX が変わる可能性がある。一方で、large display / external keyboard 環境での覗き見リスクは低下する。
- 運用影響: password 入力の UI test、manual QA、サポート手順で「最後の1文字が表示される」前提がある場合、期待結果の更新が必要。
- 開発影響: custom password field は platform setting と整合しているか確認し、physical keyboard / touchscreen の両方でテストする必要がある。

#### サービス影響例

このセクションは、公式文書と AOSP 根拠 から導いた「起こりうる影響例」を記録する。特定サービスで実際に発生確認した事実ではない。

<a id="例1example-1-google-workspace--microsoft-365--salesforce-のログイン画面"></a>

##### 例1: Google Workspace / Microsoft 365 / Salesforce のログイン画面

- 具体サービス例: Google Workspace、Microsoft 365、Salesforce、Okta 連携アプリを tablet / Chromebook / DeX など外部キーボード環境で使うケース。
- 影響を受ける実装パターン: password field で最後に入力した文字の一時表示をユーザー確認として期待している UI。
- 発生条件: Android 17 / targetSdkVersion 37 で physical input device 使用中に `show_passwords_physical` が適用される場合。
- ユーザーに見える症状: 外部キーボード入力時に password character が一切表示されず、入力ミス確認の体感が変わる可能性。
- 技術的に起きていること: physical input device 経由の password 入力では、最後の入力文字を一時表示する従来挙動が抑制される。
- 開発・運用への影響: support 文言、ログイン失敗率、keyboard 利用 QA の確認が必要になる可能性。
- 対応候補: password visibility toggle、error feedback、physical keyboard / touchscreen 別テストを整備する。
- 根拠: 公式 statement、`ShowSecretsSetting` の Change ID、`PasswordTransformationMethod` の physical input 判定、physical setting default。
- 信頼度: Medium
- 注意: 上記サービスで発生確認した事実ではない。ユーザー影響は入力環境と password UI に依存する。

<a id="例2example-2-1password--bitwarden--独自認証-sdk-の-custom-password-field"></a>

##### 例2: 1Password / Bitwarden / 独自認証 SDK の独自パスワード入力欄

- 具体サービス例: 1Password、Bitwarden、Okta / Auth0 連携の独自ログイン UI、社内 design system の password component。
- 影響を受ける実装パターン: platform password field ではなく custom masking / reveal behavior を実装している UI。
- 発生条件: platform setting と custom field の表示方針がずれる場合。
- ユーザーに見える症状: 標準 password field と custom field で表示挙動が違い、ユーザーが混乱する可能性。
- 技術的に起きていること: platform の `PasswordTransformationMethod` は physical input device 向け設定を反映するが、custom field は独自実装のため同じ policy に追従しない可能性がある。
- 開発・運用への影響: design system component の見直し、security review、UI test 更新が必要になる可能性。
- 対応候補: platform setting に合わせる、または custom reveal の security rationale を明確にする。
- 根拠: 公式 statement、AOSP の split show-password settings、platform password transformation path。
- 信頼度: Medium
- 注意: 上記サービスで発生確認した事実ではない。custom field が platform setting を読むかどうかはアプリ実装ごとの確認が必要。

### 対応と検証

<a id="対応候補required-actions"></a>

#### 対応候補

<a id="必須対応must"></a>

##### 必須対応

- password field を持つ画面を棚卸しする。
- targetSdkVersion 37 更新前に Android 17 上で physical keyboard と touchscreen の password input をテストする。
- custom password field / custom transformation / 独自 show password UI がある場合、`show_passwords_physical` / `show_passwords_touch` の方針と衝突しないか確認する。

<a id="推奨対応recommended"></a>

##### 対応候補

- tablet、Chromebook、external keyboard、large display での password input QA を追加する。
- UI test / screenshot test が last-typed character reveal を前提としていないか確認する。
- ユーザー向けヘルプやサポート文言が「最後に入力した文字が表示される」ことを前提としていないか確認する。
- アプリ独自の password visibility toggle がある場合、system default とユーザー選択の関係を整理する。

<a id="任意対応optional"></a>

##### 任意対応

- accessibility service や password manager との組み合わせで visual feedback が期待どおりか確認する。

<a id="検証方法verification-method"></a>

#### 検証方法

<a id="検証マトリクスmatrix"></a>

##### 検証マトリクス

| 端末 OS | targetSdkVersion | Compat flag | 期待される挙動 |
| --- | --- | --- | --- |
| Android 16 | 36 | default | 単一の`TEXT_SHOW_PASSWORD` / `TextKeyListener.SHOW_PASSWORD`設定を使い、有効時は最後に入力した1文字を一時表示する従来path。 |
| Android 17 | 36 | default | `SPLIT_SHOW_PASSWORDS_TO_TOUCH_AND_PHYSICAL` は デフォルト無効。旧 `TEXT_SHOW_PASSWORD` 相当の挙動が維持される。 |
| Android 17 | 37 | default | 公式文書上は physical input device 使用時に `show_passwords_physical` が適用され、default では全 password characters が hidden。 |
| Android 17 | 36 | force-enabled | `SPLIT_SHOW_PASSWORDS_TO_TOUCH_AND_PHYSICAL` を有効化すると split setting path を検証できる。 |
| Android 17 | 37 | force-disabled | `SPLIT_SHOW_PASSWORDS_TO_TOUCH_AND_PHYSICAL` を無効化すると旧 path との切り分けができる。 |

<a id="手順steps"></a>

##### 手順

- targetSdk変更: test app を targetSdkVersion 36 と 37 で build し、Android 17 上で同じ password field を比較する。
- compat framework command: `adb am compat enable|disable SPLIT_SHOW_PASSWORDS_TO_TOUCH_AND_PHYSICAL <package>`、または Change ID `417951523` を使って切り替える。
- テスト方法: standard password `TextView` / `EditText`、custom password field、physical keyboard、touchscreen を組み合わせる。
- 再現手順: physical keyboard と touchscreen で password を入力し、入力直後の last character reveal、全 character masking、system setting の反映を比較する。
- 期待結果: targetSdkVersion 37 で physical input device を使う場合、default では最後の1文字も含めて password characters が非表示になる。touchscreen の結果は `show_password_touch` の policy に従う。targetSdkVersion 36 では default で旧 path が維持される。

### 調査の根拠

#### 公式ドキュメント確認

<a id="原文statement"></a>

##### 原文

ページタイトル:
- Behavior changes: Apps targeting Android 17 or higher

ページ URL:
- https://developer.android.com/about/versions/17/behavior-changes-17

ページ種別:
- Android 17 をターゲットにするアプリ

セクションタイトル:
- Hiding passwords from physical devices

検証対象の原文:

> applies the new show_passwords_physical setting

公式文書は、Android 17 / API level 37 以上をターゲットにするアプリでユーザーが physical input device を使っている場合、Android が password field の全 characters に `show_passwords_physical` を適用すると説明している。また、既定ではすべての password characters を非表示にし、touchscreen input では `show_passwords_touch` を使うことも説明している。

<a id="解釈interpretation"></a>

##### 解釈

この変更は、password field の文字表示ポリシーを input device ごとに分ける privacy / security behavior change である。physical input device の場合、最後の1文字を表示する利便性より、外部キーボードや大きな画面で入力文字が見られるリスクを重視し、既定で全 password characters を隠す。

アプリ側が標準の password field / platform text input behavior に依存している場合、targetSdkVersion 37 更新後に physical keyboard 入力時の visual feedback が変わる可能性がある。独自 password field や custom transformation を持つアプリは、platform setting と整合しているか確認が必要である。

<a id="aosp-調査aosp-investigation"></a>

#### AOSP 調査

##### チェックアウト状態

根拠利用前に確認したコマンド:

```bash
git -C frameworks-base status --short
git -C frameworks-base tag --list android-16.0.0_r4
git -C frameworks-base tag --list 'android-17*'
```

結果:
- `frameworks-base` working tree: clean at the time of investigation.
- 比較元タグ: `android-16.0.0_r4` exists.
- 比較先タグ: `android-17.0.0_r1` exists.

根拠上の制約（Evidence limitation）:
- ソース根拠 は `android-16.0.0_r4` と `android-17.0.0_r1` の明示的な tag 比較、および `android-17.0.0_r1` 上の symbol 確認に限定した。
- `frameworks-base` working tree は clean のため、ローカル作業ツリーの変更 を platform 根拠 として誤採用するリスクは確認されていない。

<a id="関連ファイルrelated-files"></a>

##### 関連ファイル

- `core/java/android/text/ShowSecretsSetting.java`
- `core/java/android/text/method/PasswordTransformationMethod.java`
- `core/java/android/text/method/BaseKeyListener.java`
- `core/java/android/text/method/TextKeyListener.java`
- `core/java/android/provider/Settings.java`
- `packages/SettingsProvider/src/com/android/providers/settings/SettingsProvider.java`
- `packages/SettingsProvider/src/android/provider/settings/backup/SecureSettings.java`
- `packages/SettingsProvider/src/android/provider/settings/validators/SecureSettingsValidators.java`

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Android 16 baseline | Android 17 behavior | 関連性 |
| --- | --- | --- | --- |
| `ShowSecretsSetting.SPLIT_SHOW_PASSWORDS_TO_TOUCH_AND_PHYSICAL` | split setting API / compat change は存在しない。 | `@ChangeId` `417951523` が追加され、`@EnabledSince(targetSdkVersion = Build.VERSION_CODES.CINNAMON_BUN)` で targetSdkVersion 37 以上 デフォルト有効。 | 公式文書の targetSdkVersion 37 条件を直接裏付ける gate。 |
| `ShowSecretsSetting.shouldShowTouchInput()` | 単一の show password setting を利用。 | `TEXT_SHOW_PASSWORD_TOUCH` を既定 `SHOW` で読む。 | touchscreen input の表示 policy を分離する実装。 |
| `ShowSecretsSetting.shouldShowPhysicalInput()` | 単一の show password setting を利用。 | `TEXT_SHOW_PASSWORD_PHYSICAL` を既定 `HIDE` で読む。 | physical input device では既定で全文字を隠すという公式文書の説明と一致する。 |
| `PasswordTransformationMethod.onTextChanged()` | `TextKeyListener.SHOW_PASSWORD` が有効なら最後の1文字を一時表示する。 | compat change が有効な場合、`PhysicalInputSpan` により physical input を判定し、touch / physical の setting を分岐する。 | password field 入力時に behavior change が実際に適用される entry point。 |
| `BaseKeyListener.PhysicalInputSpan` | なし。 | physical keyboard 由来の入力範囲に span を付ける。 | physical input device 判定の source context。 |
| `Settings.Secure.TEXT_SHOW_PASSWORD_TOUCH` / `TEXT_SHOW_PASSWORD_PHYSICAL` | なし。 | `show_password_touch` / `show_password_physical` が追加される。 | setting definition と default / migration path の根拠。 |

必要な context:
- 入口 / 呼出元: password field への text input -> `BaseKeyListener` -> `PasswordTransformationMethod.onTextChanged()`。
- 関連 class / service の責務: `PasswordTransformationMethod` は password field の表示文字を mask / reveal する。`ShowSecretsSetting` は touch / physical input ごとの show password policy を読む。
- app API / system event から変更箇所までの runtime path: physical keyboard event または touch input -> text mutation -> `PhysicalInputSpan` 付与 -> `PasswordTransformationMethod` が split setting を参照 -> last-character reveal の有無を決定。
- 関係しない code path を除外した理由: Settings backup / migration は setting 保持の補助 path であり、password field 表示変更の primary runtime path ではないため補助根拠として扱う。

<a id="差分解釈diff-interpretation"></a>

##### 差分解釈

| 観測した diff | 解釈 | Behavior Change との関連 | 信頼度 |
| --- | --- | --- | --- |
| `ShowSecretsSetting.java` が追加され、Change ID `417951523` が `@EnabledSince(CINNAMON_BUN)` で定義される。 | added behavior / changed condition | targetSdkVersion 37 以上で split setting を使う gate。 | High |
| `PasswordTransformationMethod` が `CompatChanges.isChangeEnabled(SPLIT_SHOW_PASSWORDS_TO_TOUCH_AND_PHYSICAL)` を確認し、touch / physical setting を分岐する。 | changed condition / gate | password field の実際の表示挙動が targetSdkVersion 37 と input source に依存する根拠。 | High |
| `shouldShowPhysicalInput()` の default が `HIDE`、`shouldShowTouchInput()` の default が `SHOW`。 | changed default | physical input device では既定で password characters を隠すという公式説明を裏付ける。 | High |
| `Settings.Secure` に `show_password_touch` / `show_password_physical` が追加される。 | added setting surface | 公式文書の new setting 名と一致する。 | High |

必要な解釈:
- Added behavior: touch / physical input ごとの show password setting と Change ID。
- Removed behavior: public API の削除は確認していない。
- Changed condition / gate: targetSdkVersion 37 以上かつ compat change enabled、さらに input source によって表示 policy が分岐。
- Changed default: physical input は default hide、touch input は default show。
- No behavior change found: 該当しない。

<a id="事実evidence"></a>

##### 事実

事実:
- 公式 Behavior Change 文書は、targetSdkVersion 37 以上のアプリで physical input device 使用中に `show_passwords_physical` setting が password field の全 characters に適用されると述べている。
- 公式文書は、`show_passwords_physical` の default がすべての password characters を隠すことだと述べている。
- 公式文書は、last-typed password character の表示は入力ミス確認を助けるが、external keyboard と large display では必要性が低く、覗き見リスクが高いと説明している。
- 公式文書は、touchscreen 使用時には `show_passwords_touch` setting が適用されると述べている。
- local `frameworks-base` には `android-16.0.0_r4` tag がある。
- local `frameworks-base` には `android-17.0.0_r1` tag がある。
- 調査時点で `frameworks-base` working tree は clean。
- AOSP では `SPLIT_SHOW_PASSWORDS_TO_TOUCH_AND_PHYSICAL = 417951523` が `@EnabledSince(CINNAMON_BUN)` として定義される。
- AOSP では physical input setting の default は `HIDE`、touch input setting の default は `SHOW`。

観察:
- 公式ページ種別は targetSdkVersion 37 以上向けである。
- この項目は targetSdkVersion 37 条件に加えて、physical input device / touchscreen の runtime condition を含む。
- standard password field を使うアプリでは platform behavior change として現れる可能性がある。
- custom password UI は platform setting と一致しない表示をしてしまう可能性がある。
- AOSP gate は targetSdkVersion 37 以上で デフォルト有効 であり、公式文書と一致する。
- input source 判定は `PhysicalInputSpan` によって password transformation path に伝達される。

仮説:
- Android 17 / targetSdkVersion 37 以上では、external keyboard など physical input device から password field へ入力した場合、最後の1文字表示が抑制される可能性が高い。
- touchscreen 入力では `show_passwords_touch` により、default では最後の1文字表示に近い policy が維持される。
- targetSdkVersion 36 のアプリでは compat change が デフォルト無効 のため、旧 `show_passwords` 相当の挙動が維持される。

結論:
- 公式文書と AOSP 根拠 が一致するため、primary classification は `TARGET_SDK_37_CONDITIONAL` とする。
- Android 17 / targetSdkVersion 37 以上で、password field に physical input device から入力する場合、default では最後の1文字も含めて非表示になる。

<a id="適用ゲート根拠applicability-gate-evidence"></a>

##### 適用ゲート根拠

- targetSdkVersion ゲート: `@EnabledSince(targetSdkVersion = Build.VERSION_CODES.CINNAMON_BUN)`。targetSdkVersion 37 以上で デフォルト有効。
- CompatChanges.isChangeEnabled / ChangeId: `CompatChanges.isChangeEnabled(ShowSecretsSetting.SPLIT_SHOW_PASSWORDS_TO_TOUCH_AND_PHYSICAL)`、Change ID `417951523`。
- @EnabledAfter / @EnabledSince / default state: `@EnabledSince(CINNAMON_BUN)`。targetSdkVersion 36 では デフォルト無効、37 以上では デフォルト有効。
- Build.VERSION / SDK_INT gate: Android 17 platform implementation として扱う。明示的な SDK_INT runtime gate は主根拠ではない。
- DeviceConfig / resources config: `Flags.splitShowPasswordsToTouchAndPhysical()` の flag guard があるが、Behavior Change の適用条件分類は compat change の default state に基づく。
- Permission/AppOps gate: 公式文書上は permission 条件なし。
- Manifest/property gate: なし。
- No gate found: 該当しない。
- ゲート結論: Android 17 上で targetSdkVersion 37 以上、かつ password field 入力時に split setting が適用される。physical input device では default hide。
- Reasoning from source context: `BaseKeyListener` が physical input span を付け、`PasswordTransformationMethod` が compat change と setting を確認する。

検索済み:
- `frameworks-base` checkout status。
- `android-16.0.0_r4` tag の存在。
- `android-17.0.0_r1` tag の存在。
- Change ID、targetSdkVersion ゲート、setting definition、physical input 判定、default values。

未検索:
- OEM / product config で `Flags.splitShowPasswordsToTouchAndPhysical()` がどう設定されるか。
- custom password field が platform setting を読むかどうか。

<a id="結論conclusion"></a>

#### 結論

公式文書は、Android 17 で targetSdkVersion 37 以上のアプリに対し、physical input device 使用時の password display policy として `show_passwords_physical` を適用し、default では全 password characters を隠すと説明している。主な影響は、password field、external keyboard、large display、custom password UI の組み合わせで発生する。

AOSP では `SPLIT_SHOW_PASSWORDS_TO_TOUCH_AND_PHYSICAL = 417951523` が `@EnabledSince(CINNAMON_BUN)` として定義され、`PasswordTransformationMethod` が `PhysicalInputSpan` と split settings を参照することを確認した。primary classification は `TARGET_SDK_37_CONDITIONAL`、confidence は High とする。

所有者の判断:
- 最終優先度: 人間による判断が必要
- 最終 severity: 人間による判断が必要
- リリース可否: 人間による判断が必要
- 顧客連絡の優先度: 人間による判断が必要
- 次に必要な人間の判断: password field / custom password UI の確認を targetSdkVersion 37 対応のどの優先度で顧客へ案内するかを判断する。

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
https://developer.android.com/about/versions/17/behavior-changes-17

セクション:
Hiding passwords from physical devices

ページ種別:
- Android 17 以上をターゲットにするアプリ

<a id="調査日investigation-date"></a>

##### 調査日

2026-06-18

<a id="信頼度confidence"></a>

##### 信頼度

- High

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

[関連要約](../../../summaries/target/privacy/hiding-passwords-physical-devices-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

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
| Android 17 / targetSdkVersion 36 | default では旧 `TEXT_SHOW_PASSWORD` 相当の挙動が維持される。 |
| Android 17 / targetSdkVersion 37 | physical input device 使用時に `show_passwords_physical` が適用されると公式文書は説明。 |
| Android 17 / targetSdkVersion 37 + 必須条件 | password field への external keyboard 等の入力で、default では全 password characters が hidden。 |

<a id="テストマトリクス"></a>

#### 検証の比較表

| 端末 OS | targetSdkVersion | 期待挙動 |
| --- | --- | --- |
| Android 16 | 36 | 単一の`TEXT_SHOW_PASSWORD` / `TextKeyListener.SHOW_PASSWORD`設定を使い、有効時は最後に入力した1文字を一時表示する従来path。 |
| Android 17 | 36 | `SPLIT_SHOW_PASSWORDS_TO_TOUCH_AND_PHYSICAL` は デフォルト無効。旧 path が維持される。 |
| Android 17 | 37 | physical input device 使用時、default では全 password characters が hidden。 |

#### 顧客向け説明

Android 17 では、targetSdkVersion 37 以上のアプリで外部キーボードなどの physical input device を使って password を入力する場合、最後に入力した文字も含めて password characters が既定で隠されます。大きな画面や外部キーボード環境では覗き見リスクが高いため、従来の入力確認用の一時表示とは別の policy が適用されます。

Android 17 AOSP tag `android-17.0.0_r1` では、`SPLIT_SHOW_PASSWORDS_TO_TOUCH_AND_PHYSICAL = 417951523` が `@EnabledSince(CINNAMON_BUN)` として定義されています。`PasswordTransformationMethod` は `PhysicalInputSpan` で physical input を判定し、physical input では default `HIDE` の `show_password_physical`、touch input では default `SHOW` の `show_password_touch` を参照します。

<a id="根拠evidence"></a>

#### 根拠

- 公式ドキュメント: https://developer.android.com/about/versions/17/behavior-changes-17
- 検証対象の原文: targetSdkVersion 37 以上のアプリで physical input device 使用中は `show_passwords_physical` が password field の全 characters に適用され、default では全 characters が hidden。touchscreen では `show_passwords_touch` が適用される。
- AOSP ファイル: `core/java/android/text/ShowSecretsSetting.java`, `core/java/android/text/method/PasswordTransformationMethod.java`, `core/java/android/text/method/BaseKeyListener.java`, `core/java/android/provider/Settings.java`, `packages/SettingsProvider/src/com/android/providers/settings/SettingsProvider.java`
- AOSP ソース文脈: Change ID、`@EnabledSince(CINNAMON_BUN)`、physical input span、touch / physical setting default を確認。
- 差分解釈: added behavior / changed condition / changed default。split setting 追加、targetSdkVersion 37 gate、physical input default hide。
- ゲート結論: Android 17 上で targetSdkVersion 37 以上、かつ password field への入力時に適用。physical input device では default で全文字非表示。

#### 再検証記録（2026-08-22）

- Android 17 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](hiding-passwords-physical-devices.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
