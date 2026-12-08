# 大画面に適応するレイアウト 調査レポート：要約

## 結論

target36以上の大画面では向き、resize、aspect ratio制限が既定で無視され、window全体へ適応する必要がある。 条件追加・opt-out追加。baselineにもuniversal resizable準備実装があるが、r4ではapplication/activity propertyとDeviceConfig追加制御を含む。実効orientation/aspect/resizability policyを判定する。

- 主分類: TARGET_SDK_36_CONDITIONAL
- 信頼度: High

## 必要な対応

- 固定方向を前提にせず、window boundsとsize classに応じてlayoutを切り替える。
- fixed aspect ratio の canvas / media / preview 領域は、content の aspect ratio と container の aspect ratio を分離し、余白や crop policy を明示する。
- `resizeableActivity=false` と aspect ratio manifest 指定に依存した互換表示をやめ、multi-window / split screen / desktop windowing を通常の表示状態として扱う。

## 対象条件

- Android16/target36以上、smallest width600dp以上。 357141415は@EnabledAfter(VANILLA_ICE_CREAM)、sw600dp以上、universalResizableByDefault/display policy。game、user aspect設定、restricted-resizability propertyは例外。DeviceConfigによるtarget外overrideは標準targetゲートと区別。

357141415は@EnabledAfter(VANILLA_ICE_CREAM)、sw600dp以上、universalResizableByDefault/display policy。game、user aspect設定、restricted-resizability propertyは例外。DeviceConfigによるtarget外overrideは標準targetゲートと区別。

## 検証と未確認

- 当初調査ではAndroid 15・targetSdkVersion 36をAndroid 16と同じ挙動とは結論していない。OEM設定・ユーザー設定による表示差と、API 37以降の適用除外無効化は、このAndroid 16の調査範囲と分けて扱う。
- 宣言値/getter値の保持と実効window policyは別。画面崩れ・状態喪失はアプリ依存であり実機未実施。target37のopt-out廃止は17側の別証拠として扱う。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/target/device-form-factors/adaptive-layouts.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Adaptive layouts](https://developer.android.com/about/versions/16/behavior-changes-16#adaptive-layouts)
- 主レポート: [大画面に適応するレイアウト 調査レポート](../../../behavior-changes/target/device-form-factors/adaptive-layouts.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。条件追加・opt-out追加。baselineにもuniversal resizable準備実装があるが、r4ではapplication/activity propertyとDeviceConfig追加制御を含む。実効orientation/aspect/resizability policyを判定する。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
