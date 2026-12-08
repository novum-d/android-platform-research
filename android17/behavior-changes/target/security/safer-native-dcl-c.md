<a id="safer-native-dcl-c"></a>

# ネイティブコードの動的読み込みの安全性強化（DCL-C）

## 結論と対応

Android17/target37以上ではSystem.loadでアプリから読み込む書込み可能なnative fileが拒否され、UnsatisfiedLinkErrorになる。read-only filesystem、privileged UIDの除外、System.loadLibraryの別経路を区別する。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- 配布時にnative codeを同梱し、実行時download/展開が必要なら書込み不能化と改ざん防止を行う。
- fileのread-only化は書込み開始時点から行い、権限変更のraceを避ける。

### 主な未確認・制約

- 実機load/例外観測とnative dlopen別経路は未検証。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Runtime.load0経由、非root/system/shell UID、書込み可能filesystem上でfile.canWriteがtrue。
- Android C以上かつTHROW_ERROR_FOR_WRITABLE_DCL Compat enabled。

### OS更新・targetSdkVersion・Compat条件

libcore VMRuntime.THROW_ERROR_FOR_WRITABLE_DCL463348571/@EnabledSince(CINNAMON_BUN)。Runtime.load0→VMRuntime.isThrowErrorForWritableDclEnabled、VMRuntime.getSdkVersion>=C。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- 配布時にnative codeを同梱し、実行時download/展開が必要なら書込み不能化と改ざん防止を行う。
- fileのread-only化は書込み開始時点から行い、権限変更のraceを避ける。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-16.0.0_r4` の期待挙動: Android16r4のRuntime.load0はreadOnlyDynamicCodeLoad flag有効時にwritable fileを警告する経路があるが、今回の463348571＋OS CによるUnsatisfiedLinkError制限はない。
- 比較先・旧target（36）の期待挙動: Android17/target36では463348571のdefault無効で新しいthrow条件は通常無効。writable load警告や他のload失敗は残る。
- 比較先・新target（37）の期待挙動: Android17/target37では非root/system/shell、writable filesystemとfile.canWrite、OS C・Compat有効の条件でload0がUnsatisfiedLinkError。System.loadLibrary/native dlopen別経路へ一般化しない。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- 実機load/例外観測とnative dlopen別経路は未検証。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Safer Native DCL—C](https://developer.android.com/about/versions/17/behavior-changes-17#safer-dcl)
- 検証対象の説明: target37以上のSystem.load()によるnative dynamic codeはread-onlyである必要があり、違反はUnsatisfiedLinkErrorになる。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/libcore` / `ojluni/src/main/java/java/lang/Runtime.java` — `load0 / loadLibrary0`。System.loadのabsolute-path load0でwritable filesystem/file、非root/system/shell、OS CとCompatを確認してUnsatisfiedLinkErrorへ。loadLibrary0のnativeLoad直行はこのJava checkの対象と一般化しない。
- `platform/libcore` / `libart/src/main/java/dalvik/system/VMRuntime.java` — `THROW_ERROR_FOR_WRITABLE_DCL / isThrowErrorForWritableDclEnabled`。463348571/@EnabledSince(CINNAMON_BUN)からCompatibility.isChangeEnabledへ接続しtarget37 defaultを確認する。

### 差分解釈

Android 16側の該当pathを明示diffし、Android 17で追加または更新された条件と比較した。

比較元で確認した挙動: Android16r4のRuntime.load0はreadOnlyDynamicCodeLoad flag有効時にwritable fileを警告する経路があるが、今回の463348571＋OS CによるUnsatisfiedLinkError制限はない。

Android 17 r1 → r2で再確認した点: r2でもSystem.loadのwritable checkとCompat/OS gateを維持。loadLibrary0からのnativeLoad経路へ同じJava load0 checkを一般化しない。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「libcore VMRuntime.THROW_ERROR_FOR_WRITABLE_DCL463348571/@EnabledSince(CINNAMON_BUN)。Runtime.load0→VMRuntime.isThrowErrorForWritableDclEnabled、VMRuntime.getSdkVersion>=C。」であり、分類 `TARGET_SDK_37_CONDITIONAL` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

実機load/例外観測とnative dlopen別経路は未検証。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

Android17/target37以上ではSystem.loadでアプリから読み込む書込み可能なnative fileが拒否され、UnsatisfiedLinkErrorになる。read-only filesystem、privileged UIDの除外、System.loadLibraryの別経路を区別する。 信頼度はHigh。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 16 → Android 17
- 比較元タグ: `android-16.0.0_r4`
- 比較先タグ: `android-17.0.0_r2`
- 要約: [ネイティブコードの動的読み込みの安全性強化（DCL-C）の要約](../../../summaries/target/security/safer-native-dcl-c-summary.md)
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
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/app/ApplicationLoaders.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/app/ApplicationLoaders.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/app/LoadedApk.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/app/LoadedApk.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/os/Build.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/os/Build.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/app/NativeActivity.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/app/NativeActivity.java
```

#### `platform/libcore`

- 公式リモートURL: https://android.googlesource.com/platform/libcore
- チェックアウト先: `tmp/aosp-checkouts/libcore`
- 比較元タグ・解決済みコミット: `android-16.0.0_r4` → `1c599b67bcd3de5c50c79d0622e40b6de99b4cb4`
- 比較先タグ・解決済みコミット: `android-17.0.0_r2` → `ede156937d5b3214b33b6089dcf908d3003262ad`
- 旧比較先タグ・解決済みコミット: `android-17.0.0_r1` → `4ebfb391ee0109d16abe6e2bc965724b940928c5`
- 作業ツリーの変更リスク: 確認時clean。タグを明示し、作業ツリー差分を証拠に混ぜていない。
- 比較コマンド:

```sh
git -C tmp/aosp-checkouts/libcore diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- ojluni/src/main/java/java/lang/Runtime.java
git -C tmp/aosp-checkouts/libcore diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- ojluni/src/main/java/java/lang/Runtime.java
git -C tmp/aosp-checkouts/libcore diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- libart/src/main/java/dalvik/system/VMRuntime.java
git -C tmp/aosp-checkouts/libcore diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- libart/src/main/java/dalvik/system/VMRuntime.java
```

## 所有者の判断

最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `TARGET_SDK_37_CONDITIONAL` → `TARGET_SDK_37_CONDITIONAL`。信頼度: High → High。
- 今回の差分解釈: r2でもSystem.loadのwritable checkとCompat/OS gateを維持。loadLibrary0からのnativeLoad経路へ同じJava load0 checkを一般化しない。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

Android 17 では、targetSdkVersion 37 以上のアプリに対し、Safer Dynamic Code Loading protection が native libraries にも拡張される、と公式文書は説明している。`System.load()` で読み込む native file は read-only として mark されている必要があり、条件を満たさない場合は `UnsatisfiedLinkError` が発生する。

この変更は、実行時に `.so` をダウンロード、生成、展開、更新してから `System.load()` する設計に影響する可能性がある。dynamic code loading は code injection / code tampering risk を高めるため、可能な限り避けることが推奨される。

信頼度は High とする。`platform/libcore` で `System.load()` / `Runtime.load0()` の writable file check、`UnsatisfiedLinkError`、compat ChangeId、targetSdkVersion 37 gate を確認した。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High

#### 最初に確認する対応候補

- 実行時に `.so` をダウンロード / 生成 / 展開 / 更新して `System.load()` するアプリ

- plugin / scripting / ML delegate / game engine extension など native module を動的に差し替えるアプリ

- 画像・動画処理、codec、AI / ML delegate、ネットワーク処理、暗号処理などの native library をアプリ起動後に展開・更新して読み込むアプリ / SDK

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- 2026-08-22の再検証では、実機観測を新規実施していない。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- TARGET_SDK_37_CONDITIONAL

公式文書からの初期適用条件判断:
- 公式文書は、targetSdkVersion 37 以上のアプリでは Android 14 で DEX / JAR files に導入された Safer Dynamic Code Loading protection が native libraries にも拡張されると説明している。
- `System.load()` で読み込まれる native files は read-only として mark されている必要があり、そうでない場合は `UnsatisfiedLinkError` が throw される。
- 追加 checkout の `platform/libcore` で、`Runtime.load0()` の writable file check、`UnsatisfiedLinkError` path、compat ChangeId `THROW_ERROR_FOR_WRITABLE_DCL = 463348571`、`@EnabledSince(CINNAMON_BUN)` を確認した。

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 17 に OS アップデートしただけで適用されるか | 原則 No | compat ChangeId が `@EnabledSince(targetSdkVersion = CINNAMON_BUN)`。 |
| targetSdkVersion 37 以上が必要か | Yes | `VMRuntime.THROW_ERROR_FOR_WRITABLE_DCL = 463348571` が `@EnabledSince(CINNAMON_BUN)`。 |
| 追加の実行時条件があるか | ある | `System.load()` で native file を動的に読み込み、読み込み時点で file が read-only でない場合。 |
| Compat Change ID が関係するか | Yes | `THROW_ERROR_FOR_WRITABLE_DCL = 463348571`。 |

<a id="適用条件分類applicability-classification"></a>

#### 適用条件分類

適用される条件:
- [ ] targetSdkVersion に関係なく Android 17 の全アプリへ適用
- [ ] Android 17 以上かつ targetSdkVersion 37 以上で適用
- [x] targetSdkVersion 37 以上かつ追加の実行時条件を満たす場合に適用
- [ ] Mainline / Google Play system update に依存
- [ ] API 追加のみであり、挙動変更ではない
- [ ] 追加 evidence が必要

必要な実行時条件:
- Androidバージョン: Android 17 以上。
- targetSdkVersion: 公式文書上は 37 以上。
- API / component condition: `System.load()` による dynamic native library loading。
- File condition: native file が read-only として mark されていること。
- Error condition: read-only 条件を満たさない場合に `UnsatisfiedLinkError`。

Compat framework:
- Change ID: `463348571`
- 変更名: `THROW_ERROR_FOR_WRITABLE_DCL`
- 既定状態: `@EnabledSince(targetSdkVersion = VersionCodes.CINNAMON_BUN)`
- テスト時に切り替え可能か: compat change と runtime flags により切り替え可能

分類信頼度:
- High

分類根拠:
- 公式 Behavior Change 文書は targetSdkVersion 37 以上と `System.load()` / read-only / `UnsatisfiedLinkError` 条件を説明している。
- `platform/libcore` Android 17 tag の `Runtime.load0()` が writable file を検出し、`VMRuntime.isReadOnlyDynamicCodeLoadThrowExceptionEnabled()`、`VMRuntime.isThrowErrorForWritableDclEnabled()`、SDK version `CINNAMON_BUN` 以上を満たす場合に `UnsatisfiedLinkError` を投げる。
- `VMRuntime` に `THROW_ERROR_FOR_WRITABLE_DCL = 463348571` が追加され、`@EnabledSince(targetSdkVersion = VersionCodes.CINNAMON_BUN)` が付いている。

#### 開発者影響

影響を受ける可能性が高いアプリ:
- 実行時に `.so` をダウンロード / 生成 / 展開 / 更新して `System.load()` するアプリ
- plugin / scripting / ML delegate / game engine extension など native module を動的に差し替えるアプリ
- 画像・動画処理、codec、AI / ML delegate、ネットワーク処理、暗号処理などの native library をアプリ起動後に展開・更新して読み込むアプリ / SDK

対応候補:
- dynamic native loading を避け、APK / App Bundle 配布時点の native library に寄せる。
- どうしても必要な場合、`System.load()` 前に native file を read-only として確定し、その後に内容を書き換えない。
- `UnsatisfiedLinkError` を認証 /起動 / feature initialization の failure として扱えるよう fallback を実装する。

#### サービス影響例

このセクションは、公式文書と AOSP 根拠から導いた「起こりうる影響例」を記録する。特定サービスで実際に発生確認した事実ではない。

<a id="例1example-1-unity--unreal-engine--roblox-の-native-plugin-配信"></a>

##### 例1: Unity / Unreal Engine / Roblox のネイティブプラグイン配信

- 具体サービス例: Unity 製ゲーム、Unreal Engine 製ゲーム、Roblox のような runtime extension / asset delivery を持つアプリ。
- 影響を受ける実装パターン: `.so` をダウンロード、展開、patch、生成した後、書き込み可能なまま `System.load(path)` する実装。
- 発生条件: Android 17 / targetSdkVersion 37 以上、non-root/system/shell UID、writable native file、compat change `THROW_ERROR_FOR_WRITABLE_DCL` が有効な場合。
- ユーザーに見える症状: game plugin、codec、anti-cheat、renderer、feature module の初期化に失敗し、起動失敗や該当機能停止になる可能性。
- 技術的に起きていること: `Runtime.load0()` が writable file を検出し、`UnsatisfiedLinkError` を投げる。
- 推奨対応シーン: dynamic native module、hot update、asset-delivered native extension、game engine plugin。
- 検証観点: file permission / mode、download 完了後の read-only 化、atomic rename、`System.loadLibrary()` と `System.load(path)` の使い分け、targetSdkVersion 36 / 37。
- 根拠: libcore `Runtime.load0()` writable file throw path、`VMRuntime.THROW_ERROR_FOR_WRITABLE_DCL = 463348571`、`@EnabledSince(CINNAMON_BUN)`。
- Confidence（信頼度）: High。
- 注意: 上記サービスで発生確認した事実ではない。通常の APK / App Bundle 同梱 native library は対象外になりやすい。

<a id="例2example-2-tensorflow-lite--opencv--ffmpegkit-を動的配布する-mlメディア機能"></a>

##### 例2: TensorFlow Lite / OpenCV / FFmpegKit を動的配布する ML・メディア機能

- 具体サービス例: TensorFlow Lite delegate、OpenCV、FFmpegKit、画像・動画編集 SDK をアプリ起動後に展開する機能。
- 影響を受ける実装パターン: device ABI や feature flag に応じて native library を後から取得し、書き込み可能な cache / files directory から `System.load(path)` する実装。
- 発生条件: targetSdkVersion 37 以上で、load 対象 `.so` が writable のまま残っている場合。
- ユーザーに見える症状: ML inference、画像処理、動画変換、音声処理、暗号処理など特定機能だけ初期化に失敗する可能性。
- 技術的に起きていること: DCL-C の safer native loading policy により、改ざん可能な native code file のロードが拒否される。
- 推奨対応シーン: ML delegate download、codec pack、plugin SDK、A/B 配信の native module。
- 検証観点: library extraction 後に read-only にする順序、checksum / signature verification、fallback to bundled library、`UnsatisfiedLinkError` handling。
- 根拠: 公式文書の read-only requirement と libcore / VMRuntime compat evidence。
- Confidence（信頼度）: High。
- 注意: 上記ライブラリで発生確認した事実ではない。実際の影響は配布・展開・load 実装に依存する。

### 対応と検証

#### 対応・検証の参照先

対応候補は冒頭および関連要約を参照する。個別の実施結果は既存の記録に従う。

### 調査の根拠

#### 公式ドキュメント確認

<a id="原文statement"></a>

##### 原文

ページタイトル:
- Behavior changes: Apps targeting Android 17 or higher

ページ URL:
- https://developer.android.com/about/versions/17/behavior-changes-17

セクションタイトル:
- Safer Native DCL-C

検証対象の原文:
- Android 17 / API level 37 以上を target する場合、Android 14 で DEX / JAR files に導入された Safer Dynamic Code Loading protection が native libraries にも拡張される。
- `System.load()` で読み込まれるすべての native files は read-only として mark されている必要がある。
- 条件を満たさない場合は `UnsatisfiedLinkError`。

<a id="解釈interpretation"></a>

##### 解釈

この変更は、動的に読み込む native code が writable な状態で改ざんされるリスクを減らす security behavior change である。targetSdkVersion 37 へ更新するアプリで dynamic native loading を行っている場合、load 前に file permission / seal / read-only state を満たす必要がある。

<a id="aosp-調査aosp-investigation"></a>

#### AOSP 調査

##### チェックアウト状態

根拠利用前に確認したコマンド:

```bash
git -C frameworks-base status --short
git -C frameworks-base tag --list android-16.0.0_r4
git -C frameworks-base tag --list android-17.0.0_r1
```

結果:
- `frameworks-base` working tree: clean at the time of investigation.
- 比較元タグ: `android-16.0.0_r4` exists.
- 比較先タグ: `android-17.0.0_r1` exists.

<a id="関連ファイルrelated-files"></a>

##### 関連ファイル

frameworks-base で確認した候補:
- `core/java/android/app/NativeActivity.java`
- `core/java/android/app/ApplicationLoaders.java`
- `core/java/android/app/LoadedApk.java`
- `core/java/android/os/Build.java`

追加で必要な AOSP project:
- なし。`tmp/aosp-checkouts/libcore` に `platform/libcore` の Android 16 / Android 17 tag を取得して確認済み。

差分確認メモ:
- 広域の `frameworks-base` tag diff では rename detection が skipped される警告が出るため、根拠確認では `--no-renames` と native loading 周辺 path 限定の diff を併用した。
- `LoadedApk` には `LinkerNamespaceParams`、`NativeZygoteProcess` には native zygote 起動 / native child zygote 用の linker namespace 引数を渡す差分がある。
- これらは package native library / native zygote の loading boundary であり、公式文書が述べる app の `System.load(path)` に対する read-only file enforcement ではないため、Safer Native DCL-C の直接 evidence には採用しない。
- `platform/libcore` の `ojluni/src/main/java/java/lang/Runtime.java` と `libart/src/main/java/dalvik/system/VMRuntime.java` を直接 evidence として採用する。

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Android 16 baseline | Android 17 behavior | 関連性 |
| --- | --- | --- | --- |
| `NativeActivity.loadNativeCode` | native code load boundary は存在 | read-only enforcement evidence なし | `NativeActivity` の native load path だが、公式文書の `System.load()` enforcement とは直接一致しない。 |
| `ApplicationLoaders` / `LoadedApk` | classloader native library path を libnativeloader に渡す | read-only enforcement evidence なし | package native library path の loader boundary。dynamic file `System.load()` の read-only check ではない。 |
| `Build.VERSION_CODES.CINNAMON_BUN` | なし | API 37 constant あり | targetSdkVersion 37 参照先だが、DCL gate そのものではない。 |
| `Runtime.load0(Class, String)` | writable native file は warning 中心 | non-root/system/shell UID で writable file を検出し、条件を満たすと `UnsatisfiedLinkError` | app の `System.load(path)` 実行 path。 |
| `VMRuntime.THROW_ERROR_FOR_WRITABLE_DCL` | なし | ChangeId `463348571`、`@EnabledSince(CINNAMON_BUN)` | targetSdkVersion 37 gate。 |

Source context の補足:
- 入口 / 呼出元: app code の `System.load(path)`。
- 関連 class / service の責務: `Runtime.load0()` が file state を確認し、`VMRuntime` が compat ChangeId の有効状態を返す。
- Baseline Android behavior: Android 16 libcore では writable file に対して将来 throw する warning path が中心。
- Target Android behavior: Android 17 libcore では writable file、compat change enabled、SDK version 37 以上の場合に `UnsatisfiedLinkError` を投げる。
- Source diff type: changed condition / added enforcement。
- Excluded code paths: SQLite / ContentProvider / SharedMemory など read-only 文字列を含む無関係な code path、`NativeActivity` の app bundle native library load path。

<a id="差分解釈diff-interpretation"></a>

##### 差分解釈

| 観測した diff | 解釈 | Behavior Change との関連 | 信頼度 |
| --- | --- | --- | --- |
| frameworks-base に native DCL read-only gate は見つからない | no relevant behavior change found in frameworks-base | 実装本体は ART/native loader 側と判断 | Medium |
| 公式文書は targetSdkVersion 37 条件を明示 | documentation evidence | 適用条件の一次判断 | Medium |
| libcore `Runtime.load0()` に writable file throw path が追加 | added enforcement | `System.load(path)` で writable native file を拒否する本体 | High |
| `VMRuntime.THROW_ERROR_FOR_WRITABLE_DCL = 463348571` | compat gate | targetSdkVersion 37 以上で デフォルト有効 | High |

<a id="事実観察仮説結論"></a>

#### 事実・観察・仮説・調査上の結論

<a id="事実facts"></a>

##### 事実

- `frameworks-base` の `android-16.0.0_r4` と `android-17.0.0_r1` tag は存在し、調査時点の working tree は clean。
- 公式文書は targetSdkVersion 37 以上で native DCL read-only requirement が適用されると説明している。
- `frameworks-base` grep では `System.load()` native file read-only enforcement、DCL-C ChangeId、`UnsatisfiedLinkError` path は見つからなかった。
- `platform/libcore` Android 17 tag で `Runtime.load0()` の writable file check と `UnsatisfiedLinkError` path を確認した。
- `VMRuntime.THROW_ERROR_FOR_WRITABLE_DCL = 463348571` は `@EnabledSince(CINNAMON_BUN)`。

<a id="観察observations"></a>

##### 観察

- この Behavior Change は `frameworks-base` ではなく libcore / ART API boundary に属する。
- bionic linker まで追わなくても、app-facing exception と target gate は `Runtime.load0()` / `VMRuntime` で確認できる。

<a id="仮説hypotheses"></a>

##### 仮説

- runtime flags と compat change が有効な Android 17 build で、non-root/system/shell UID の app が writable native file を `System.load()` すると `UnsatisfiedLinkError` になる。

<a id="結論conclusions"></a>

##### 調査上の結論

- `TARGET_SDK_37_CONDITIONAL` と分類する。
- targetSdkVersion 37 以上、`System.load(path)`、writable native file、runtime enforcement flags enabled が条件。
- Confidence は High。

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
- Safer Native DCL-C

ページ種別:
- Android 17 以上をターゲットにするアプリ

<a id="調査日investigation-date"></a>

##### 調査日

2026-06-19

<a id="信頼度confidence"></a>

##### 信頼度

- High

### 所有者の判断

<a id="人間の判断欄human-decision"></a>


最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断

### 更新・再検証履歴

<a id="追加調査-todo"></a>

#### 初回調査時の追加確認項目

- ART/libcore の `System.load()` / `Runtime.load0()` path を Android 16 / Android 17 tag で比較する。
- native loader / bionic linker で read-only file state と targetSdkVersion 37 gate を確認する。
- Compat ChangeId と default state を確認する。
- `System.loadLibrary()` と `System.load(path)` の扱い差を確認する。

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

<a id="事実facts-1"></a>

##### 事実

- `android-16.0.0_r4` と `android-17.0.0_r1` は 2026-08-22 時点の最新通常リリースタグである。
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
- 全件再検証の横断記録は [`android17/analysis/REVALIDATION_2026-08-22.md`](../../../analysis/REVALIDATION_2026-08-22.md) を参照する。

<a id="human-decision"></a>

##### 所有者の判断

- この再検証では最終 priority、severity、release readiness、顧客説明優先度を変更していない。
- 人間の判断は [Android 17 Decision Log](../../../decisions/DECISION_LOG.md) を正とする。

### 要約の補足記録

[関連要約](../../../summaries/target/security/safer-native-dcl-c-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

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

<a id="根拠evidence"></a>

#### 根拠

- 公式ドキュメント: https://developer.android.com/about/versions/17/behavior-changes-17
- AOSP checkout: `frameworks-base` と `tmp/aosp-checkouts/libcore` の `android-16.0.0_r4` / `android-17.0.0_r1` tag を確認。
- AOSP: `libart/src/main/java/dalvik/system/VMRuntime.java` に `THROW_ERROR_FOR_WRITABLE_DCL = 463348571` と `@EnabledSince(targetSdkVersion = VersionCodes.CINNAMON_BUN)`。
- AOSP: `ojluni/src/main/java/java/lang/Runtime.java` の `load0()` は writable file を検出し、flag / compat / SDK 条件が揃う場合に `UnsatisfiedLinkError("Attempt to load writable file: ...")` を throw する。
- 差分解釈: warning/logging path から、targetSdkVersion 37 以上では error に変わる changed condition。

#### 再検証記録（2026-08-22）

- Android 17 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](safer-native-dcl-c.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
