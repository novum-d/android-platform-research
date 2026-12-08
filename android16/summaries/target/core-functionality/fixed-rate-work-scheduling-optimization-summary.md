# 固定間隔処理のスケジューリング最適化（Fixed rate work scheduling optimization）調査レポート：要約

## 結論

lifecycle復帰後にscheduleAtFixedRate未実行分をまとめず、直ちに実行するのは最大1回になる。 該当Timer/STPE core実装のタグ差分はなし。両タグにtarget36 compat gateとmissed-period補正が存在するため、Android16での公式適用方針とMainline/module状態を分ける。

- 主分類: TARGET_SDK_36_CONDITIONAL
- 信頼度: High

## 必要な対応

- `ScheduledExecutorService` / `ScheduledThreadPoolExecutor` と `Timer` の `scheduleAtFixedRate` 利用箇所を棚卸しする。
- Lint `DiscouragedApi` を単に suppress せず、fixed-rate が必要な absolute-time 要件を確認する。
- 前回の実際の開始時刻を基準にしてよい Timer task は `Timer#schedule(..., period)`、前回処理の完了から一定間隔を空けたい task は `ScheduledExecutorService#scheduleWithFixedDelay` へ移行する。

## 対象条件

- Android16でtarget36以上、休止/凍結等でfixed-rate実行を逃した場合。 Timer351566728/STPE288912692は@EnabledAfter(VANILLA_ICE_CREAM)=target36以上。scheduleAtFixedRateNewBehavior flagはtargetと無関係にforce-enableできる。fixed-delayは別経路。

Timer351566728/STPE288912692は@EnabledAfter(VANILLA_ICE_CREAM)=target36以上。scheduleAtFixedRateNewBehavior flagはtargetと無関係にforce-enableできる。fixed-delayは別経路。

## 検証と未確認

- Android 15タグにも同じ実装があり、端末のモジュール状態や強制有効化フラグによる差は別途確認が必要である。原調査の顧客向け主範囲はAndroid 16・targetSdkVersion 36以上としている。
- Android15/target36やforce-enable製品flag、freeze/unfreezeの実測と外部libraryのcatch-up数は未実施。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/target/core-functionality/fixed-rate-work-scheduling-optimization.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Fixed rate work scheduling optimization](https://developer.android.com/about/versions/16/behavior-changes-16#schedule-at-fixed-rate)
- 主レポート: [固定間隔処理のスケジューリング最適化（Fixed rate work scheduling optimization）調査レポート](../../../behavior-changes/target/core-functionality/fixed-rate-work-scheduling-optimization.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。該当Timer/STPE core実装のタグ差分はなし。両タグにtarget36 compat gateとmissed-period補正が存在するため、Android16での公式適用方針とMainline/module状態を分ける。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
