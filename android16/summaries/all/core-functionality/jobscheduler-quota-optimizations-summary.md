<a id="jobscheduler-quota-optimizations---1ページ要約one-page-summary"></a>

# JobSchedulerの割当量の最適化 - 1ページ要約

## 結論

Android 16 では JobScheduler の regular / expedited job runtime quota がより厳密に適用される。active bucket、top-started job、FGS 併用 job でも quota に従うため、長時間 work を ordinary job で走らせるアプリは stop / pending / retry の増加に注意が必要。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: High

## 必要な対応

- 必須対応: 長時間 job が user-visible failure につながるアプリでは、quota stop / retry / resume の確認が必要。
- 対応候補: `JobParameters#getStopReason()`、WorkManager では `WorkInfo#getStopReason()` をログ化する。Android 16 では `JobScheduler#getPendingJobReasonsHistory()` も利用する。
- 対応候補: ユーザーが明示的に開始したデータ転送は user-initiated data transfer job への移行を検討する。
- 不要: quota-managed work を使わない、または job が quota 内で短時間に完了するアプリ。

## 対象条件

<a id="適用条件applicability"></a>

### 適用条件

- 主分類: `OS_UPDATE_ALL_APPS`
- OS アップデート / 全アプリ（OS update / all apps）: Yes。Android 16 上で JobScheduler quota 管理対象 work を使うアプリに targetSdkVersion と無関係に影響し得る。
- targetSdkVersion 36 以上: No。AOSP `QuotaController` に targetSdkVersion 36 gate は見つからない。
- その他の必須条件（Other required conditions）: JobScheduler / WorkManager / DownloadManager など quota-managed work を使うこと。特に long-running regular / expedited job、top state 開始後に invisible でも継続する job、FGS と同時実行する job、standby bucket quota に依存する job。
- Compat Change ID:
  - `OVERRIDE_QUOTA_ENFORCEMENT_TO_TOP_STARTED_JOBS` = `374323858`
  - `OVERRIDE_QUOTA_ENFORCEMENT_TO_FGS_JOBS` = `341201311`
- Compat既定状態: どちらも `@Disabled`。enable すると Android 16 の enforcement をテスト用に無効化する方向で働く。

<a id="顧客影響customer-impact"></a>

### 顧客影響

- 影響あり / 要確認。
- 特に long-running upload / download / sync、WorkManager / DownloadManager 利用、FGS と job の併用、visible 中開始 job の継続に影響し得る。
- targetSdkVersion 36 化の影響ではなく、Android 16 へ OS アップデートした時の影響として説明する。

<a id="影響対象who-is-affected"></a>

### 影響対象

- JobScheduler を直接使うアプリ。
- WorkManager を使うアプリ。
- DownloadManager を使うアプリ。
- expedited jobs を使うアプリ。
- foreground service と job を併用するアプリ。
- app visible 中に job を開始し、invisible 後も継続するアプリ。
- active standby bucket なら quota 制限を受けない前提のアプリ。
- long-running upload / download / sync を ordinary job で実装しているアプリ。
- stop reason / pending reason をログ化していないアプリ。

## 検証と未確認

- WorkManagerでの停止理由の取得・対応付けはJetpackのバージョンに依存する。DownloadManagerの影響も適用除外や代理ジョブの条件によるため、当初調査の仮説を個別アプリで確認済みの結果としない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/all/core-functionality/jobscheduler-quota-optimizations.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/all/core-functionality/jobscheduler-quota-optimizations.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/all/core-functionality/jobscheduler-quota-optimizations.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- Critical / High / Medium / Low

判断（Decision）:
- Explain / Monitor / Ignore / Further investigation required

補足:
- 最終優先度、顧客通知要否、release readiness は repository owner が判断する。
