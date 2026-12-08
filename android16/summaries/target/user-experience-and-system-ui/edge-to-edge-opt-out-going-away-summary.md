# 画面端までの描画の適用除外を廃止 - 調査レポート：要約

## 結論

target36ではedge-to-edge opt-out属性が無効になるが、同じtarget36アプリでもAndroid15上では属性が引き続き機能する。 gate追加と既定変更。r36には377864165がなく、r4で@EnabledSince(BAKLAVA)とPhoneWindow/ActivityRecordへの接続が追加される。

- 主分類: TARGET_SDK_36_CONDITIONAL
- 信頼度: High

## 必要な対応

- targetSdkVersion 36 対応前に、`windowOptOutEdgeToEdgeEnforcement` の利用箇所を棚卸しする。
- Android 16 端末または emulator で、該当画面の system bars / cutout / IME overlap を確認する。
- opt-out 前提の画面では、WindowInsets / Compose insets / Views edge-to-edge guidance に従って余白・スクロール領域・タップ領域を調整する。

## 対象条件

- Android16上/target36以上、windowOptOutEdgeToEdgeEnforcement依存。 377864165はtarget36以上。Android16/target35は従来style opt-outを維持、Android15/target36も本新gateはない。

377864165はtarget36以上。Android16/target35は従来style opt-outを維持、Android15/target36も本新gateはない。

## 検証と未確認

- 当初調査では、互換性フラグで旧挙動へ戻せる可能性は推定にとどまり、公開互換性一覧にも掲載を確認できていない。顧客向けの確実な切戻し手段として案内しない。
- 本Change IDは@Overridableなし。一般顧客への確実なcompat rollbackとしては案内しない。画面insets/IMEは実機未検証。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/target/user-experience-and-system-ui/edge-to-edge-opt-out-going-away.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Edge to edge opt-out going away](https://developer.android.com/about/versions/16/behavior-changes-16#edge-to-edge)
- 主レポート: [画面端までの描画の適用除外を廃止 - 調査レポート](../../../behavior-changes/target/user-experience-and-system-ui/edge-to-edge-opt-out-going-away.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。gate追加と既定変更。r36には377864165がなく、r4で@EnabledSince(BAKLAVA)とPhoneWindow/ActivityRecordへの接続が追加される。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
