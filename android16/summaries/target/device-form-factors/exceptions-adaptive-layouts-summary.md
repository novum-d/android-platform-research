# Exceptions 調査レポート：要約

## 結論

game、利用者のaspect ratio設定による既定動作選択、sw600dp未満は大画面制約無視の例外。 条件追加・opt-out追加。baselineにもuniversal resizable準備実装があるが、r4ではapplication/activity propertyとDeviceConfig追加制御を含む。実効orientation/aspect/resizability policyを判定する。

- 主分類: TARGET_SDK_36_CONDITIONAL
- 信頼度: High

## 必要な対応

- `targetSdkVersion 36`化前に、large screen / foldable / tablet / desktop windowingで固定方向 / 固定aspect ratio / サイズ変更不可を前提とするUIを洗い出す。
- game は `android:appCategory="game"` または `ApplicationInfo.category` が期待通り game になっているか確認する。
- user aspect ratio settings を変えたときの display mode、pillarboxing、bounds、activity recreation を確認する。

## 対象条件

- Android16/target36以上のadaptive layout規則に対する例外。 357141415は@EnabledAfter(VANILLA_ICE_CREAM)、sw600dp以上、universalResizableByDefault/display policy。game、user aspect設定、restricted-resizability propertyは例外。DeviceConfigによるtarget外overrideは標準targetゲートと区別。

357141415は@EnabledAfter(VANILLA_ICE_CREAM)、sw600dp以上、universalResizableByDefault/display policy。game、user aspect設定、restricted-resizability propertyは例外。DeviceConfigによるtarget外overrideは標準targetゲートと区別。

## 検証と未確認

- ゲームの例外はカテゴリ設定、ユーザーの例外はアスペクト比設定の条件に依存する。OEM・DeviceConfigによる小画面への上書きは、標準の大画面向け適用条件と区別する。
- 宣言値/getter値の保持と実効window policyは別。画面崩れ・状態喪失はアプリ依存であり実機未実施。target37のopt-out廃止は17側の別証拠として扱う。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/target/device-form-factors/exceptions-adaptive-layouts.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Exceptions](https://developer.android.com/about/versions/16/behavior-changes-16#exceptions)
- 主レポート: [Exceptions 調査レポート](../../../behavior-changes/target/device-form-factors/exceptions-adaptive-layouts.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。条件追加・opt-out追加。baselineにもuniversal resizable準備実装があるが、r4ではapplication/activity propertyとDeviceConfig追加制御を含む。実効orientation/aspect/resizability policyを判定する。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
