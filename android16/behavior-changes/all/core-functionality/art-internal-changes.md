<a id="art-internal-changes-調査レポート"></a>

# ART内部の変更 調査レポート

## 結論と対応

ART内部構造依存はAndroid16だけでなくARTのGoogle Play system updateを受ける旧OSでも壊れ得る。 ART内部定義・APEX構成が更新。hiddenapiの内部bit/precedenceなどを再比較したが、個別app/SDKの破損とは同一視しない。

- 主分類: MAINLINE_OR_PLAY_SYSTEM_UPDATE
- 信頼度: High
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- app code と third-party dependencies に hidden API / non-SDK / ART internal usage がないか棚卸しする。
- known issues に掲載された HiddenApiBypass / FlyCore before `v2025.0224.1629` を含まないか確認する。
- runtime hooking / hotfix / instrumentation / profiling / monitoring / anti-tamper SDK は Android 16 と updated ART module device で個別に検証する。

### 主な未確認・制約

- ARTの実配信バージョンは端末・配信経路・Google Playシステム更新の状態に依存し、AOSPタグだけでは確定できない。個別ライブラリの影響もバージョンと利用経路ごとの確認が必要である。
- 顧客SDKのhook/reflection/JNI内部依存の実装と製品ART module・パフォーマンスは未測定。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Android12以上のARTモジュール更新を含む。プラットフォーム版だけで適用可否を決めない。 updatable ART APEX/moduleの配信状態。Android16 OS/target36単独では適用を決めず、対応過去OSのmodule更新も区別。

### OS更新・targetSdkVersion・Compat条件

updatable ART APEX/moduleの配信状態。Android16 OS/target36単独では適用を決めず、対応過去OSのmodule更新も区別。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- app code と third-party dependencies に hidden API / non-SDK / ART internal usage がないか棚卸しする。
- known issues に掲載された HiddenApiBypass / FlyCore before `v2025.0224.1629` を含まないか確認する。
- runtime hooking / hotfix / instrumentation / profiling / monitoring / anti-tamper SDK は Android 16 と updated ART module device で個別に検証する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-15.0.0_r36` の期待挙動: Android 15 r36のARTは更新可能なAPEXとして構成され、hidden APIの公開・非公開・ドメイン属性などを内部定義で管理する。非公開の構造体や内部ビット表現へ依存するアプリ・ライブラリは、その実装とARTモジュールの版に依存する。
- 比較先・旧target（35）の期待挙動: Android 16 r4／targetSdkVersion 35でも、配信されるARTが変われば内部構造の変更を受ける。確認したhidden API内部定義はr36と異なるが、特定アプリの故障や性能向上は未測定。OS版だけでなく実際のARTモジュール版を確認する。
- 比較先・新target（36）の期待挙動: Android 16 r4／targetSdkVersion 36でも、モジュール更新による内部依存のリスクは35と同じ。各hidden APIに別のtarget条件はあり得るが、ART内部変更全体をtarget36専用の単一ゲートとしては扱わない。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- ARTの実配信バージョンは端末・配信経路・Google Playシステム更新の状態に依存し、AOSPタグだけでは確定できない。個別ライブラリの影響もバージョンと利用経路ごとの確認が必要である。
- 顧客SDKのhook/reflection/JNI内部依存の実装と製品ART module・パフォーマンスは未測定。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [ART internal changes](https://developer.android.com/about/versions/16/behavior-changes-all#art-changes)
- 検証対象の説明: ART内部構造依存はAndroid16だけでなくARTのGoogle Play system updateを受ける旧OSでも壊れ得る。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/art` / `build/apex/Android.bp` — `name: "com.android.art|updatable: true|min_sdk_version`。ARTがupdatable APEX/moduleで配信される境界。
- `platform/art` / `libartbase/base/hiddenapi_flags.h` — `enum class DomainApi|kCorePlatformApi|kUnsupported|kSdk`。hidden API内部構造がタグ間で変更される例。全appでの破損や特定SDKの実影響を意味しない。

### 差分解釈

ART内部定義・APEX構成が更新。hiddenapiの内部bit/precedenceなどを再比較したが、個別app/SDKの破損とは同一視しない。

比較元で確認した挙動: Android 15 r36のARTは更新可能なAPEXとして構成され、hidden APIの公開・非公開・ドメイン属性などを内部定義で管理する。非公開の構造体や内部ビット表現へ依存するアプリ・ライブラリは、その実装とARTモジュールの版に依存する。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「updatable ART APEX/moduleの配信状態。Android16 OS/target36単独では適用を決めず、対応過去OSのmodule更新も区別。」であり、分類 `MAINLINE_OR_PLAY_SYSTEM_UPDATE` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

ARTの実配信バージョンは端末・配信経路・Google Playシステム更新の状態に依存し、AOSPタグだけでは確定できない。個別ライブラリの影響もバージョンと利用経路ごとの確認が必要である。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

ART内部構造依存はAndroid16だけでなくARTのGoogle Play system updateを受ける旧OSでも壊れ得る。 ART内部定義・APEX構成が更新。hiddenapiの内部bit/precedenceなどを再比較したが、個別app/SDKの破損とは同一視しない。 信頼度はHigh。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 15 → Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 要約: [ART内部の変更 調査レポートの要約](../../../summaries/all/core-functionality/art-internal-changes-summary.md)
- 詳細な再検証記録: [全件台帳](../../../analysis/REVALIDATION_2026-12-08.md)、[コマンド・出力指紋](../../../analysis/REVALIDATION_2026-12-08.json)

### AOSP証拠ワークスペース

ローカル作業ツリーを証拠には使用せず、以下の明示タグを使用した。パスが移管された場合はprojectをまたいだ比較を分けて記録する。

#### `platform/art`

- 公式リモートURL: https://android.googlesource.com/platform/art
- チェックアウト先: `tmp/aosp-checkouts/art`
- 比較元タグ・解決済みコミット: `android-15.0.0_r36` → `795d594fd825385562da6b089ea9b2033f3abf5a`
- 比較先タグ・解決済みコミット: `android-16.0.0_r4` → `1690c6912a7972c9e62c39b48c706de9b8b18b4a`
- 作業ツリーの変更リスク: 確認時clean。タグを明示し、作業ツリー差分を証拠に混ぜていない。
- 比較コマンド:

```sh
git -C tmp/aosp-checkouts/art diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- build/apex/Android.bp
git -C tmp/aosp-checkouts/art diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- libartbase/base/hiddenapi_flags.h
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
- 分類: `MAINLINE_OR_PLAY_SYSTEM_UPDATE` → `MAINLINE_OR_PLAY_SYSTEM_UPDATE`。信頼度: High → High。
- 今回の差分解釈: ART内部定義・APEX構成が更新。hiddenapiの内部bit/precedenceなどを再比較したが、個別app/SDKの破損とは同一視しない。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

Android 16 には ART の最新更新が含まれる。これらは runtime performance 改善や Java feature support を含むが、ART internal structures に依存する app code / library / SDK は Android 16 で動かなくなる可能性がある。

この変更は targetSdkVersion 36 化だけの影響ではない。さらに、ART は Mainline / Google Play System Update で配信されるため、Android 16 端末だけでなく Android 12 / API 31 以上の端末でも、ART module update により同種の互換性リスクが発生し得る。

通常の public Android SDK / Java / Kotlin API のみを使うアプリは低リスクである。一方、hidden API reflection、JNI での runtime 内部前提、bytecode instrumentation、hooking、hotfix、anti-tamper、profiling / monitoring SDK などは重点的に確認する必要がある。

- 主分類: `MAINLINE_OR_PLAY_SYSTEM_UPDATE`
- 信頼度: High

#### 最初に確認する対応候補

- app code と third-party dependencies に hidden API / non-SDK / ART internal usage がないか棚卸しする。

- known issues に掲載された HiddenApiBypass / FlyCore before `v2025.0224.1629` を含まないか確認する。

- runtime hooking / hotfix / instrumentation / profiling / monitoring / anti-tamper SDK は Android 16 と updated ART module device で個別に検証する。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- ARTの実配信バージョンは端末・配信経路・Google Playシステム更新の状態に依存し、AOSPタグだけでは確定できない。個別ライブラリの影響もバージョンと利用経路ごとの確認が必要である。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- `MAINLINE_OR_PLAY_SYSTEM_UPDATE`

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 16 に OS アップデートしただけで適用されるか | Yes, Android 16 platform image に含まれる ART 更新として適用され得る。 | 公式 all apps ページは Android 16 が最新 ART updates を含むと説明している。 |
| targetSdkVersion 36 以上が必要か | No | 公式文書は targetSdkVersion 条件を述べず、AOSP `art` / `libcore` の module 実装更新にも targetSdkVersion 36 固有 gate は確認できない。 |
| Android 12+ 端末にも影響し得るか | Yes | 公式文書は Google Play System updates により Android 12 / API 31 以上にも ART improvements が提供されると説明している。AOSP でも `com.android.art` APEX module として ART / libcore boundary を確認した。 |
| 追加の実行時条件があるか | Yes | app code または依存 library / SDK が ART internal structures、non-SDK interfaces、hidden API、unsupported reflection / JNI / runtime layout assumptions に依存する場合。public API のみを使う通常アプリは低リスク。 |
| Compat Change ID が関係するか | No, this Behavior Change 全体を切り替える compat Change ID は確認できない。 | Android 16 compat framework 公式一覧に ART internal changes 固有の toggle は見つからない。hidden API enforcement 内には既存の internal compat IDs があるが、本項目全体の opt-out ではない。 |

<a id="適用条件分類applicability-classification"></a>

#### 適用条件分類

適用される条件:
- [ ] OS update / all apps on Android 16 regardless of targetSdkVersion
- [ ] targetSdkVersion >= 36 on Android 16+
- [ ] targetSdkVersion >= 36, with additional runtime conditions
- [x] Mainline / Google Play system update dependent
- [ ] API addition only, not a behavior change
- [ ] Unknown / needs more evidence

必要な実行時条件:
- Androidバージョン: Android 16、または Android 12+ で ART Mainline module が更新された device。
- targetSdkVersion: 条件なし。35 と 36 の差は本項目の主要 gate ではない。
- 端末・形態: 条件なし。ただし Google Play System Update / ART APEX update の配信状態に依存する。
- 権限・API・コンポーネント条件: public API のみなら低リスク。ART internals / non-SDK / hidden API / JNI runtime assumptions / bytecode instrumentation などに依存する場合にリスクがある。
- アプリ・プロセス状態の条件: app startup、class loading、reflection、JNI、dynamic loading、profiling / tracing / hooking SDK 初期化など。

Compat framework:
- 本 Behavior Change 全体を force-enable / force-disable する Android 16 compat Change ID は確認できない。
- `runtime/hidden_api.cc` には `kHideMaxtargetsdkPHiddenApis` (`149997251`)、`kHideMaxtargetsdkQHiddenApis` (`149994052`)、`kAllowTestApiAccess` (`166236554`) など hidden API enforcement 用の internal compat checks がある。
- これらは non-SDK / hidden API enforcement の一部であり、ART Mainline update 全体の opt-out ではない。

分類信頼度:
- High

分類根拠:
- 公式文書ページ: `behavior-changes-all` の ART internal changes。
- 適用条件の公式記述: Android 16 に ART updates が含まれ、Google Play System updates により Android 12+ にも提供される。
- AOSP module boundary: `com.android.art` APEX、`art-bootclasspath-fragment`、ART / libcore module boundary。
- AOSPのtargetSdkVersion条件: 本項目全体を targetSdkVersion 36 に限定する gate は見つからない。

<a id="変更内容what-changed"></a>

#### 変更内容

##### 変更点

- ART / libcore は `com.android.art` APEX module として構成される。Android 16 tag では `art` repo の `runtime`、`libdexfile`、`libartbase`、`artd`、`libartpalette`、`compiler` などに大規模差分がある。
- `libcore` repo では `api/current.txt`、`dalvik/system`、`java.lang`、`java.lang.invoke`、`java.nio.file`、`java.util.concurrent` などに差分がある。追加 Java feature support の一部は public API surface にも現れる。
- hidden API enforcement の実装は `runtime/hidden_api.cc` と `libartbase/base/hiddenapi_flags.h` にあり、reflection / JNI / linking / check 経路で non-SDK access を判定する。
- ART module は platform OS version と完全には連動しない。Google Play System Update により、Android 12+ 端末にも ART / libcore update が提供され得る。
- known issues には、ART internal structures に依存する library として HiddenApiBypass (`org.lsposed.hiddenapibypass:hiddenapibypass`) と FlyCore (`cn.fly:FlyCore`) before `v2025.0224.1629` が掲載されている。

<a id="適用条件applicability"></a>

##### 適用条件

<a id="android-16-os-アップデート時の挙動os-update-behavior"></a>

###### Android 16 OS アップデート時の挙動

- Android 16 にアップデートしただけで適用されるか: Yes。Android 16 platform image は updated ART を含む。
- targetSdkVersion 35 のままでも影響するか: Yes。ART internals に依存している場合、targetSdkVersion と無関係に runtime implementation update の影響を受け得る。
- public API のみのアプリ: 原則として低リスク。ただし通常の regression testing は必要。

<a id="targetsdkversion-36-以上での挙動targetsdkversion-36-behavior"></a>

###### targetSdkVersion 36 以上での挙動

- targetSdkVersion 36 が必要条件か: No。
- Android 16 / targetSdkVersion 35 と Android 16 / targetSdkVersion 36 の差: 本項目全体では差を確認できない。
- 注意: non-SDK interface restrictions には max-target list など targetSdkVersion に依存する既存制度がある。しかし本 Behavior Change は targetSdkVersion 36 gate そのものではなく、ART module / implementation update による互換性リスクである。

###### ART Mainline / Google Play System Update の挙動

- Android 12 / API 31 以上で ART module が更新された場合、Android 16 platform image でなくても同種の ART runtime / libcore update 影響を受け得る。
- 影響有無は OS version だけでなく、`com.android.art` APEX / ART module version、Google Play System Update 状態、vendor / device の module delivery 状態を記録して確認する必要がある。
- `targetSdkVersion` を変更しなくても ART module update だけで挙動差が出る可能性がある。

<a id="期待挙動マトリクスexpected-behavior-matrix"></a>

#### 期待挙動の比較

<a id="os--targetsdkversion-matrix"></a>

##### OS・targetSdkVersionによる比較

| OS / targetSdkVersion | 期待挙動 | 顧客説明 |
| --- | --- | --- |
| Android 16 / targetSdkVersion 35 | ART update が適用される。ART internals 依存があれば影響し得る。 | OS update / module update impact。 |
| Android 16 / targetSdkVersion 36 | targetSdkVersion 35 と同じく ART update が適用される。 | targetSdkVersion 36 化だけの影響ではない。 |
| Android 15 / targetSdkVersion 36 / ART module 未更新 | Android 16 ART update は適用されない。 | targetSdkVersion 36 だけでは本項目の主要リスクは発生しない。 |
| Android 15 / targetSdkVersion 36 / ART module 更新済み | Android 16 platform でなくても ART Mainline update の影響を受け得る。 | OS version ではなく ART APEX version を記録する。 |
| Android 12+ / updated ART Mainline module | Android 16 相当または同系統の ART update 影響を受け得る。 | Google Play System Update impact。 |

<a id="required-scenario-matrix"></a>

##### 確認が必要なシナリオの比較

| 条件 | 期待挙動 / リスク | 補足 |
| --- | --- | --- |
| Android 16 / targetSdkVersion 35 / app uses only public APIs | 原則低リスク。通常 regression test は必要。 | public API 利用。 |
| Android 16 / targetSdkVersion 36 / app uses only public APIs | 原則低リスク。targetSdk 36 固有ではない。 | public API 利用。 |
| Android 16 / targetSdkVersion 35 / app uses ART internals | 影響あり得る。 | targetSdk に依存しない。 |
| Android 16 / targetSdkVersion 36 / app uses ART internals | 影響あり得る。 | targetSdk 35 と同じリスク。 |
| Android 16 / app uses non-SDK interfaces | hidden API enforcement / internal change の影響あり得る。 | max-target list と module update を分けて確認。 |
| Android 16 / app uses reflection into hidden runtime APIs | warning / deny / linkage error / behavior change の可能性。 | logs を確認。 |
| Android 16 / app uses JNI assumptions about ART internals | JNI lookup failure / crash / behavior change の可能性。 | native library 検証。 |
| Android 16 / app includes bytecode instrumentation / hooking SDK | 高リスク。 | runtime / dex / class loading assumptions。 |
| Android 16 / app includes crash reporting / profiling / monitoring SDK | 中から高リスク。 | SDK が runtime internals を読む場合。 |
| Android 16 / app includes obfuscation / anti-tamper / hotfix framework | 高リスク。 | dex / classloader / method layout assumptions。 |
| Android 16 / affected third-party library from known issues | 影響あり得る。 | HiddenApiBypass / FlyCore before fixed version。 |
| Android 16 / dependency updated to public API-compatible version | リスク低下。 | SDK release note を確認。 |
| Android 12+ / updated ART Mainline module / same app behavior | Android 16 以外でも再現し得る。 | ART APEX version を記録。 |
| targetSdkVersion changed to 36 without ART module change | 本項目単独の主要リスクは増えない。 | non-SDK max-target restrictions は別途確認。 |
| ART module updated without targetSdkVersion change | 本項目の互換性リスクが発生し得る。 | Mainline impact。 |
| public API alternative exists | 移行推奨。 | unsupported dependency を除去。 |
| public API alternative missing / feature request needed | issue tracker で feature request。 | 公式推奨。 |

<a id="影響対象who-is-affected"></a>

#### 影響対象

- ART internals に依存するアプリ。
- non-SDK interfaces を使うアプリ。
- hidden API reflection を使うアプリ。
- JNI / native code で runtime internals を前提にするアプリ。
- bytecode weaving / instrumentation / hooking / hotfix framework を使うアプリ。
- plugin / dynamic loading framework を使うアプリ。
- obfuscation / anti-tamper / anti-cheat SDK を使うアプリ。
- crash reporting / profiling / tracing / monitoring SDK を使うアプリ。
- third-party SDK / library が ART internals に依存するアプリ。
- Android 12+ 端末で ART Mainline update の影響を受け得るアプリ。
- known issues に掲載された library を含むアプリ。
- dependency update / replacement が必要なアプリ。

低影響または非影響になりやすいケース:
- public Android SDK API のみを使うアプリ。
- supported Java / Kotlin language / runtime behavior のみを使うアプリ。
- hidden API / non-SDK / runtime internal reflection を使わないアプリ。
- 依存 SDK が ART internal usage を除去済みのアプリ。

<a id="顧客向け説明customer-facing-explanation"></a>

#### 顧客向け説明

Android 16 には ART の最新更新が含まれます。この更新は performance improvement や Java feature support を提供しますが、ART internal structures、hidden API、non-SDK interfaces、JNI の内部前提に依存する app code / library / SDK は動作しなくなる可能性があります。

これは targetSdkVersion 36 に上げた時だけの変更ではありません。Android 16 端末では targetSdkVersion 35 のままでも影響し得ます。また ART は Google Play System Update で Android 12 以上にも配信されるため、Android 16 以外の端末でも ART module update により同種の影響が出る可能性があります。

public API のみを使うアプリは低リスクですが、hooking、hotfix、bytecode instrumentation、profiling / monitoring、anti-tamper、hidden API bypass 系の SDK を含む場合は重点的に検証してください。問題がある場合は public API へ移行し、不足する API は feature request として報告する必要があります。

### 対応と検証

<a id="推奨対応recommended-action-candidates"></a>

#### 対応候補

- app code と third-party dependencies に hidden API / non-SDK / ART internal usage がないか棚卸しする。
- known issues に掲載された HiddenApiBypass / FlyCore before `v2025.0224.1629` を含まないか確認する。
- runtime hooking / hotfix / instrumentation / profiling / monitoring / anti-tamper SDK は Android 16 と updated ART module device で個別に検証する。
- hidden API warning、StrictMode hidden API signal、`NoSuchMethodError`、`IllegalAccessError`、`ClassNotFoundException`、JNI lookup failure、native crash をログ化する。
- public API alternative がある場合は移行する。
- public API がない use case は Android issue tracker で feature request する。
- Android 12+ の検証端末では OS version だけでなく ART APEX / module version、Google Play System Update 状態を記録する。

<a id="テスト観点test-guidance"></a>

#### テスト観点

- Android 15 端末上の targetSdkVersion 35。
- Android 16 端末上の targetSdkVersion 35。
- Android 16 端末上の targetSdkVersion 36。
- Android 15 端末上の targetSdkVersion 36 が検証可能な場合の比較。
- Android 12+ 端末で ART Mainline module が更新された場合。
- ART APEX / module version の記録。
- targetSdkVersion 変更なしで ART module update した場合。
- targetSdkVersion 36 化のみで ART module change がない場合。
- app startup。
- class loading。
- reflection。
- JNI calls。
- dynamic code loading。
- bytecode instrumentation。
- hooking / hotfix framework。
- crash reporting / profiling SDK initialization。
- obfuscation / anti-tamper behavior。
- hidden API / non-SDK usage logs。
- StrictMode / hidden API warning / crash / `NoSuchMethodError` / `IllegalAccessError` / linkage errors。
- known issues listed libraries。
- dependency update before / after。
- public API alternative migration。
- regression testing across Android 16 and Android 12+ updated ART devices。

<a id="未確認点リスクopen-questions--residual-risk"></a>

#### 未確認点・リスク

- ART Mainline module の実配信 version は device / channel / Google Play System Update 状態に依存する。AOSP tag だけでは個別端末の ART APEX version は確定できない。
- 個別 library の破壊有無は、library version と利用 code path に依存する。known issues に掲載された library 以外にも transitive dependency risk があり得る。
- hidden API restrictions の max-target behavior は targetSdkVersion と関係するが、本項目全体は targetSdkVersion 36 gate ではない。アプリ別評価では non-SDK restrictions 調査と合わせて確認する必要がある。

### 調査の根拠

<a id="公式ドキュメント確認original-documentation"></a>

#### 公式ドキュメント確認

<a id="原文statement"></a>

##### 原文

公式文書では、Android 16 は ART の最新更新を含み、ART performance improvement と追加 Java feature support を提供すると説明している。また Google Play System updates により、これらの改善は Android 12 / API 31 以上の 10億台超の device にも提供されると説明している。

公式文書は、ART internal structures に依存する libraries / app code は Android 16 端末、および Google Play system updates で ART module が更新された過去 Android version 端末で正しく動作しない可能性があると述べている。non-SDK interfaces などの internal structure 依存は常に互換性問題につながり得るため、Android 16 で thorough testing を行い、known issues に掲載された library 依存も確認するよう案内している。

<a id="解釈interpretation"></a>

##### 解釈

この項目は、単一の public API behavior change ではない。ART / libcore / dex / class loading / JNI / hidden API enforcement / runtime implementation が module として更新されることにより、unsupported な runtime assumptions に依存する app / library が壊れる可能性を扱う。

顧客向けには、以下を混ぜずに説明する必要がある。

- Android 16 platform image に含まれる ART 更新の影響。
- targetSdkVersion 36 化の影響ではないこと。
- Android 12+ の ART Mainline / Google Play System Update による影響。
- public API 利用ではなく ART internals / non-SDK / unsupported runtime behavior 依存がリスク条件であること。

<a id="aosp--art-調査aosp-investigation"></a>

#### AOSP / ART 調査

<a id="関連ファイルrelated-files"></a>

##### 関連ファイル

- `platform/art/build/README.md`
- `platform/art/build/apex/Android.bp`
- `platform/art/build/boot/Android.bp`
- `platform/art/runtime/hidden_api.cc`
- `platform/art/libartbase/base/hiddenapi_flags.h`
- `platform/art/libartbase/base/hiddenapi_domain.h`
- `platform/art/runtime/class_linker.cc`
- `platform/art/runtime/art_method.cc`
- `platform/art/libdexfile/dex/*`
- `platform/art/artd/*`
- `platform/libcore/api/current.txt`
- `platform/libcore/dalvik/src/main/java/dalvik/system/*`
- `platform/libcore/luni/src/main/java/*`

<a id="aosp-checkout-hygiene"></a>

##### AOSPチェックアウトの状態確認

確認結果:
- 一時 checkout `platform/art`: clean
- 一時 checkout `platform/art`: `android-15.0.0_r36` tag exists
- 一時 checkout `platform/art`: `android-16.0.0_r4` tag exists
- 一時 checkout `platform/libcore`: clean
- 一時 checkout `platform/libcore`: `android-15.0.0_r36` tag exists
- 一時 checkout `platform/libcore`: `android-16.0.0_r4` tag exists

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Android 15 の基準挙動（baseline） | Android 16 の挙動 | このコードパスを根拠にする理由 |
| --- | --- | --- | --- |
| `art/build/README.md` | ART module build / install の説明がある。 | ART は `com.android.art.apex` として build され、Android S 以降の device に install 可能と説明する。 | ART が platform image だけでなく module として配信され得る根拠。 |
| `art/build/apex/Android.bp` | `com.android.art` APEX 定義がある。 | `com.android.art-base-defaults` は `s-launched-apex-module`、`com.android.art` は `libart` などを含む APEX として定義される。 | ART Mainline / APEX boundary の根拠。 |
| `art/build/boot/Android.bp` | ART bootclasspath fragment がある。 | `art-bootclasspath-fragment` は `core-oj`、`core-libart`、`okhttp`、`bouncycastle`、`apache-xml` を含む。 | libcore / managed core library が ART module boundary に含まれる根拠。 |
| `source.android.com ART module doc` | ART / libcore は Android 10 Runtime module effort、Android 11 non-updateable APEX と説明される。 | ART module は latest managed runtime optimizations / features / bug fixes を提供し、`com.android.art` APEX として ship される。 | 公式 AOSP doc による module delivery 根拠。 |
| `art/runtime/hidden_api.cc` | hidden API access 判定を実装する。 | reflection / JNI / linking / check で access context、target SDK、compat checks、log / StrictMode notification を扱う。 | non-SDK / hidden API 依存が ART internal change と交差する根拠。 |
| `art/libartbase/base/hiddenapi_flags.h` | hidden API list value と max-target categories を定義する。 | `Sdk` / `Unsupported` / `Blocked` / `MaxTargetO..S` / `CorePlatformApi` / `TestApi` などを扱う。 | non-SDK interface restrictions の runtime representation。 |
| `art/runtime/class_linker.cc` | class loading / linking / hidden API checks を行う。 | hidden API flags を field / method access flags に反映し、class loading / linking 時に access checks を行う。 | class loading / reflection / linking assumptions が壊れ得る根拠。 |
| `art/libdexfile/dex/*` | dex file / dex instruction / verifier 関連実装。 | Android 15 -> 16 で `compact_dex_file` 削除、dex file / verifier / instruction handling などに差分がある。 | dex / bytecode manipulation / instrumentation library へのリスク根拠。 |
| `art/artd/*` | ART daemon / dexopt 管理。 | AIDL / artd / secure dex metadata / pre-reboot staged files などに大きな差分がある。 | dexopt / runtime service implementation が module 内で変わる根拠。 |
| `libcore/api/current.txt` | Android 15 public API surface。 | Android 16 で HPKE、`android.system.Os` / `OsConstants`、Java / OpenJDK 21 flagged APIs などに差分がある。 | additional Java feature support / public API additions の根拠。 |

必須記入項目（Required context）:
- 入口 / 呼出元: app startup、class loading、reflection、JNI `GetMethodID` / `GetFieldID`、dynamic code loading、bytecode verification、profiling / tracing / instrumentation SDK initialization。
- 関連クラス・サービスの責務: ART は DEX bytecode 実行、class loading、JIT/AOT、GC、hidden API enforcement、JNI bridge、dexopt を担う。libcore は Java / Android core libraries を提供する。
- アプリAPI・システムイベントから変更箇所への経路: APK 起動 -> ART / libcore module code -> class loading / linking / verification -> reflection / JNI / hidden API checks -> app code / library behavior。
- 関連しない経路を除外した理由: ART の performance tuning や compiler optimization は多数あるが、個別 commit の性能効果そのものは customer-facing behavior change ではないため、ART internal dependency risk に関係する module boundary / hidden API / dex / class loading / libcore API surface に絞った。

<a id="差分解釈diff-interpretation"></a>

##### 差分解釈

| 確認した差分 | 解釈 | Behavior Change との関係 | 信頼度 |
| --- | --- | --- | --- |
| `art` repo の Android 15 -> 16 diff は `runtime`、`libdexfile`、`libartbase`、`artd`、`compiler` などで数万行規模。 | Changed implementation。ART internal layout / behavior に依存するコードは影響を受け得る。 | 「ART internal structures に依存する app / library は動かない可能性」を支持する。 | High |
| `art/build/README.md` は ART が `com.android.art.apex` module として build / install 可能と説明する。 | Module boundary evidence。 | 「ART changes aren't tied to platform version」を支持する。 | High |
| `art/build/apex/Android.bp` は `com.android.art` APEX を定義し、`build/boot/Android.bp` は `core-oj` / `core-libart` を bootclasspath fragment に含める。 | APEX / bootclasspath boundary evidence。 | ART / libcore が Mainline module update に含まれる根拠。 | High |
| `runtime/hidden_api.cc` は hidden API access を target SDK、compat checks、access context、reflection / JNI / linking path で判定する。 | Existing enforcement plus changed implementation。 | non-SDK / hidden API 依存が互換性リスクになる根拠。 | High |
| `libcore/api/current.txt` に public API additions / flagged Java APIs 差分がある。 | API addition evidence。 | 公式文書の additional Java feature support を部分的に支持する。 | Medium-High |
| Android 16 compat framework 公式一覧に ART internal changes 全体の toggleable change は見つからない。 | No app-level compat opt-out found。 | ART module update は targetSdkVersion 36 toggle ではなく module-delivered runtime behavior と扱う。 | High |

<a id="facts--observations--hypotheses--conclusions"></a>

#### 事実・観察・仮説・調査上の結論

<a id="facts"></a>

##### 事実

- 公式文書は Android 16 all apps ページで、Android 16 が最新 ART updates を含むと説明している。
- 公式文書は Google Play System updates により、ART improvements が Android 12 / API 31 以上にも提供されると説明している。
- AOSP docs は ART module が latest managed runtime optimizations / features / bug fixes を提供し、`com.android.art` APEX として ship されると説明している。
- AOSP `art/build/README.md` は ART が `com.android.art.apex` module として build され、Android S 以降の device に install 可能と説明している。
- AOSP `art/build/apex/Android.bp` は `com.android.art` APEX を定義している。
- AOSP `art/build/boot/Android.bp` は `core-oj` / `core-libart` などを `art-bootclasspath-fragment` に含めている。
- `art/runtime/hidden_api.cc` は hidden API access の deny / warning / StrictMode notification / event log path を持つ。
- `libartbase/base/hiddenapi_flags.h` は `blocked`、`unsupported`、`max-target-*`、`core-platform-api`、`test-api` の runtime representation を持つ。
- Android 16 release notes の known issues には、ART internal structures に依存する library として HiddenApiBypass と FlyCore before `v2025.0224.1629` が掲載されている。

<a id="observations"></a>

##### 観察

- この項目の primary risk は、public API の挙動変更ではなく、ART internal implementation に依存する app / library / SDK の互換性である。
- targetSdkVersion 36 に上げなくても、Android 16 platform ART または ART Mainline module update により影響が出る可能性がある。
- non-SDK interface restrictions には targetSdkVersion に応じた max-target behavior があるが、本項目の ART Mainline update risk とは分けて扱う必要がある。
- hidden API / runtime internals 依存は app code だけでなく transitive dependency に含まれることが多い。SDK / library inventory が必要である。
- ART APEX / module version を記録しないと、Android 12+ 端末で再現差分を OS version だけでは説明できない。

<a id="hypotheses"></a>

##### 仮説

- bytecode weaving、hotfix、hooking、anti-tamper、anti-cheat、profiling / monitoring SDK は、public API 利用アプリよりも ART internal change の影響を受けやすい。
- Android 16 で発生する `ClassNotFoundException`、`NoSuchMethodError`、`IllegalAccessError`、JNI lookup failure、hidden API warning は、app code ではなく transitive SDK が原因の可能性がある。
- Android 12+ の updated ART module でだけ発生し、Android 15 platform image だけの比較では再現しない issue があり得る。

<a id="conclusions"></a>

##### 調査上の結論

- この変更の primary classification は `MAINLINE_OR_PLAY_SYSTEM_UPDATE` である。
- Android 16 OS update と targetSdkVersion 36 化を混同してはいけない。targetSdkVersion 36 は本項目の主要 gate ではない。
- Android 12+ 端末でも ART Mainline module update により同種の互換性リスクがあるため、Android 16 端末だけを見れば十分とは言えない。
- public API のみを使うアプリは低リスクだが、ART internals / non-SDK / hidden API / JNI runtime assumptions / bytecode instrumentation に依存する app / library は重点的に検証する必要がある。
- 影響がある場合は public API alternative へ移行し、必要な public API がない use case は issue tracker で feature request するのが推奨対応である。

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
- https://developer.android.com/about/versions/16/behavior-changes-all#art-changes

Page:
- Behavior changes: all apps

カテゴリ:
- Core functionality

セクション:
- ART internal changes

Related official sources:
- https://source.android.com/docs/core/ota/modular-system/art
- https://source.android.com/docs/core/runtime
- https://developer.android.com/guide/app-compatibility/restrictions-non-sdk-interfaces
- https://developer.android.com/about/versions/16/release-notes

<a id="調査日investigation-date"></a>

##### 調査日

2026-07-05

<a id="信頼度confidence"></a>

##### 信頼度

- High

理由:
- 公式文書が all apps ページで Android 16 と Android 12+ ART Mainline delivery の両方を明記している。
- AOSP `art` は `com.android.art` APEX として構成され、`build/README.md` は Android S 以降の device に install 可能な ART module と説明している。
- AOSP `build/apex/Android.bp` と `build/boot/Android.bp` で ART / libcore が ART module boundary と bootclasspath fragment に含まれることを確認した。
- Android 15 -> Android 16 tag diff で `runtime`、`libdexfile`、`libartbase`、`artd`、`libcore` に大規模な差分があり、ART internals 依存コードが影響を受け得る根拠を確認した。
- known issues に HiddenApiBypass / FlyCore が ART internal structures 依存 library として掲載されていることを確認した。

### 所有者の判断

<a id="human-decision"></a>


最終優先度:
- Critical / High / Medium / Low

判断（Decision）:
- Explain / Monitor / Ignore / Further investigation required

補足:
- 最終優先度、顧客通知要否、release readiness は repository owner が判断する。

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


###### `platform/art`

- AOSPプロジェクト: `platform/art`
- 公式リモートURL: `https://android.googlesource.com/platform/art`
- チェックアウト先: `tmp/aosp-checkouts/art/`
- 作業ツリー: 展開中
- 比較元タグ / 解決済みコミット: `android-15.0.0_r36` / `795d594fd825385562da6b089ea9b2033f3abf5a`
- 比較先タグ / 解決済みコミット: `android-16.0.0_r4` / `1690c6912a7972c9e62c39b48c706de9b8b18b4a`
- 比較コマンド: `git -C tmp/aosp-checkouts/art diff --no-renames --name-only android-15.0.0_r36 android-16.0.0_r4`
- 作業ツリーの変更リスク・制約: 部分クローンの working tree 展開中。根拠は解決済みタグの object 比較だけを使用し、展開途中のファイルを含めない。


###### `platform/libcore`

- AOSPプロジェクト: `platform/libcore`
- 公式リモートURL: `https://android.googlesource.com/platform/libcore`
- チェックアウト先: `tmp/aosp-checkouts/libcore/`
- 作業ツリー: 展開中
- 比較元タグ / 解決済みコミット: `android-15.0.0_r36` / `89a6322812dc8573315e60046e7959c50dad91d4`
- 比較先タグ / 解決済みコミット: `android-16.0.0_r4` / `1c599b67bcd3de5c50c79d0622e40b6de99b4cb4`
- 比較コマンド: `git -C tmp/aosp-checkouts/libcore diff --no-renames --name-only android-15.0.0_r36 android-16.0.0_r4`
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

[関連要約](../../../summaries/all/core-functionality/art-internal-changes-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

<a id="対象target"></a>

#### 対象

Android 16 Behavior Change:
- ART internal changes

比較元:
- android-15.0.0_r36

比較先:
- android-16.0.0_r4

注記:

<a id="早見マトリクスat-a-glance-matrix"></a>

#### 早見表

| シナリオ | 影響 |
| --- | --- |
| Android 16 / targetSdkVersion 35 / public API only | 原則低リスク。通常 regression test は必要。 |
| Android 16 / targetSdkVersion 36 / public API only | 原則低リスク。targetSdk 36 固有ではない。 |
| Android 16 / ART internals 使用 | 影響あり得る。 |
| Android 16 / hidden API reflection | warning / deny / crash / linkage error の可能性。 |
| Android 16 / JNI runtime assumptions | JNI lookup failure / native crash の可能性。 |
| Android 16 / hooking / hotfix / instrumentation SDK | 高リスク。 |
| Android 12+ / updated ART Mainline module | Android 16 以外でも同種の影響があり得る。 |
| targetSdkVersion 36 化のみ / ART module change なし | 本項目単独の主要リスクは増えない。 |
| ART module update / targetSdkVersion change なし | 本項目の互換性リスクが発生し得る。 |

<a id="テストマトリクスtest-matrix"></a>

#### 検証の比較表

| 端末 / module 状態 | targetSdkVersion | 期待挙動 |
| --- | --- | --- |
| Android 15 / ART module 未更新 | 35 | baseline。Android 16 ART update は適用されない。 |
| Android 16 | 35 | ART update が適用される。OS update impact を確認。 |
| Android 16 | 36 | targetSdkVersion 35 と同じ ART update risk。 |
| Android 15 / ART module 未更新 | 36 | targetSdkVersion 36 だけでは本項目の主要 risk は発生しない。 |
| Android 12+ / updated ART module | 任意 | Android 16 以外でも ART Mainline impact を確認。 |

追加テスト:

| 観点 | 期待確認 |
| --- | --- |
| ART APEX / module version | OS version と別に記録。 |
| app startup / class loading | startup crash / `ClassNotFoundException` を確認。 |
| reflection / hidden API | warning / deny / `IllegalAccessError` を確認。 |
| JNI calls | `GetMethodID` / `GetFieldID` failure、native crash を確認。 |
| dynamic code loading / bytecode instrumentation | verifier / class loading / linkage error を確認。 |
| hooking / hotfix / anti-tamper SDK | SDK 初期化と主要 flow を確認。 |
| crash reporting / profiling / monitoring SDK | runtime internal access がないか確認。 |
| known issues libraries | HiddenApiBypass / FlyCore version を確認。 |
| dependency update before / after | update で crash / warning が解消するか確認。 |

<a id="顧客向け説明explanation-for-customers"></a>

#### 顧客向け説明

Android 16 の ART 更新は、targetSdkVersion 36 に上げた時だけの変更ではありません。targetSdkVersion 35 のままでも、ART internals に依存する app / library は Android 16 端末で影響を受ける可能性があります。

さらに ART は Google Play System Update で Android 12 以上にも配信されるため、Android 16 以外の端末でも ART module update による影響があり得ます。OS version だけでなく ART APEX / module version を記録して検証してください。

<a id="根拠evidence"></a>

#### 根拠

- 公式文書: https://developer.android.com/about/versions/16/behavior-changes-all#art-changes
- AOSP ART module doc: https://source.android.com/docs/core/ota/modular-system/art
- AOSP files:
  - `platform/art/build/README.md`
  - `platform/art/build/apex/Android.bp`
  - `platform/art/build/boot/Android.bp`
  - `platform/art/runtime/hidden_api.cc`
  - `platform/art/libartbase/base/hiddenapi_flags.h`
  - `platform/libcore/api/current.txt`
- Known issues:
  - HiddenApiBypass (`org.lsposed.hiddenapibypass:hiddenapibypass`)
  - FlyCore (`cn.fly:FlyCore`) before `v2025.0224.1629`
- Gate conclusion:
  - targetSdkVersion 36 gate なし。
  - Android 16 OS update と Android 12+ ART Mainline update を分けて扱う。

#### 再検証記録（2026-08-22）

- Android 16 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](art-internal-changes.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
