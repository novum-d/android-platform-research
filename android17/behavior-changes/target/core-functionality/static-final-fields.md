<a id="static-final-field-が変更不可に"></a>

# static finalフィールドの変更禁止

## 結論と対応

Android17/target37以上で、初期化済みstatic final fieldのreflection/JNI書換えが制限される。reflectionはIllegalAccessException、JNIはfatalとなり、System.setIn/out/err等の正式APIとdebug/redefinitionの例外を区別する。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- reflection/JNIでstatic finalを書き換える自社コード・SDK・テストhookを削除する。

### 主な未確認・制約

- 実機crash観測未実施。JNI debug/redefinitionは一般アプリ回避策にしない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Android17以上かつtargetSdkVersion37以上。ARTはtarget/sdkがSdkVersion::kB(36)以下なら従来動作を保持する。
- static final書換え、型別早期保護、write-protected fieldの特別処理、debugger例外。

### OS更新・targetSdkVersion・Compat条件

ArtField::IsUnmodifiable/GetTargetSdkVersion/GetSdkVersion、SdkVersion::kB以下の互換保持。Compat IDなし。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- reflection/JNIでstatic finalを書き換える自社コード・SDK・テストhookを削除する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-16.0.0_r4` の期待挙動: Android16r4にはArtField::IsUnmodifiableの同じ新判定はない。17のstatic-final全面禁止と区別し、従来のaccess制限やrecord等の例外まで無条件書換え可とは言わない。
- 比較先・旧target（36）の期待挙動: Android17/target36はIsSdkVersionSetAndAtMost(target,kB)の互換条件で新しいstatic-final保護から除外される。既存reflection access制限等は残る。
- 比較先・新target（37）の期待挙動: Android17/target37はOS C条件も満たすため、初期化済みstatic finalのreflection書換えはIllegalAccessException、通常JNI書換えはfatal。正式System.setIn/out/errやdebug/redefinition例外を分ける。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- 実機crash観測未実施。JNI debug/redefinitionは一般アプリ回避策にしない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Static final fields are now unmodifiable](https://developer.android.com/about/versions/17/behavior-changes-17#static-final-fields)
- 検証対象の説明: static final書換えはreflectionでIllegalAccessException、JNIではcrashになる。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/art` / `runtime/art_field-inl.h` — `ArtField::IsUnmodifiable / IsWriteProtected`。target<=B/OS<=Bの互換保持、static-finalの書換え禁止、型別・write-protected例外を決める共通判定。runtime OSとapp targetを分離。
- `platform/art` / `runtime/native/java_lang_reflect_Field.cc` — `ThrowIAEIfFieldIsNotOverwritable / Field_set`。Java reflection書換え入口が共通判定に従ってIllegalAccessExceptionを投げる経路。System.setIn/out/err等の正式更新経路とは区別。
- `platform/art` / `runtime/jni/jni_internal.cc` — `EnsureModifiable / SetStatic*Field`。JNIのstatic-field書換え入口からIsUnmodifiableを評価し、通常アプリはLOG(FATAL)となる。debug/redefinition例外も一般回避策にしない。

### 差分解釈

Android 16側の該当pathを明示diffし、Android 17で追加または更新された条件と比較した。

比較元で確認した挙動: Android16r4にはArtField::IsUnmodifiableの同じ新判定はない。17のstatic-final全面禁止と区別し、従来のaccess制限やrecord等の例外まで無条件書換え可とは言わない。

Android 17 r1 → r2で再確認した点: declaring_classの受け渡し方式変更等のART内部改修はあるが、target<=B保持、OS<=B保持、static最終判定、reflection/JNI失敗条件は維持。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「ArtField::IsUnmodifiable/GetTargetSdkVersion/GetSdkVersion、SdkVersion::kB以下の互換保持。Compat IDなし。」であり、分類 `TARGET_SDK_37_CONDITIONAL` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

実機crash観測未実施。JNI debug/redefinitionは一般アプリ回避策にしない。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

Android17/target37以上で、初期化済みstatic final fieldのreflection/JNI書換えが制限される。reflectionはIllegalAccessException、JNIはfatalとなり、System.setIn/out/err等の正式APIとdebug/redefinitionの例外を区別する。 信頼度はHigh。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 16 → Android 17
- 比較元タグ: `android-16.0.0_r4`
- 比較先タグ: `android-17.0.0_r2`
- 要約: [static finalフィールドの変更禁止の要約](../../../summaries/target/core-functionality/static-final-fields-summary.md)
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
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/api/current.txt
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/api/current.txt
```

#### `platform/art`

- 公式リモートURL: https://android.googlesource.com/platform/art
- チェックアウト先: `tmp/aosp-checkouts/art`
- 比較元タグ・解決済みコミット: `android-16.0.0_r4` → `1690c6912a7972c9e62c39b48c706de9b8b18b4a`
- 比較先タグ・解決済みコミット: `android-17.0.0_r2` → `17abc0efe3aaf5bf18abc9de2c3c9d01f7af84d2`
- 旧比較先タグ・解決済みコミット: `android-17.0.0_r1` → `b753cf97923c3695338d21466fa14c57b480a59a`
- 作業ツリーの変更リスク: 確認時clean。タグを明示し、作業ツリー差分を証拠に混ぜていない。
- 比較コマンド:

```sh
git -C tmp/aosp-checkouts/art diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- runtime/art_field-inl.h
git -C tmp/aosp-checkouts/art diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- runtime/art_field-inl.h
git -C tmp/aosp-checkouts/art diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- runtime/native/java_lang_reflect_Field.cc
git -C tmp/aosp-checkouts/art diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- runtime/native/java_lang_reflect_Field.cc
git -C tmp/aosp-checkouts/art diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- runtime/jni/jni_internal.cc
git -C tmp/aosp-checkouts/art diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- runtime/jni/jni_internal.cc
git -C tmp/aosp-checkouts/art diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- runtime/art_field.h
git -C tmp/aosp-checkouts/art diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- runtime/art_field.h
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
- static final field runtime write を行う自社コード / SDK の棚卸し優先度を判断する。

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `TARGET_SDK_37_CONDITIONAL` → `TARGET_SDK_37_CONDITIONAL`。信頼度: High → High。
- 今回の差分解釈: declaring_classの受け渡し方式変更等のART内部改修はあるが、target<=B保持、OS<=B保持、static最終判定、reflection/JNI失敗条件は維持。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

Android 17 では、Android 17 以上で動作し targetSdkVersion 37 以上のアプリが static final field を変更できなくなる、と公式 Behavior Change 文書は説明している。reflection で変更しようとすると `IllegalAccessException`、JNI の static field 書き換え API ではアプリ crash が発生するとされている。

影響を受けるのは、定数、feature flag、SDK 内部値、テスト用 hook などの static final field を実行時に書き換えるアプリや SDK である。ART では targetSdkVersion 37 以上かつ Android 17 以上で static final field が unmodifiable になり、reflection は `IllegalAccessException`、JNI の `SetStatic*Field()` は fatal path になる。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High

#### 最初に確認する対応候補

- static final field を reflection で変更している自社コードがないか確認する。

- JNI API で static final field を変更している native code がないか確認する。

- サードパーティ SDK に static final field の runtime override、hot patch、mocking、hooking が含まれていないか確認する。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- 2026-08-22の再検証では、実機観測を新規実施していない。

### 対象条件と影響

#### 分類スナップショット

主分類:
- TARGET_SDK_37_CONDITIONAL

公式文書からの初期適用条件判断:
- 公式文書は、Android 17 以上で動作し、かつ targetSdkVersion 37 以上のアプリに適用される変更として説明している。
- static final field を reflection または JNI で変更しようとする場合に影響するため、一次分類としては `TARGET_SDK_37_CONDITIONAL` が近い。
- 追加 checkout の `platform/art` と `platform/libcore` で、reflection / JNI の static final field write enforcement と targetSdkVersion / SDK gate を確認したため、確定分類は `TARGET_SDK_37_CONDITIONAL` とする。

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 17 に OS アップデートしただけで適用されるか | 原則 No | ART は `Runtime::Current()->GetTargetSdkVersion()` と `Runtime::Current()->GetSdkVersion()` を参照し、Android C / targetSdkVersion C 以上で static final を unmodifiable にする。 |
| targetSdkVersion 37 以上が必要か | Yes | ART test は `-Xtarget-sdk-version:31` と `-Xtarget-sdk-version:37` を比較し、target > 36 で failure を期待する。 |
| 追加の実行時条件があるか | ある | static final field を reflection または JNI で変更しようとする場合に問題化する。 |
| Compat Change ID が関係するか | 確認できず | ART の該当 enforcement は targetSdkVersion / SDK version gate で、compat ChangeId は確認できなかった。 |

#### 適用条件分類

適用される条件:
- [ ] Android 17 上の全アプリ（targetSdkVersion に依存しない）
- [ ] Android 17 以上で targetSdkVersion >= 37
- [x] targetSdkVersion >= 37, with additional runtime conditions
- [ ] Mainline / Google Play system update dependent
- [ ] API addition only, not a behavior change
- [ ] 追加根拠が必要

必要な実行時条件:
- Androidバージョン: 公式文書上は Android 17 以上。
- targetSdkVersion: 公式文書上は 37 以上。
- 端末・形態: 公式抜粋では条件なし。
- 権限・API・コンポーネント条件: reflection で static final field を変更する、または JNI API で static final field を変更する。
- アプリ・プロセス状態の条件: 公式抜粋では条件なし。

Compat framework:
- Change ID: 確認できず
- 変更名: 該当なし
- 既定状態: Android 17 / targetSdkVersion 37 以上で有効
- テスト時の切り替え可否: ART runtime option / targetSdkVersion test により確認可能

分類信頼度:
- High

分類根拠:
- 公式ドキュメントページ: `behavior-changes-17`
- 検証対象の適用条件文: Android 17+ で動作し、targetSdkVersion 37+ のアプリが対象。
- AOSPのtargetSdkVersion条件: `platform/art` の `ArtField::IsUnmodifiable()` と `test/2396-unmodifiable-final-fields` で確認。
- Compat frameworkの項目: 該当 ChangeId は確認できず。runtime targetSdkVersion / SDK version gate として実装されている。

#### 変更内容

公式文書上の変更点:
- Android 17 以上で動作し、targetSdkVersion 37 以上のアプリは static final field を変更できない。
- reflection による変更 attempt は `IllegalAccessException` になる。
- JNI API による変更 attempt はアプリ crash になる。

AOSP で確認した点:
- `platform/art` の `runtime/art_field-inl.h` に `ArtField::IsUnmodifiable()` が追加され、targetSdkVersion と SDK version を参照して static final field を unmodifiable と判断する。
- `runtime/native/java_lang_reflect_Field.cc` は `IsUnmodifiable()` の場合に `IllegalAccessException` を投げる。
- `runtime/jni/jni_internal.cc` は `SetStatic*Field()` 系で `EnsureModifiable()` を呼び、static final field の変更 attempt を検出する。
- `test/2396-unmodifiable-final-fields` は `-Xtarget-sdk-version:31` と `-Xtarget-sdk-version:37` を比較し、target > 36 で static final write が失敗することを確認する。

##### 適用条件

公式文書と ART evidence から、Android 17 以上、targetSdkVersion 37 以上、かつ static final field を変更しようとする場合に影響する。確定分類は `TARGET_SDK_37_CONDITIONAL` とする。

###### OS アップデート時の挙動

- Android 17 にアップデートしただけで適用されるか: 原則 No。ART は targetSdkVersion 36 以下に互換性維持 path を持つ。
- targetSdkVersion に依存しない根拠: なし。公式文書は targetSdkVersion 37 以上を明示している。
- Android 16 以前での挙動: ART の Android 16 tag には `test/2396-unmodifiable-final-fields` と汎用 static final unmodifiable gate がない。

###### targetSdkVersion 37 以上での挙動

- targetSdkVersion 37 以上で適用されるか: Yes。ART test と `Runtime::Current()->GetTargetSdkVersion()` gate で確認。
- Android 17 以外で targetSdkVersion 37 にした場合の挙動: 未確認。公式文書は Apps running on Android 17 or higher を条件にしているため、Android 17 platform behavior として扱う。
- opt-out / temporary override の有無: compat ChangeId は確認できない。debuggable runtime では未初期化 static final field を JNI で設定できる例外 test がある。

###### その他の条件

- 端末・形態: 公式抜粋では条件なし。
- permission: 公式抜粋では条件なし。
- API usage: reflection または JNI で static final field を変更しようとすること。
- manifest attribute: 未確認。
- component boundary: アプリコード、自社ライブラリ、サードパーティ SDK、native code のいずれでも static final field 変更 attempt があれば影響し得る。

#### 影響分析

##### 影響を受けるアプリ

影響を受ける可能性があるアプリ:
- targetSdkVersion 37 以上への更新を予定しているアプリ。
- reflection で static final field を書き換える自社コードを持つアプリ。
- JNI で static final field を書き換える native code を持つアプリ。
- feature flag、SDK 内部定数、build-time constant、テスト用 override、互換性回避のために static final field を実行時に変更しているアプリまたは SDK。
- 古いアプリや古い SDK で、private API / SDK 内部値 / feature flag を reflection で差し替える実装を残しているアプリ。
- 古い instrumentation、hot patch、mocking、hooking、diagnostics 系 SDK を組み込んでいるアプリ。

##### 影響を受けにくいアプリ

影響が限定的と考えられるケース:
- static final field を読み取るだけで変更しないアプリ。
- reflection や JNI による static final field 書き換えを行っていないアプリ。
- targetSdkVersion 37 へ上げないアプリ。

#### 顧客影響

##### 影響度

- 人間による判断が必要

※ 最終 severity / priority は人間が判断する。このレポートでは確定しない。

##### ビジネス影響

- ユーザー影響: 該当コードパスが実行されると、reflection では例外処理漏れによる機能停止や crash、JNI では直接 crash が発生する可能性がある。
- 運用影響: サードパーティ SDK や native library が原因の場合、アプリ側で検出しにくく、SDK vendor への確認や更新が必要になる可能性がある。
- 開発影響: targetSdkVersion 37 更新前に reflection / JNI field write の棚卸し、代替設計、Android 17 テストが必要。

#### サービス影響例

このセクションは、公式文書と AOSP 根拠 から導いた「起こりうる影響例」を記録する。特定サービスで実際に発生確認した事実ではない。

<a id="例1-firebase-remote-config--launchdarkly-を使う-feature-flag-周辺実装"></a>

##### 例1: Firebase Remote Config / LaunchDarkly を使う 機能フラグ周辺の実装

- 具体サービス例: Firebase Remote Config、LaunchDarkly、Optimizely Feature Experimentation を利用するアプリの独自 adapter / debug tool。
- 影響を受ける実装パターン: `static final` fields を reflection / Unsafe / instrumentation で書き換える実装。
- 発生条件: Android 17 / targetSdkVersion 37 で `static final` fields が unmodifiable と扱われる場合。
- ユーザーに見える症状: feature flag が切り替わらない、debug menu の変更が反映されない、初期化時に例外が出る可能性。
- 技術的に起きていること: 本来 immutable な `static final` constant を runtime に差し替える処理が拒否され、fallback なしなら初期化失敗や機能停止につながる。
- 開発・運用への影響: runtime patching 前提の設定更新、テスト環境の差し替え、SDK initialization の見直しが必要になる可能性。
- 対応候補: mutable holder / DI / build-time config に移行し、`static final` 直接変更を避ける。
- 根拠: 公式 Behavior Change statement と ART / libcore evidence。
- 信頼度: 高
- 注意: 上記サービス本体で発生確認した事実ではない。実際の影響は、アプリ側または周辺 SDK が `static final` field を実行時変更しているかに依存する。

##### 例2: Mockito / MockK / Robolectric を使う Android テスト基盤

- 具体サービス例: Mockito、MockK、Robolectric、社内 E2E test runner を使う大規模 Android アプリの検証 pipeline。
- 影響を受ける実装パターン: production code の `static final` constant を test runtime で書き換える test utility。
- 発生条件: targetSdkVersion 37 の test build / app process で static final mutation が拒否される場合。
- ユーザーに見える症状: 直接の本番ユーザー影響は限定的だが、テスト失敗により release validation が詰まる可能性。
- 技術的に起きていること: test double / instrumentation が constant を直接書き換える設計だと、Android 17 の runtime 制限で例外または native crash になる。
- 開発・運用への影響: test fixture、mocking strategy、CI の Android 17 対応が必要になる可能性。
- 対応候補: constructor injection、interface abstraction、test-only build variants に移行する。
- 根拠: 公式 statement と ART / libcore evidence。
- 信頼度: 高
- 注意: 上記 framework で一律に発生するという意味ではない。実サービス障害ではなく、該当する test utility / instrumentation pattern がある場合の開発・検証 pipeline への影響例。

### 対応と検証

#### 対応候補

<a id="必須対応must"></a>

##### 必須対応

- static final field を reflection で変更している自社コードがないか確認する。
- JNI API で static final field を変更している native code がないか確認する。
- サードパーティ SDK に static final field の runtime override、hot patch、mocking、hooking が含まれていないか確認する。
- targetSdkVersion 37 更新前に Android 17 device / emulator で該当機能をテストする。

<a id="推奨対応recommended"></a>

##### 対応候補

- static final field の実行時変更に依存しない設計へ移行する。
- 設定値や feature flag は mutable な設定 API、dependency injection、設定ファイル、server-side config などに移す。
- reflection failure を crash にしないため、例外処理と fallback を確認する。
- native library / SDK を Android 17 対応版に更新する。

<a id="任意対応optional"></a>

##### 任意対応

- 実機 / emulator で exception type、JNI crash log、targetSdkVersion 36 / 37 の差を確認する。
- テスト用の static final override がある場合、test-only mechanism と production code を分離する。

#### 検証方法

##### 検証マトリクス

| 端末 OS | targetSdkVersion | Compat flag | 期待される挙動 |
| --- | --- | --- | --- |
| Android 16 | 36 | default | Android 16 baseline。汎用 static final unmodifiable gate はない。 |
| Android 17 | 36 | default | ART gate により互換 path。 |
| Android 17 | 37 | default | static final field 変更が拒否される。reflection は `IllegalAccessException`、JNI は app crash。 |
| Android 17 | 36 | force-enabled（利用可能な場合） | 該当なし。Compat ChangeId ではなく ART runtime gate。 |
| Android 17 | 37 | force-disabled（利用可能な場合） | 該当なし。Compat ChangeId ではなく ART runtime gate。 |

##### 手順

- targetSdk変更: test app を targetSdkVersion 36 と 37 で build し、Android 17 上の挙動差を確認する。
- Compat framework コマンド: 該当なし。AOSP 根拠 上は compat ChangeId ではなく ART runtime gate。
- テスト方法: static final field を reflection で変更する最小再現コードと、JNI で変更する最小 native test を用意する。
- 再現手順: Android 17 上で targetSdkVersion 36 / 37 の両 APK を実行し、reflection の例外種別、JNI crash、stack trace、compat flag 有無を比較する。
- 期待結果: targetSdkVersion 37 では static final field 変更が拒否される。targetSdkVersion 36 では互換 path により旧挙動が維持される。

### 調査の根拠

#### 公式ドキュメント確認

<a id="原文statement"></a>

##### 原文

Page title:
- Behavior changes: Apps targeting Android 17 or higher

Page URL:
- https://developer.android.com/about/versions/17/behavior-changes-17

ページ種別:
- apps targeting Android 17

Section title:
- Static final fields are now unmodifiable

検証対象の原文:

> cannot change static final fields

提供された公式文書の抜粋は、Android 17 以上で動作し API level 37 以上を対象とするアプリは static final field を変更できないと説明している。また、reflection による試行では `IllegalAccessException` が発生し、`SetStaticLongField()` など JNI による試行ではアプリが crash すると説明している。

##### 解釈

この変更は、static final field を実行時に変更する実装パターンを禁止する互換性変更である。公式文書は OS 条件として Android 17 以上、targetSdkVersion 条件として 37 以上を明示している。

開発者への意味は、Java/Kotlin reflection や JNI を使って static final field を後から変更する実装が、targetSdkVersion 37 更新後に失敗する可能性があるということ。通常の field 読み取りや、static final field を変更しない通常の public API 利用は、この文言だけでは影響対象とは言えない。

#### AOSP 調査

<a id="checkout-状態"></a>

##### チェックアウト状態

根拠を採用する前に確認したコマンド:

```bash
git -C frameworks-base status --short
git -C frameworks-base tag --list android-16.0.0_r4
git -C frameworks-base tag --list 'android-17*'
```

結果:
- `frameworks-base` working tree: 調査時点で clean。
- 比較元タグ: `android-16.0.0_r4` exists.
- 比較先タグ: `android-17.0.0_r1` exists.

根拠上の制約:
- `frameworks-base` では明示的な tag 比較と symbol 検索を実施したが、static final field write enforcement の直接実装、targetSdkVersion ゲート、Compat Change ID は確認できなかった。
- `tmp/aosp-checkouts/art` と `tmp/aosp-checkouts/libcore` に `platform/art` / `platform/libcore` の Android 16 / Android 17 tag を取得し、runtime / reflection / JNI evidence を確認した。
- 広域の `frameworks-base` tag diff では rename detection が skipped される警告が出たため、`--no-renames` と runtime / JNI / reflection 周辺 path 限定で再確認した。`NativeZygoteProcess`、`AndroidRuntime`、`core/java/android/os` には多数の差分があるが、reflection `Field.set*()` または JNI `SetStatic*Field()` の static final write enforcement は確認できなかった。
- この制約は解消済み。AOSP-backed conclusion は High confidence とする。

##### 関連ファイル

追加 checkout で確認:
- `platform/art/runtime/art_field-inl.h`
- `platform/art/runtime/art_field.h`
- `platform/art/runtime/native/java_lang_reflect_Field.cc`
- `platform/art/runtime/jni/jni_internal.cc`
- `platform/art/test/2396-unmodifiable-final-fields`
- `platform/art/test/2400-setstaticfield-uninitialized`
- `platform/libcore/luni/src/test/java/libcore/java/lang/reflect/FieldTest.java`

##### 確認したソース文脈

`frameworks-base` の Android 17 tag では直接実装はない。実装本体は ART / libcore 側で確認した。

| ファイル / シンボル | Android 16 基準挙動 | Android 17 挙動 | このコードパスを根拠にする理由 |
| --- | --- | --- | --- |
| `frameworks-base` / `core` / `packages` の static final / reflection / JNI 関連検索 | 関連 gate 未確認 | 関連 gate 未確認 | enforcement 実装が `frameworks-base` にあるかを確認したが、直接 evidence は見つからなかった。 |
| `ArtField::IsUnmodifiable()` | 汎用 static final target 37 gate なし | targetSdkVersion / SDK version を見て static final field を unmodifiable と判断 | reflection / JNI 双方が参照する enforcement 判断。 |
| `java_lang_reflect_Field.cc` | `IsMonotonic` / write-protected 中心 | `IsUnmodifiable()` なら `IllegalAccessException` を投げる | 公式文書の reflection failure path。 |
| `jni_internal.cc` / `SetStatic*Field()` | static final の汎用変更検出なし | `EnsureModifiable()` を呼び、変更 attempt を検出 | 公式文書の JNI crash / fatal path。 |
| `test/2396-unmodifiable-final-fields` | なし | target 31 と 37 を比較し、target > 36 で static final write failure を期待 | targetSdkVersion ゲートの test evidence。 |

必須記入項目:
- 入口 / 呼出元: Java reflection field write と JNI static field write。
- 関連クラス・サービスの責務: ART / libcore の reflection / JNI / runtime enforcement 層。
- アプリAPI・システムイベントから変更箇所への経路: app code -> reflection `Field.set*()` または JNI `SetStatic*Field()` -> ART runtime modifiability check。
- 除外した無関係なコードパス: `core/api/current.txt` の多数の `public static final` API entries は単なる API surface 定義であり、runtime write enforcement ではないため除外。

##### 差分解釈

| 確認した差分 | 解釈 | 挙動変更との関係 | 信頼度 |
| --- | --- | --- | --- |
| `frameworks-base` で関連 gate が見つからない | no behavior change found in frameworks-base scope | 実装本体は ART / runtime 側にあるため、frameworks-base 単体では根拠にならない。 | 高 |
| `ArtField::IsUnmodifiable()` | changed condition / gate | targetSdkVersion 36 以下を互換扱いし、Android C / targetSdkVersion C 以上で static final field を unmodifiable とする。 | 高 |
| `java_lang_reflect_Field.cc` | added enforcement path | reflection write attempt を `IllegalAccessException` に変換する。 | 高 |
| `jni_internal.cc` / `SetStatic*Field()` | added enforcement path | JNI static field write attempt に modifiability check を適用する。 | 高 |

必須分類:
- Added behavior: reflection / JNI の static final field write rejection。
- Removed behavior: targetSdkVersion 37 以上での static final field runtime write の互換許容。
- Changed condition / gate: Android C / targetSdkVersion C 以上で enforcement。
- Changed default: targetSdkVersion 37 以上では static final field が初期化後 unmodifiable。
- No behavior change found: `frameworks-base` scope では該当。ただし platform 全体の evidence は ART / libcore で確認済み。

##### 事実

事実:
- 公式 Behavior Change 文書は、Android 17 以上で動作し targetSdkVersion 37 以上のアプリが static final field を変更できないと述べている。
- 公式文書は、reflection で static final field を変更しようとすると `IllegalAccessException` が発生すると述べている。
- 公式文書は、JNI API で static final field を変更しようとするとアプリが crash すると述べている。
- ローカル `frameworks-base` には `android-16.0.0_r4` タグがある。
- ローカル `frameworks-base` には `android-17.0.0_r1` タグがある。
- 調査時点で `frameworks-base` working tree は clean。
- `frameworks-base` 内の static final / reflection / JNI / compat 関連検索では、この Behavior Change に対応する直接 gate は確認できなかった。
- repo root には `art` checkout が存在しなかった。

観察:
- 公式ページ種別と原文は targetSdkVersion 37 以上の変更を示している。
- 原文は Android 17 以上という OS 条件も明示している。
- static final field を変更しようとする reflection / JNI usage が追加条件になる。
- `frameworks-base` では、実装が本当に targetSdkVersion 37 gate で制御されているかは未確認。
- Compat framework entry の有無も未確認。

仮説:
- 実機では ART test と同様に、targetSdkVersion 36 以下では互換 path が維持される。
- サードパーティ SDK の reflection / JNI write path が初期化時に実行される場合、targetSdkVersion 37 更新直後に顕在化しやすい。

結論:
- Android 17 以上かつ targetSdkVersion 37 以上で static final field write が拒否される。
- AOSP 根拠 は ART / libcore にあり、確定分類は `TARGET_SDK_37_CONDITIONAL`、Confidence は High。

##### 適用ゲート根拠

- targetSdkVersion 適用ゲート: `ArtField::IsUnmodifiable()` が `Runtime::Current()->GetTargetSdkVersion()` を参照する。
- CompatChanges.isChangeEnabled / ChangeId: 該当 ChangeId は確認できない。runtime targetSdkVersion / SDK version gate として実装されている。
- @EnabledAfter / @EnabledSince / default state: N/A。
- Build.VERSION / SDK_INT 適用ゲート: `Runtime::Current()->GetSdkVersion()` を参照し、Android C 以上で static final を unmodifiable と扱う。
- DeviceConfig / resources config: 該当なし。
- Permission/AppOps 適用ゲート: 該当なし。
- Manifest/property 適用ゲート: 未確認。
- 適用ゲート未検出: `frameworks-base` scope では該当。ただし platform 全体の gate は ART で確認済み。
- 適用ゲートの結論: Android 17 runtime かつ targetSdkVersion 37 以上。
- ソース文脈からの推論: `frameworks-base` には該当 path がなく、ART / runtime 側の reflection / JNI enforcement 実装が主調査対象と推定。

確認済み:
- `frameworks-base` checkout status。
- `android-16.0.0_r4` tag の存在。
- `android-17.0.0_r1` tag の存在。
- `frameworks-base` 内の static final / reflection / JNI / compat 関連検索。
- repo root の `art` checkout 有無。

追加確認候補:
- 実機 / emulator での reflection exception stack trace。
- JNI fatal path のログ形式。

理由:
- 顧客向けには実機でのログ・例外形状まで確認できると troubleshooting 情報として有用なため。

#### 結論

公式文書は、Android 17 以上で動作し targetSdkVersion 37 以上のアプリが static final field を変更できなくなると説明している。主な互換性リスクは、reflection または JNI で static final field を実行時に書き換えるコードである。

AOSP 根拠 は `frameworks-base` ではなく ART / libcore にあり、`ArtField::IsUnmodifiable()`、reflection path、JNI path、ART test で確認できた。確定分類は `TARGET_SDK_37_CONDITIONAL`、信頼度は High とする。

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
https://developer.android.com/about/versions/17/behavior-changes-17

セクション:
Static final fields are now unmodifiable

ページ種別:
- Apps targeting Android 17 or higher

##### 調査日

2026-06-10

##### 信頼度

- High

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
- static final field runtime write を行う自社コード / SDK の棚卸し優先度を判断する。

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


###### `platform/art`

- AOSPプロジェクト: `platform/art`
- 公式リモートURL: `https://android.googlesource.com/platform/art`
- チェックアウト先: `tmp/aosp-checkouts/art/`
- 作業ツリー: 展開中
- 比較元タグ / 解決済みコミット: `android-16.0.0_r4` / `1690c6912a7972c9e62c39b48c706de9b8b18b4a`
- 比較先タグ / 解決済みコミット: `android-17.0.0_r1` / `b753cf97923c3695338d21466fa14c57b480a59a`
- 比較コマンド: `git -C tmp/aosp-checkouts/art diff --no-renames --name-only android-16.0.0_r4 android-17.0.0_r1`
- 作業ツリーの変更リスク・制約: 部分クローンの working tree 展開中。根拠は解決済みタグの object 比較だけを使用し、展開途中のファイルを含めない。


###### `platform/libcore`

- AOSPプロジェクト: `platform/libcore`
- 公式リモートURL: `https://android.googlesource.com/platform/libcore`
- チェックアウト先: `tmp/aosp-checkouts/libcore/`
- 作業ツリー: 展開中
- 比較元タグ / 解決済みコミット: `android-16.0.0_r4` / `1c599b67bcd3de5c50c79d0622e40b6de99b4cb4`
- 比較先タグ / 解決済みコミット: `android-17.0.0_r1` / `4ebfb391ee0109d16abe6e2bc965724b940928c5`
- 比較コマンド: `git -C tmp/aosp-checkouts/libcore diff --no-renames --name-only android-16.0.0_r4 android-17.0.0_r1`
- 作業ツリーの変更リスク・制約: 部分クローンの working tree 展開中。根拠は解決済みタグの object 比較だけを使用し、展開途中のファイルを含めない。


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

[関連要約](../../../summaries/target/core-functionality/static-final-fields-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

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
| Android 17 / targetSdkVersion 36 | 互換性維持。ART gate により旧挙動。 |
| Android 17 / targetSdkVersion 37 | static final field 変更が拒否される。 |
| Android 17 / targetSdkVersion 37 + 必須条件 | reflection では `IllegalAccessException`、JNI では app crash の可能性がある。 |

<a id="テストマトリクス"></a>

#### 検証の比較表

| 端末 OS | targetSdkVersion | 期待挙動 |
| --- | --- | --- |
| Android 16 | 36 | Android 16 baseline。static final field write は互換的に許容される可能性がある。 |
| Android 17 | 36 | ART gate により旧挙動。 |
| Android 17 | 37 | static final field 変更が拒否される。 |

#### 顧客向け説明

Android 17 では、targetSdkVersion 37 以上のアプリに対して static final field の実行時変更が禁止される予定です。reflection で変更しようとした場合は `IllegalAccessException`、JNI API で変更しようとした場合はアプリ crash になると公式文書は説明しています。自社コードだけでなく、組み込み SDK や native library が static final field を書き換えていないか確認する必要があります。

ART runtime の実装では targetSdkVersion 36 以下を互換扱いし、Android 17 / targetSdkVersion 37 以上で static final field を unmodifiable として扱います。

#### 根拠

- 公式ドキュメント: https://developer.android.com/about/versions/17/behavior-changes-17
- 検証対象の原文: Android 17+ で動作し targetSdkVersion 37+ のアプリは static final field を変更できない。reflection では `IllegalAccessException`、JNI では crash。
- AOSP ファイル: `tmp/aosp-checkouts/art/runtime/art_field-inl.h`
- AOSP ファイル: `tmp/aosp-checkouts/art/runtime/native/java_lang_reflect_Field.cc`
- AOSP ファイル: `tmp/aosp-checkouts/art/runtime/jni/jni_internal.cc`
- AOSP test: `tmp/aosp-checkouts/art/test/2396-unmodifiable-final-fields`
- AOSP ソース文脈: app code -> reflection `Field.set*()` または JNI `SetStatic*Field()` -> ART runtime modifiability check。
- 差分解釈: static final field を初期化後 unmodifiable とし、targetSdkVersion 36 以下では互換性維持する changed condition。
- 適用ゲートの結論: Android 17 runtime かつ targetSdkVersion 37 以上。

#### 再検証記録（2026-08-22）

- Android 17 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](static-final-fields.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
