# MessageQueueの新しいロックフリー実装：要約

## 結論

Android17ではtarget37以上を基本条件としてMessageQueueの新しい並行実装が選ばれる。r2は従来のuseConcurrentMessageQueueInApps overrideを削除する一方、Deli実装にはenableDeliqueueForAllApps overrideを持つため、旧targetは必ずlegacyとは断定しない。

- 主分類: TARGET_SDK_37
- 信頼度: High

## 必要な対応

- 自社・SDKのMessageQueue非公開reflectionを調べ、公開APIへ移行する。
- target36/37と実際のqueue実装・flagを区別して検証する。

## 対象条件

- USE_NEW_MESSAGEQUEUEのtarget37 default gate、ビルドが採用するCombined/Deli実装、core process/feature override。
- 非公開field/methodへのreflection依存は新実装と分けて評価。

421623328、@EnabledAfter(BAKLAVA)。Combined.computeUseConcurrent=Compat OR coreUID（hostテスト除く）。Deli.computeUseDeliQueue=enableDeliqueueForAllApps OR Compat。

## 検証と未確認

- OEMで採用されるqueue実装/flag既定値とSDKごとの実害は未確認。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/target/core-functionality/messagequeue-lock-free.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [New lock-free implementation of MessageQueue](https://developer.android.com/about/versions/17/behavior-changes-17#lock-free-messagequeue)
- 主レポート: [MessageQueueの新しいロックフリー実装](../../../behavior-changes/target/core-functionality/messagequeue-lock-free.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-16.0.0_r4` → `android-17.0.0_r2` を比較した。両CombinedでuseConcurrentMessageQueueInApps ORを削除。DeliにenableDeliqueueForAllAppsを追加、setUseDeliQueue(false)も当flagが有効ならfalseを固定しない。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
