<a id="bc-007-large-screen-orientation--resizability--aspect-ratio-restrictions-ignored"></a>

# BC-007: 大画面で画面向き・リサイズ可否・アスペクト比の制約を無視

## 再検証に伴う確認（2026-12-08）

[主レポート全件の再検証記録](../../../analysis/REVALIDATION_2026-12-08.md)と照合し、今回の条件訂正がこの資料へ影響する箇所を確認した。対象アプリの実装監査・ビルド・実機試験は未実施。個別の適用条件・証拠・信頼度はリンク先の主レポートを正とする。 主レポートは`android-16.0.0_r4` → `android-17.0.0_r2`で再検証した。以下に記載した当初のアプリ調査タグ・調査日は保持し、今回はその条件訂正を反映した。

## 結論と対応

- レイアウト崩れ、ライブビューの余白 / crop / stretch、操作 UI の重なり。

### 最初に確認する対応候補

- adaptive layout、configuration change、multi-window 対応確認が必要。

- `sw >= 600dp` 端末、fold / unfold、multi-window resize、rotation で主要画面を確認する。

この影響は既存調査の条件に基づく候補である。対象アプリの確認範囲と信頼度を以下で確認する。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High

<a id="アプリ影響app-impact"></a>

## アプリ影響

想定される影響:
- レイアウト崩れ、ライブビューの余白 / crop / stretch、操作 UI の重なり。

ユーザー影響:
- tablet / foldable で撮影操作や画像選択がしづらくなる可能性。

開発者影響:
- adaptive layout、configuration change、multi-window 対応確認が必要。

対応候補:
- `sw >= 600dp` 端末、fold / unfold、multi-window resize、rotation で主要画面を確認する。

<a id="対象アプリとの関係relevance-to-target-app"></a>

## 対象アプリとの関係

関連するアプリ機能:
- ライブビュー / リモート操作画面。
- 画像 / 動画一覧。
- 接続設定。
- 固定縦向きまたは固定横向き UI。

関連する API / permission / component:
- `screenOrientation`
- `resizeableActivity`
- `minAspectRatio` / `maxAspectRatio`
- `setRequestedOrientation()`
- Android 16 opt-out property

アプリが該当する可能性:
- Conditional。固定向き・固定比率・non-resizable に依存する UI がある場合に該当。

<a id="適用条件分類applicability-classification"></a>

## 適用条件分類

主分類:
- TARGET_SDK_37_CONDITIONAL

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 17 に OS アップデートしただけで適用されるか | No / Conditional | Android 17 target で opt-out が無効化される。 |
| targetSdkVersion 37 以上が必要か | Yes | `DISABLE_OPT_OUT_UNIVERSAL_RESIZABLE_BY_DEFAULT`。 |
| 追加の実行時条件があるか | Yes | `sw >= 600dp`、game 以外、orientation / resizability / aspect ratio restriction。 |
| Compat Change ID が関係するか | Yes | `357141415L`, `447301631L`。 |

必要な実行時条件:
- Androidバージョン: Android 17。
- targetSdkVersion: 37 以上。
- 端末・形態: `sw >= 600dp`。
- Manifest/property condition: orientation / resizability / aspect ratio restriction、Android 16 opt-out 依存。

Compat framework:
- Change ID: `357141415L`, `447301631L`
- 変更名: `UNIVERSAL_RESIZABLE_BY_DEFAULT`, `DISABLE_OPT_OUT_UNIVERSAL_RESIZABLE_BY_DEFAULT`
- 既定状態: Android 16 target で制約無視 enabled、Android 17 target で opt-out disabled。
- テスト時の切替可否: compat change として確認候補。

<a id="confidence"></a>

## 信頼度

信頼度:
- High

Confidence の根拠:
- AOSP Change ID、large screen condition、opt-out disabled path を確認済み。

不足している根拠:
- 対象アプリの manifest / UI 実装。

<a id="aosp-調査aosp-investigation"></a>

## AOSP 調査

関連ファイル:
- `core/java/android/content/pm/ActivityInfo.java`
- `services/core/java/com/android/server/wm/AppCompatResizeOverrides.java`
- `services/core/java/com/android/server/wm/DisplayContent.java`
- `services/core/java/com/android/server/wm/ActivityRecord.java`

確認したソース文脈:

| ファイル / シンボル | Android 16 の基準挙動（baseline） | Android 17 の挙動 | このコードパスを根拠にする理由 |
| --- | --- | --- | --- |
| `ActivityInfo` / `UNIVERSAL_RESIZABLE_BY_DEFAULT` | Android 16 target 以上で large screen 制約無視 | Android 17 でも継続 | large screen resize policy の基本 gate。 |
| `AppCompatResizeOverrides` / `DISABLE_OPT_OUT_UNIVERSAL_RESIZABLE_BY_DEFAULT` | Android 16 opt-out property が効く | Android 17 target で opt-out disabled | targetSdkVersion 37 で既存 opt-out に依存できない根拠。 |

差分解釈:
- Changed condition / gate: Android 17 target で opt-out disabled。
- Changed default: large screen で app resize / orientation constraints の扱いが変わる。

適用ゲート根拠:
- targetSdkVersionによる適用条件: targetSdkVersion 37 以上。
- Device condition: `smallestScreenWidthDp >= 600dp`。
- Gate conclusion: Android 17 / targetSdkVersion 37 / large screen / fixed constraints に適用。

<a id="事実観察仮説結論facts--observations--hypotheses--conclusion"></a>

## 事実・観察・仮説・結論

事実:
- Android 17 target では large screen 制約無視への opt-out が無効になる。

観察:
- カメラ連携アプリのライブビューやリモート操作 UI は固定比率・固定向きを前提にしている可能性がある。

仮説:
- tablet / foldable / desktop windowing で UI 崩れ、操作ボタン位置ずれ、ライブビュー aspect ratio 問題が出る可能性。

結論:
- targetSdkVersion 37 更新前に large screen 検証が必要。

<a id="基本情報basic-information"></a>

## 基本情報

Behavior Change 文書:
- URL: https://developer.android.com/about/versions/17/behavior-changes-17
- セクション: Platform API changes to ignore orientation, resizability and aspect ratio constraints on large screens

Original statement:
> targetSdkVersion 37 以上では large screen 上で orientation / resizability / aspect ratio restrictions が ignored になる、という趣旨の公式説明。

調査対象 Android バージョン:
- 比較元: android-16.0.0_r4
- 比較先: android-17.0.0_r1
