<a id="bc-011-edge-to-edge-opt-out-going-away"></a>

# BC-011: 画面端までの描画に対する回避設定の廃止

## 再検証に伴う確認（2026-12-08）

[主レポート全件の再検証記録](../../../analysis/REVALIDATION_2026-12-08.md)と照合し、今回の条件訂正がこの資料へ影響する箇所を確認した。対象アプリの実装監査・ビルド・実機試験は未実施。個別の適用条件・証拠・信頼度はリンク先の主レポートを正とする。

## 結論と対応

- status bar / navigation bar / cutout / IME と UI が重なる。

この影響は既存調査の条件に基づく候補である。対象アプリの確認範囲と信頼度を以下で確認する。

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- 信頼度: High。

## アプリ影響

想定される影響:
- status bar / navigation bar / cutout / IME と UI が重なる。
- full-screen camera preview の control overlay が system bars と重なる。
- Android 15 で opt-out していた画面が Android 16 / targetSdkVersion 36 で崩れる。

対応候補:
- opt-out 属性を棚卸しする。
- Compose / Views の insets 対応を実装する。
- live view、image viewer、setup form、transfer progress を縦横で確認する。

## 対象アプリとの関係

関連するアプリ機能:
- live view / full-screen preview。
- image viewer。
- setup / pairing flow。
- transfer progress。
- IME を使う Wi-Fi password / camera setup form。

アプリが該当する可能性:
- Conditional。`windowOptOutEdgeToEdgeEnforcement=true` に依存する場合に該当。

## 適用条件分類

主分類:
- `TARGET_SDK_36_CONDITIONAL`

必要条件:
- Android 16。
- targetSdkVersion 36 以上。
- opt-out 属性に依存している Activity / Window。

信頼度:
- High。

<a id="テスト観点"></a>

## 検証観点

- Android 15 / targetSdkVersion 35 / 36。
- Android 16 / targetSdkVersion 35 / 36。
- gesture navigation / 3-button navigation。
- IME open / close。
- landscape live view。

## AOSP / 公式根拠

既存 Android16 調査で確認済み:
- `DISABLE_OPT_OUT_EDGE_TO_EDGE` / 377864165。
- `@EnabledSince(targetSdkVersion = BAKLAVA)`。
- `PhoneWindow.isEdgeToEdgeEnforced()` が opt-out 可否を compat change で判定。

## 基本情報

Behavior Change 文書:
- URL: https://developer.android.com/about/versions/16/behavior-changes-16#edge-to-edge
- セクション: Edge-to-edge opt-out going away

既存調査:
- [android16/behavior-changes/target/user-experience-and-system-ui/edge-to-edge-opt-out-going-away.md](../../../behavior-changes/target/user-experience-and-system-ui/edge-to-edge-opt-out-going-away.md)
- [android16/summaries/target/user-experience-and-system-ui/edge-to-edge-opt-out-going-away-summary.md](../../../summaries/target/user-experience-and-system-ui/edge-to-edge-opt-out-going-away-summary.md)

<a id="human-decision"></a>

## 所有者の判断

- 最終優先度: TBD by human
- Release readiness impact: TBD by human
