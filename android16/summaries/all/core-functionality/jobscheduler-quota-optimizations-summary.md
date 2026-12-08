# JobSchedulerの割当量の最適化 調査レポート：要約

## 結論

active bucket、top状態で開始後不可視になったjob、FGS並行jobにも実行時間quotaを適用する。 条件変更と既定quota調整。r36のenforceQuotaPolicyToFgsJobs/enforceQuotaPolicyToTopStartedJobs feature flagを削除し、r4ではcompat overrideだけで旧例外へ戻す。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: High

## 必要な対応

- JobScheduler / WorkManager / DownloadManager 経由の long-running work を棚卸しする。
- `JobParameters#getStopReason()` を `onStopJob()` 内でログ化する。
- WorkManager を使う場合は `WorkInfo#getStopReason()` の取得・ログ化を検討する。

## 対象条件

- Android16上のregular/expedited job。WorkManager/JobScheduler/DownloadManagerに影響。 341201311/374323858/378129159は各@Disabled/@Overridable。FGS/TOP overrideはUID、定数調整overrideはandroid package/user0のglobal scope。target36 gateなし。

341201311/374323858/378129159は各@Disabled/@Overridable。FGS/TOP overrideはUID、定数調整overrideはandroid package/user0のglobal scope。target36 gateなし。

## 検証と未確認

- WorkManagerでの停止理由の取得・対応付けはJetpackのバージョンに依存する。DownloadManagerの影響も適用除外や代理ジョブの条件によるため、当初調査の仮説を個別アプリで確認済みの結果としない。
- WorkManager/DownloadManagerを含む顧客アプリの実課金・停止時刻、OEM DeviceConfig値と製品buildは未測定。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/all/core-functionality/jobscheduler-quota-optimizations.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [JobScheduler quota optimizations](https://developer.android.com/about/versions/16/behavior-changes-all#job-quota-opt)
- 主レポート: [JobSchedulerの割当量の最適化 調査レポート](../../../behavior-changes/all/core-functionality/jobscheduler-quota-optimizations.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。条件変更と既定quota調整。r36のenforceQuotaPolicyToFgsJobs/enforceQuotaPolicyToTopStartedJobs feature flagを削除し、r4ではcompat overrideだけで旧例外へ戻す。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
