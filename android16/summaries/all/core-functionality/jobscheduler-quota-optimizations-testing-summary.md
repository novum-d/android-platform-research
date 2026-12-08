# JobSchedulerの割当量の最適化 - テスト 調査レポート：要約

## 結論

quota overrideのcompat enableでtop開始job/FGS並行jobへの一部強制を外して比較できる。 条件変更と既定quota調整。r36のenforceQuotaPolicyToFgsJobs/enforceQuotaPolicyToTopStartedJobs feature flagを削除し、r4ではcompat overrideだけで旧例外へ戻す。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: High

## 必要な対応

- Android 16 実機または emulator で default enforcement と compat override enabled の両方を比較する。
- `am compat enable` の意味を test plan に明記する。これは enforcement を無効化する override であり、Android 16 default behavior の確認には使わない。
- standby bucket を `set-standby-bucket` で固定し、`get-standby-bucket` で確認してから job runtime / stop reason を測定する。

## 対象条件

- Android16端末で対象アプリへ指定overrideを有効化し、standby bucketを操作。 341201311/374323858/378129159は各@Disabled/@Overridable。FGS/TOP overrideはUID、定数調整overrideはandroid package/user0のglobal scope。target36 gateなし。

341201311/374323858/378129159は各@Disabled/@Overridable。FGS/TOP overrideはUID、定数調整overrideはandroid package/user0のglobal scope。target36 gateなし。

## 検証と未確認

- WorkManagerの停止理由APIとDownloadManagerの詳細動作は、ライブラリの版やJobSchedulerの利用経路に依存する。Android 15製品ビルドの既定フラグ状態は、タグ上の準備コードだけでは確定できない。
- WorkManager/DownloadManagerを含む顧客アプリの実課金・停止時刻、OEM DeviceConfig値と製品buildは未測定。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/all/core-functionality/jobscheduler-quota-optimizations-testing.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Testing](https://developer.android.com/about/versions/16/behavior-changes-all#job-quota-opt-testing)
- 主レポート: [JobSchedulerの割当量の最適化 - テスト 調査レポート](../../../behavior-changes/all/core-functionality/jobscheduler-quota-optimizations-testing.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。条件変更と既定quota調整。r36のenforceQuotaPolicyToFgsJobs/enforceQuotaPolicyToTopStartedJobs feature flagを削除し、r4ではcompat overrideだけで旧例外へ戻す。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
