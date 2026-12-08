# Elegant font APIの非推奨化と無効化 - 調査レポート：要約

## 結論

target36でelegantTextHeight属性は無視され、制御対象UI fontは廃止される。 主要gate/false override抑止はr36にも同じで、r4での新規追加とは断定しない。API非推奨とcompact font metricsへ戻せなくなる条件を分ける。

- 主分類: TARGET_SDK_36_CONDITIONAL
- 信頼度: Medium

## 必要な対応

- `android:elegantTextHeight="false"`、`setElegantTextHeight(false)`、`Paint#setElegantTextHeight(false)` の利用箇所を棚卸しする。
- false 指定を layout 調整目的で使っている場合、固定高さ container、line spacing、padding、baseline alignment を見直す。
- Arabic、Lao、Myanmar、Tamil、Gujarati、Kannada、Malayalam、Odia、Telugu、Thai で visual regression を実施する。

## 対象条件

- Android16上/target36以上、対象言語のTextView等で属性使用。 349519475は@EnabledSince(36)、deprecateElegantTextHeightApi flag有効かつfalse指定時にreturn。279646685はtarget35で既定metrics変更を制御する別gate。

349519475は@EnabledSince(36)、deprecateElegantTextHeightApi flag有効かつfalse指定時にreturn。279646685はtarget35で既定metrics変更を制御する別gate。

## 検証と未確認

- Android 15にも同じ主要ゲートがあるため、targetSdkVersion 36アプリの実行可否と既定適用は端末・SDK条件の追加確認が必要である。Composeのみの画面を含む実表示の差は、原調査のplatform根拠だけで確定しない。
- Android15/target36製品実行・font/module/flagとCompose実表示は未検証。全字体が常時置換される保証ではない。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/target/user-experience-and-system-ui/elegant-font-apis-deprecated-and-disabled.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Elegant font APIs deprecated and disabled](https://developer.android.com/about/versions/16/behavior-changes-16#elegant-text-height)
- 主レポート: [Elegant font APIの非推奨化と無効化 - 調査レポート](../../../behavior-changes/target/user-experience-and-system-ui/elegant-font-apis-deprecated-and-disabled.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。主要gate/false override抑止はr36にも同じで、r4での新規追加とは断定しない。API非推奨とcompact font metricsへ戻せなくなる条件を分ける。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
