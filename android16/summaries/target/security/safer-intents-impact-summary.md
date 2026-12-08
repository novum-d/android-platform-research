# Intentの安全性強化 - 影響：要約

## 結論

Safer Intentsの初期影響はmanifestで明示的に有効化したアプリへ限定し、将来既定化を計画する。 主要matching関数はr36にも存在し該当差分なし。r4でもreceiver manifest flagを使うopt-inとresolver除去/warningの直接対応を再確認した。

- 主分類: OPT_IN_ONLY
- 信頼度: High

## 必要な対応

- まず exported components の intent filters と、実際に外部 app から届く explicit intents を棚卸しする。
- `android:intentMatchingFlags="enforceIntentFilter"` を application-level で入れる前に、partner app / SDK / launcher / notification / shortcut 連携を検証する。
- 互換性が必要な component は component-level `none` で一時的に除外する。

## 対象条件

- Android16で受信側がintentMatchingFlagsにopt-in。 enableIntentMatchingFlags feature flag+component enforceIntentFilter。same-app、system/root、filter無しはskip、component noneは抑止。enforce pathにtarget36 gateなし。

enableIntentMatchingFlags feature flag+component enforceIntentFilter。same-app、system/root、filter無しはskip、component noneは抑止。enforce pathにtarget36 gateなし。

## 検証と未確認

- 対象SDK 35で明示的に有効化した場合の適用はAOSP実装からの推定を含み、実機・SDKツールによる追加確認候補である。将来の既定強制適用は当時の計画として扱う。
- target35のmanifest設定保存と製品SDK/tooling、実機のpartner連携は未実施。API35以前の別AppCompat matching経路やStrictMode telemetryを新規opt-inの実blockと混同しない。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/target/security/safer-intents-impact.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Safer Intents](https://developer.android.com/about/versions/16/behavior-changes-16#safer-intents)
- 主レポート: [Intentの安全性強化 - 影響](../../../behavior-changes/target/security/safer-intents-impact.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。主要matching関数はr36にも存在し該当差分なし。r4でもreceiver manifest flagを使うopt-inとresolver除去/warningの直接対応を再確認した。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
