<a id="bc-009-adaptive-layouts"></a>

# BC-009: 大画面に適応するレイアウト

## 再検証に伴う確認（2026-12-08）

[主レポート全件の再検証記録](../../../analysis/REVALIDATION_2026-12-08.md)と照合し、今回の条件訂正がこの資料へ影響する箇所を確認した。対象アプリの実装監査・ビルド・実機試験は未実施。個別の適用条件・証拠・信頼度はリンク先の主レポートを正とする。

## 結論と対応

- 固定方向を前提としたlive viewがlandscape / large windowに伸びる。

この影響は既存調査の条件に基づく候補である。対象アプリの確認範囲と信頼度を以下で確認する。

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- 信頼度: High。

## アプリ影響

想定される影響:
- 固定方向を前提としたlive viewがlandscape / large windowに伸びる。
- `resizeableActivity=false` や min/max aspect ratio による保護が効かない。
- camera preview の aspect ratio、button position、touch target、state restoration が崩れる。

対応候補:
- WindowMetrics / adaptive layout へ移行する。
- preview surface と操作 UI を分け、window bounds に応じて配置する。
- temporary opt-out は Android 16 の一時対応として限定する。

## 対象アプリとの関係

関連するアプリ機能:
- カメラ live view。
- リモート操作。
- 画像一覧 / full-screen viewer。
- setup / pairing flow。
- portrait 固定 UI。

アプリが該当する可能性:
- Conditional。large screen上で固定方向 / サイズ変更不可 / aspect ratio制限に依存する場合に該当。

## 適用条件分類

主分類:
- `TARGET_SDK_36_CONDITIONAL`

必要条件:
- Android 16 以上。
- targetSdkVersion 36 以上。
- `sw >= 600dp`。
- non-game。
- temporary opt-out なし。
- user aspect ratio setting exception なし。

信頼度:
- High。

<a id="テスト観点"></a>

## 検証観点

- Android 16 / targetSdkVersion 35 / large screen。
- Android 16 / targetSdkVersion 36 / `sw >= 600dp`。
- tablet / foldable / split screen / desktop windowing。
- portrait-only live view。
- `resizeableActivity=false` / minAspectRatio / maxAspectRatio。

## AOSP / 公式根拠

既存 Android16 調査で確認済み:
- `UNIVERSAL_RESIZABLE_BY_DEFAULT` / 357141415。
- `@EnabledAfter(VANILLA_ICE_CREAM)`。
- orientation / resizability / aspect ratio restrictions を large screen で無視。
- temporary opt-out property。

## 基本情報

Behavior Change 文書:
- URL: https://developer.android.com/about/versions/16/behavior-changes-16#adaptive-layouts
- セクション: Adaptive layouts

既存調査:
- [android16/behavior-changes/target/device-form-factors/adaptive-layouts.md](../../../behavior-changes/target/device-form-factors/adaptive-layouts.md)
- [android16/summaries/target/device-form-factors/adaptive-layouts-summary.md](../../../summaries/target/device-form-factors/adaptive-layouts-summary.md)

<a id="human-decision"></a>

## 所有者の判断

- 最終優先度: TBD by human
- Release readiness impact: TBD by human
