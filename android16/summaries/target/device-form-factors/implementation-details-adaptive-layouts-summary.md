# Implementation details 調査レポート：要約

## 結論

大画面でmanifest/runtimeの向き、resize、aspect ratio制約が無視される対象属性/APIを列挙する。 条件追加・opt-out追加。baselineにもuniversal resizable準備実装があるが、r4ではapplication/activity propertyとDeviceConfig追加制御を含む。実効orientation/aspect/resizability policyを判定する。

- 主分類: TARGET_SDK_36_CONDITIONAL
- 信頼度: High

## 必要な対応

- `screenOrientation` / `setRequestedOrientation()` による UI 制御を前提にせず、window bounds と size class に応じて layout を切り替える。
- `resizeableActivity=false` と aspect ratio manifest 指定に依存した互換表示をやめ、multi-window / split screen / desktop windowing を通常の表示状態として扱う。
- `getRequestedOrientation()`の戻り値から、システムが採用した画面の向きやアプリに割り当てられたウィンドウ領域を推定しない。実際のConfiguration / WindowMetricsを確認する。

## 対象条件

- Android16/target36以上/sw600dp以上、関連policyと例外条件。 357141415は@EnabledAfter(VANILLA_ICE_CREAM)、sw600dp以上、universalResizableByDefault/display policy。game、user aspect設定、restricted-resizability propertyは例外。DeviceConfigによるtarget外overrideは標準targetゲートと区別。

357141415は@EnabledAfter(VANILLA_ICE_CREAM)、sw600dp以上、universalResizableByDefault/display policy。game、user aspect設定、restricted-resizability propertyは例外。DeviceConfigによるtarget外overrideは標準targetゲートと区別。

## 検証と未確認

- getRequestedOrientation()が「無視される」とする説明を、戻り値が常に書き換えられる意味へ読み替えない。原調査では戻り値・実際の向き・ウィンドウ領域を分け、端末とアプリの構成による差を確認する必要があるとしている。
- 宣言値/getter値の保持と実効window policyは別。画面崩れ・状態喪失はアプリ依存であり実機未実施。target37のopt-out廃止は17側の別証拠として扱う。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/target/device-form-factors/implementation-details-adaptive-layouts.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Implementation details](https://developer.android.com/about/versions/16/behavior-changes-16#implementation-details)
- 主レポート: [Implementation details 調査レポート](../../../behavior-changes/target/device-form-factors/implementation-details-adaptive-layouts.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。条件追加・opt-out追加。baselineにもuniversal resizable準備実装があるが、r4ではapplication/activity propertyとDeviceConfig追加制御を含む。実効orientation/aspect/resizability policyを判定する。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
