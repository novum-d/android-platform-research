<a id="bc-010-virtual-device-owner-overrides"></a>

# BC-010: 仮想デバイス所有者による設定の上書き

## 再検証に伴う確認（2026-12-08）

[主レポート全件の再検証記録](../../../analysis/REVALIDATION_2026-12-08.md)と照合し、今回の条件訂正がこの資料へ影響する箇所を確認した。対象アプリの実装監査・ビルド・実機試験は未実施。個別の適用条件・証拠・信頼度はリンク先の主レポートを正とする。

## 結論と対応

- projection上で固定方向 / aspect ratio / サイズ変更可否の制約が無視される。

この影響は既存調査の条件に基づく候補である。対象アプリの確認範囲と信頼度を以下で確認する。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: High。

## アプリ影響

想定される影響:
- projection上で固定方向 / aspect ratio / サイズ変更可否の制約が無視される。
- car display / PC / Chromebook で phone portrait UI が崩れる。
- local phone display では問題が出ないため QA で見落としやすい。

対応候補:
- projection use case の有無を確認する。
- external display / virtual display で camera live view、remote control、image viewer をテストする。
- WindowMetrics / Configuration / input modality を記録する。

## 対象アプリとの関係

関連するアプリ機能:
- PC / car / Chromebook / VR への projection。
- companion app streaming。
- external display 上の live view / remote control。
- 固定方向 / サイズ変更不可を前提とするUI。

アプリが該当する可能性:
- Conditional。virtual device owner projection で使われる場合に該当。

## 適用条件分類

主分類:
- `OS_UPDATE_ALL_APPS`

必要条件:
- Android 16。
- trusted / privileged virtual device owner。
- selected virtual display で override enabled。
- app が projected display 上で実行される。

信頼度:
- High。

<a id="テスト観点"></a>

## 検証観点

- local physical display。
- virtual device owner projection。
- selected virtual device override enabled / disabled。
- PC / VR / car / Chromebook。
- orientation / aspect ratio / resizability restriction respected / ignored。

## AOSP / 公式根拠

既存 Android16 調査で確認済み:
- `VirtualDisplayConfig.Builder#setIgnoreActivitySizeRestrictions(boolean)`。
- trusted display requirement。
- WindowManager の orientation / aspect ratio / resizability policy が display setting を参照。
- local physical display の通常実行とは別。

## 基本情報

Behavior Change 文書:
- URL: https://developer.android.com/about/versions/16/behavior-changes-all#virtual-device-owner-overrides
- セクション: Virtual device owner overrides

既存調査:
- [android16/behavior-changes/all/device-form-factors/virtual-device-owner-overrides.md](../../../behavior-changes/all/device-form-factors/virtual-device-owner-overrides.md)
- [android16/summaries/all/device-form-factors/virtual-device-owner-overrides-summary.md](../../../summaries/all/device-form-factors/virtual-device-owner-overrides-summary.md)

<a id="human-decision"></a>

## 所有者の判断

- 最終優先度: TBD by human
- Release readiness impact: TBD by human
