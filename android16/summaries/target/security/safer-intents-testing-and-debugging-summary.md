# Intentの安全性強化 - テストとデバッグ：要約

## 結論

enforcement中にblockされたIntentはPackageManagerの警告ログで確認できる。 主要matching関数はr36にも存在し該当差分なし。r4でもreceiver manifest flagを使うopt-inとresolver除去/warningの直接対応を再確認した。

- 主分類: OPT_IN_ONLY
- 信頼度: High

## 必要な対応

- Android 16 端末で opt-in 済み app を動かし、logcat を `PackageManager` tag と該当 message で filter する。
- warning が出た intent について、送信側 intent の action / category / data / type と受信側 component の intent filter を照合する。
- partner app / SDK / launcher / shortcut / notification / broadcast sender の legacy explicit intent を重点的に検証する。

## 対象条件

- Android16でSafer Intentsが有効なcross-app不一致Intent。 enableIntentMatchingFlags feature flag+component enforceIntentFilter。same-app、system/root、filter無しはskip、component noneは抑止。enforce pathにtarget36 gateなし。

enableIntentMatchingFlags feature flag+component enforceIntentFilter。same-app、system/root、filter無しはskip、component noneは抑止。enforce pathにtarget36 gateなし。

## 検証と未確認

- 対象SDK 35でも明示設定が保存されれば適用されるという解釈には、実機・SDKツールでの追加確認が残る。警告検出による事前発見も原調査の検証候補であり、個別アプリの合否結果ではない。
- target35のmanifest設定保存と製品SDK/tooling、実機のpartner連携は未実施。API35以前の別AppCompat matching経路やStrictMode telemetryを新規opt-inの実blockと混同しない。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/target/security/safer-intents-testing-and-debugging.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Testing and Debugging](https://developer.android.com/about/versions/16/behavior-changes-16#testing-and-debugging)
- 主レポート: [Intentの安全性強化 - テストとデバッグ](../../../behavior-changes/target/security/safer-intents-testing-and-debugging.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。主要matching関数はr36にも存在し該当差分なし。r4でもreceiver manifest flagを使うopt-inとresolver除去/warningの直接対応を再確認した。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
