# 放棄された空ジョブの停止理由 調査レポート：要約

## 結論

JobParametersがGCされjobFinishedが呼ばれていないtimeoutにSTOP_REASON_TIMEOUT_ABANDONEDが割り当てられる。 条件変更。定数と基本cleanerはr36にもあり、r4では372529068による逆向き抑止と実行状態チェックを追加。単なる新定数追加ではない。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: High

## 必要な対応

- direct `JobService` で `onStartJob()` が true を返す場合、`JobParameters` を strong reference として保持する。
- 非同期 work 完了時に必ず `JobService#jobFinished(params, wantsReschedule)` を呼ぶ。
- `onStartJob()` 内で完了できる work は false を返し、active job として残さない。

## 対象条件

- Android16上、JobSchedulerを直接使いJobParametersを保持せずtimeoutするjob。 372529068=OVERRIDE_HANDLE_ABANDONED_JOBSは@Disabled/@Overridable。handleAbandonedJobs flag有効かつoverride無効・isAbandonedでTIMEOUT_ABANDONED。target36条件なし。

372529068=OVERRIDE_HANDLE_ABANDONED_JOBSは@Disabled/@Overridable。handleAbandonedJobs flag有効かつoverride無効・isAbandonedでTIMEOUT_ABANDONED。target36条件なし。

## 検証と未確認

- WorkManager・DownloadManagerの非影響に関する説明は公式文書に基づく。Jetpack側の詳細実装とAndroid 15製品ビルドの有効化状態まで確認したものではない。
- WorkManager/DownloadManager非影響は公式説明であり、Jetpack/DownloadProviderやAndroid15製品flagは今回の再検証範囲に含まない。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/all/core-functionality/abandoned-empty-jobs-stop-reason.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Abandoned empty jobs stop reason](https://developer.android.com/about/versions/16/behavior-changes-all#abandoned-job-stop-reason)
- 主レポート: [放棄された空ジョブの停止理由 調査レポート](../../../behavior-changes/all/core-functionality/abandoned-empty-jobs-stop-reason.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。条件変更。定数と基本cleanerはr36にもあり、r4では372529068による逆向き抑止と実行状態チェックを追加。単なる新定数追加ではない。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
