<a id="bc-011-static-final-fields-are-now-unmodifiable"></a>

# BC-011: static finalフィールドの変更禁止

## 再検証に伴う確認（2026-12-08）

[主レポート全件の再検証記録](../../../analysis/REVALIDATION_2026-12-08.md)と照合し、今回の条件訂正がこの資料へ影響する箇所を確認した。対象アプリの実装監査・ビルド・実機試験は未実施。個別の適用条件・証拠・信頼度はリンク先の主レポートを正とする。 主レポートは`android-16.0.0_r4` → `android-17.0.0_r2`で再検証した。以下に記載した当初のアプリ調査タグ・調査日は保持し、今回はその条件訂正を反映した。

## 結論と対応

- アプリ起動時または SDK 初期化時の crash / initialization failure。

### 最初に確認する対応候補

- `Field.set*()` / `setAccessible(true)` / JNI `SetStatic*Field()` の棚卸し。

- runtime patching ではなく DI、mutable holder、build-time config などへの移行。

- アプリコードと SDK で `Field.set`、`SetStatic`、`static final` 書き換え処理を検索する。

この影響は既存調査の条件に基づく候補である。対象アプリの確認範囲と信頼度を以下で確認する。
- File / module: 未確認。
- Symbol / entry point: `Field.set*()`、`SetStatic*Field()` 利用有無は未確認。
- Manifest / permission: 該当なし。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High

<a id="アプリ影響app-impact"></a>

## アプリ影響

想定される影響:
- アプリ起動時または SDK 初期化時の crash / initialization failure。
- reflection では `IllegalAccessException`、JNI では fatal crash path。
- debug menu、feature flag、SDK internal constant の runtime patching が動作しない可能性。

ユーザー影響:
- アプリ起動失敗。
- ライブビュー、画像転送、動画処理、クラウド連携など、該当 SDK に依存する一部機能が使えない可能性。

開発者影響:
- `Field.set*()` / `setAccessible(true)` / JNI `SetStatic*Field()` の棚卸し。
- runtime patching ではなく DI、mutable holder、build-time config などへの移行。

対応候補:
- アプリコードと SDK で `Field.set`、`SetStatic`、`static final` 書き換え処理を検索する。
- reflection / JNI failure を起動 / 機能初期化の failure として検出できるようにする。
- 該当 SDK がある場合は Android 17 / targetSdkVersion 37 対応版へ更新する。

<a id="対象アプリとの関係relevance-to-target-app"></a>

## 対象アプリとの関係

関連するアプリ機能:
- 古いアプリ / SDK の runtime patching。
- SDK 初期化時の feature flag / constant / debug setting 差し替え。
- JNI で static final field を変更する初期化処理。

関連する API / permission / component:
- Java reflection `Field.set*()`
- `setAccessible(true)`
- JNI `SetStatic*Field()`

アプリが該当する可能性:
- Conditional。通常の Camera API / Camera2 API 利用だけでは該当しない。古い SDK、debug tool、runtime patching 実装が reflection / JNI で `static final` field を書き換える場合に該当する。

確認したアプリ実装:
- File / module: 未確認。
- Symbol / entry point: `Field.set*()`、`SetStatic*Field()` 利用有無は未確認。
- Manifest / permission: 該当なし。
- Runtime condition: targetSdkVersion 37 以上で該当コードパスが実行される場合。

<a id="適用条件分類applicability-classification"></a>

## 適用条件分類

主分類:
- TARGET_SDK_37_CONDITIONAL

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 17 に OS アップデートしただけで適用されるか | 原則 No | ART runtime の targetSdkVersion / SDK version gate。 |
| targetSdkVersion 37 以上が必要か | Yes | Android 17 runtime + targetSdkVersion 37 以上で static final が unmodifiable と扱われる。 |
| 追加の実行時条件があるか | Yes | reflection / JNI による `static final` field write。 |
| Compat Change ID が関係するか | 未確認 | static final 側の compat ChangeId は確認できない。 |

必要な実行時条件:
- Androidバージョン: Android 17 以上。
- targetSdkVersion: 37 以上。
- API/component condition: reflection / JNI による `static final` field write。
- アプリ・プロセス状態の条件: アプリ起動時、SDK 初期化時、debug / test hook 実行時。

Compat framework:
- Change ID: 確認されず。
- 既定状態: ART runtime targetSdkVersion / SDK version gate。
- テスト時の切替可否: compat ChangeId は未確認。

<a id="confidence"></a>

## 信頼度

信頼度:
- High

Confidence の根拠:
- ART runtime evidence を確認済み。

不足している根拠:
- 対象アプリおよび同梱 SDK の reflection / JNI 実装。
- 実際の targetSdkVersion 37 ビルドでの起動・SDK 初期化テスト。

<a id="aosp-調査aosp-investigation"></a>

## AOSP 調査

関連ファイル:
- `platform/art/runtime/art_field-inl.h`
- `platform/art/runtime/native/java_lang_reflect_Field.cc`
- `platform/art/runtime/jni/jni_internal.cc`
- `platform/art/test/2396-unmodifiable-final-fields`

確認したソース文脈:

| ファイル / シンボル | Android 16 の基準挙動（baseline） | Android 17 の挙動 | このコードパスを根拠にする理由 |
| --- | --- | --- | --- |
| `ArtField::IsUnmodifiable()` | 汎用 static final target 37 gate なし | targetSdkVersion / SDK version を見て static final field を unmodifiable と判断 | reflection / JNI の static final write rejection の中心。 |
| `java_lang_reflect_Field.cc` | static final の汎用 write rejection なし | `IsUnmodifiable()` の場合に `IllegalAccessException` | 公式文書の reflection failure path。 |
| `jni_internal.cc` / `SetStatic*Field()` | static final の汎用変更検出なし | `EnsureModifiable()` で static final write attempt を検出 | 公式文書の JNI crash / fatal path。 |

差分解釈:
- Added behavior: reflection / JNI の static final field write rejection。
- Changed condition / gate: Android 17 runtime + targetSdkVersion 37 以上。
- No behavior change found: 通常の Camera API / Camera2 API 呼び出し自体には直接関係しない。

適用ゲート根拠:
- targetSdkVersionによる適用条件: ART runtime targetSdkVersion / SDK version gate。
- CompatChanges.isChangeEnabled / ChangeId: 確認できず。
- Build.VERSION / SDK_INT gate: Android 17 runtime が前提。
- Gate conclusion: Android 17 / targetSdkVersion 37 以上で、static final field write を行う場合に適用。

<a id="事実観察仮説結論facts--observations--hypotheses--conclusion"></a>

## 事実・観察・仮説・結論

事実:
- Static final fields は ART 側で reflection / JNI write が拒否される。
- reflection では `IllegalAccessException`、JNI では fatal crash path になり得る。

観察:
- カメラ連携アプリ自体の Camera API 利用とは直接関係しない。
- 古い SDK では reflection / JNI による内部値変更を持つ可能性がある。

仮説:
- 古い SDK が `static final` field を reflection / JNI で変更している場合、起動時または SDK 初期化時に失敗する可能性がある。

結論:
- カメラ連携アプリでは要確認。通常のカメラ撮影 API だけではなく、同梱 SDK / debug tool / runtime patching 実装を含めて棚卸しする必要がある。

<a id="基本情報basic-information"></a>

## 基本情報

Behavior Change 文書:
- URL: https://developer.android.com/about/versions/17/behavior-changes-17
- セクション: Static final fields are now unmodifiable

Original statement:
> Android 17 以上で targetSdkVersion 37 以上のアプリは static final field を reflection / JNI で変更できない、という趣旨の公式説明。

調査対象 Android バージョン:
- 比較元: android-16.0.0_r4
- 比較先: android-17.0.0_r1
