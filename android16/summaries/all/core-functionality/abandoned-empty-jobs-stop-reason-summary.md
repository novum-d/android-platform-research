<a id="abandoned-empty-jobs-stop-reason-1ページ要約"></a>

# 放棄された空ジョブの停止理由 1ページ要約

## 結論

Android 16 では、direct `JobScheduler` / custom `JobService` の job が `JobParameters` を失い、`jobFinished()` を呼ばないまま timeout した場合、通常の `STOP_REASON_TIMEOUT` ではなく `STOP_REASON_TIMEOUT_ABANDONED` として報告される可能性がある。

この stop reason は app 側の lifecycle bug を見つけるための signal。さらに `STOP_REASON_TIMEOUT_ABANDONED` が繰り返されると、AOSP では abandoned failure count を増やし、閾値超過後に aggressive backoff を使う経路があるため、job frequency が下がり得る。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: High

## 必要な対応

- 直接JobSchedulerや独自JobServiceを使う箇所を棚卸しし、JobParametersを処理完了まで保持してjobFinished()を呼ぶ経路を確認する。

個別の対応候補は[主レポート](../../../behavior-changes/all/core-functionality/abandoned-empty-jobs-stop-reason.md#対応と検証)を参照する。

## 対象条件

<a id="適用条件applicability"></a>

### 適用条件

- 主分類: `OS_UPDATE_ALL_APPS`
- OS アップデート / 全アプリ: Yes。Android 16 上で direct `JobScheduler` / `JobService` を使うアプリに targetSdkVersion と無関係に影響し得る。
- targetSdkVersion 36 以上: No。AOSP の abandoned job 判定・timeout stop reason 設定経路に targetSdkVersion 36 gate は見つからない。
- 必須条件: `onStartJob()` で非同期継続し、`JobParameters` strong reference を失い、`jobFinished()` を呼ばないまま timeout すること。
- Compat Change ID:
  - `OVERRIDE_HANDLE_ABANDONED_JOBS` = `372529068`
- Compat既定状態:
  - `@Disabled` / `@Overridable`
- Semantics:
  - override enabled の場合は abandoned handling / `STOP_REASON_TIMEOUT_ABANDONED` reporting を抑止する方向に働く。

<a id="影響対象who-is-affected"></a>

### 影響対象

- JobScheduler を直接使うアプリ。
- JobService を独自実装しているアプリ。
- `onStartJob()` から非同期処理を開始するアプリ。
- `JobParameters` を strong reference として保持していないアプリ。
- `jobFinished()` 呼び出し漏れがあり得るアプリ。
- timeout / retry / reschedule を前提にしているアプリ。
- stop reason を `STOP_REASON_TIMEOUT` としてしか扱っていないアプリ。
- `JobParameters#getStopReason()` をログ化していないアプリ。
- repeated timeout / job frequency mitigation に影響を受けるアプリ。

## 検証と未確認

- WorkManager・DownloadManagerの非影響に関する説明は公式文書に基づく。Jetpack側の詳細実装とAndroid 15製品ビルドの有効化状態まで確認したものではない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/all/core-functionality/abandoned-empty-jobs-stop-reason.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/all/core-functionality/abandoned-empty-jobs-stop-reason.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/all/core-functionality/abandoned-empty-jobs-stop-reason.md#要約の補足記録)を参照する。

<a id="human-decision-placeholder"></a>

### 所有者の判断

最終優先度:
- Critical / High / Medium / Low

判断（Decision）:
- Explain / Monitor / Ignore / Further investigation required

補足:
- 最終優先度、顧客通知要否、release readiness は repository owner が判断する。
