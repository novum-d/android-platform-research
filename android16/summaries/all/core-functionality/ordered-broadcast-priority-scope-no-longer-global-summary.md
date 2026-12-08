# 順序付きブロードキャストの優先度をプロセス内に限定 - 調査レポート：要約

## 結論

公式はAndroid 16でプロセスをまたぐ受信順を優先度で保証しないと説明しており、順序依存を外す対応候補は維持する。AOSPでは動的登録receiverの優先度補正とunorderedの優先度付き配送制約は確認したが、LIMIT_PRIORITY_SCOPEがordered broadcastの逐次配送を直接変更するという既存説明は訂正する。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium

## 必要な対応

- broadcast receiver priority を process 間 coordination の仕組みとして使っている箇所を棚卸しする。
- 同一 app の複数 process receiver、別 app receiver、SDK / plugin receiver が同じ intent を処理している場合、delivery order への依存を削除する。
- 初期化順序や依存順序が必要な場合は、bound service、ContentProvider、AIDL / Messenger、明示的 intent service、WorkManager chain、app-internal queue、shared storage + lock などに移行する。

## 対象条件

- Android16上、複数process間の受信順に依存するordered broadcast等。 371307720/371309185は@ChangeId、target36 default annotationなし。動的登録のclampを確認。officialのcross-process優先度非保証とAOSPの直接確認範囲を分離。

371307720/371309185は@ChangeId、target36 default annotationなし。動的登録のclampを確認。officialのcross-process優先度非保証とAOSPの直接確認範囲を分離。

## 検証と未確認

- 当初調査では、Manifestに宣言したreceiverの優先度補正を、動的登録receiverと同じ処理として直接確認できていない。Change IDはAOSPで確認したが、公式一覧への掲載と一般的な切替手段は未確認としている。
- ordered broadcastのプロセス間順序変化とmanifest receiver値clampは、確認したChange ID経路だけでは直接証明できない。既存High寄りの説明をMediumへ限定する提案。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/all/core-functionality/ordered-broadcast-priority-scope-no-longer-global.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Ordered broadcast priority scope no longer global](https://developer.android.com/about/versions/16/behavior-changes-all#ordered-broadcast-priority)
- 主レポート: [順序付きブロードキャストの優先度をプロセス内に限定 - 調査レポート](../../../behavior-changes/all/core-functionality/ordered-broadcast-priority-scope-no-longer-global.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。条件変更の範囲を訂正。r36→r4でlimitPriorityScope/restrictPriorityValues rollout flagが外れるが、371307720の適用箇所はunorderedの優先度付き配送であり、ordered=trueの逐次待機を消すdiffではない。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
