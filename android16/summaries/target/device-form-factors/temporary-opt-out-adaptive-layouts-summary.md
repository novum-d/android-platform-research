# 大画面対応の一時的な適用除外 調査レポート：要約

## 結論

PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY=trueをactivity/applicationに設定して一時的に従来表示へ戻せる。 条件追加・opt-out追加。baselineにもuniversal resizable準備実装があるが、r4ではapplication/activity propertyとDeviceConfig追加制御を含む。実効orientation/aspect/resizability policyを判定する。

- 主分類: TARGET_SDK_36_CONDITIONAL
- 信頼度: High

## 必要な対応

- targetSdkVersion 36 化前に、large screen で崩れる activity を特定し、temporary opt-out の必要範囲を application-level ではなく activity-level から検討する。
- application-level opt-out は全 activity に効くため、対応済み activity まで previous behavior に戻す影響を評価する。
- property false は opt-out にならないため、manifest merge 後の final manifest を確認する。

## 対象条件

- Android16/target36で大画面制約無視に備える一時策。 357141415は@EnabledAfter(VANILLA_ICE_CREAM)、sw600dp以上、universalResizableByDefault/display policy。game、user aspect設定、restricted-resizability propertyは例外。DeviceConfigによるtarget外overrideは標準targetゲートと区別。

357141415は@EnabledAfter(VANILLA_ICE_CREAM)、sw600dp以上、universalResizableByDefault/display policy。game、user aspect設定、restricted-resizability propertyは例外。DeviceConfigによるtarget外overrideは標準targetゲートと区別。

## 検証と未確認

- 一時的な適用除外で従来の互換表示側へ戻しても、端末設定やユーザー設定によって見え方は変わり得る。API 37以降への恒久策ではなく、Android 16の調査時点の回避方法として扱う。
- 宣言値/getter値の保持と実効window policyは別。画面崩れ・状態喪失はアプリ依存であり実機未実施。target37のopt-out廃止は17側の別証拠として扱う。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/target/device-form-factors/temporary-opt-out-adaptive-layouts.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Opt out temporarily](https://developer.android.com/about/versions/16/behavior-changes-16#temporary-opt-out)
- 主レポート: [大画面対応の一時的な適用除外 調査レポート](../../../behavior-changes/target/device-form-factors/temporary-opt-out-adaptive-layouts.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。条件追加・opt-out追加。baselineにもuniversal resizable準備実装があるが、r4ではapplication/activity propertyとDeviceConfig追加制御を含む。実効orientation/aspect/resizability policyを判定する。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
