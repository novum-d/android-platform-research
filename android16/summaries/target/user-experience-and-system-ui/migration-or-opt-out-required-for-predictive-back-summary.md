# 予測型「戻る」への移行または適用除外が必要 - 調査レポート：要約

## 結論

Android16以降/target36以上で予測型戻るのsystem animationが既定有効、onBackPressed/KEYCODE_BACK配信が変わる。 既定条件変更。r36のpredictiveBackDefaultEnableSdk36 flagを外し、r4はtarget>35でmanifest default true。ViewRootImplのKEYCODE_BACK forwarding抑止は別flag依存。

- 主分類: TARGET_SDK_36_CONDITIONAL
- 信頼度: Medium

## 必要な対応

- `onBackPressed`, `KEYCODE_BACK`, `dispatchKeyEvent`, `onKeyDown`, `onKeyUp` の back handling 利用箇所を棚卸しする。
- Android 16 / targetSdkVersion 36 で back-to-home、cross-task、cross-activity、dialog、nested navigation の挙動を確認する。
- back event を intercept している箇所は `OnBackInvokedCallback` または AndroidX の supported back navigation APIs に移行する。

## 対象条件

- Android16以降でtarget36以上。 target36 default true、application/activity enableOnBackInvokedCallback=falseは明示opt-out。key forwardingはpredictiveBackStopKeycodeBackForwarding状態にも依存。

target36 default true、application/activity enableOnBackInvokedCallback=falseは明示opt-out。key forwardingはpredictiveBackStopKeycodeBackForwarding状態にも依存。

## 検証と未確認

- 当初調査ではpredictive_back_stop_keycode_back_forwardingの製品版での既定状態を、ソース検索だけでは完全に追跡できていない。公式説明と確認済みのManifest既定値の根拠を、全製品ビルドの実測保証と区別する。
- 同flagの製品既定値とOEM/SystemUI/AndroidX/Composeの実表示は未検証。Mediumを維持する。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/target/user-experience-and-system-ui/migration-or-opt-out-required-for-predictive-back.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Migration or opt-out required for predictive back](https://developer.android.com/about/versions/16/behavior-changes-16#predictive-back)
- 主レポート: [予測型「戻る」への移行または適用除外が必要 - 調査レポート](../../../behavior-changes/target/user-experience-and-system-ui/migration-or-opt-out-required-for-predictive-back.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。既定条件変更。r36のpredictiveBackDefaultEnableSdk36 flagを外し、r4はtarget>35でmanifest default true。ViewRootImplのKEYCODE_BACK forwarding抑止は別flag依存。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
