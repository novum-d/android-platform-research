<a id="abandoned-empty-jobs-stop-reason-調査レポート"></a>

# 放棄された空ジョブの停止理由 調査レポート

## 結論と対応

JobParametersがGCされjobFinishedが呼ばれていないtimeoutにSTOP_REASON_TIMEOUT_ABANDONEDが割り当てられる。 条件変更。定数と基本cleanerはr36にもあり、r4では372529068による逆向き抑止と実行状態チェックを追加。単なる新定数追加ではない。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: High
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- direct `JobService` で `onStartJob()` が true を返す場合、`JobParameters` を strong reference として保持する。
- 非同期 work 完了時に必ず `JobService#jobFinished(params, wantsReschedule)` を呼ぶ。
- `onStartJob()` 内で完了できる work は false を返し、active job として残さない。

### 主な未確認・制約

- WorkManager・DownloadManagerの非影響に関する説明は公式文書に基づく。Jetpack側の詳細実装とAndroid 15製品ビルドの有効化状態まで確認したものではない。
- WorkManager/DownloadManager非影響は公式説明であり、Jetpack/DownloadProviderやAndroid15製品flagは今回の再検証範囲に含まない。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Android16上、JobSchedulerを直接使いJobParametersを保持せずtimeoutするjob。 372529068=OVERRIDE_HANDLE_ABANDONED_JOBSは@Disabled/@Overridable。handleAbandonedJobs flag有効かつoverride無効・isAbandonedでTIMEOUT_ABANDONED。target36条件なし。

### OS更新・targetSdkVersion・Compat条件

372529068=OVERRIDE_HANDLE_ABANDONED_JOBSは@Disabled/@Overridable。handleAbandonedJobs flag有効かつoverride無効・isAbandonedでTIMEOUT_ABANDONED。target36条件なし。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- direct `JobService` で `onStartJob()` が true を返す場合、`JobParameters` を strong reference として保持する。
- 非同期 work 完了時に必ず `JobService#jobFinished(params, wantsReschedule)` を呼ぶ。
- `onStartJob()` 内で完了できる work は false を返し、active job として残さない。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-15.0.0_r36` の期待挙動: Android 15 r36にもSTOP_REASON_TIMEOUT_ABANDONED=16、JobParametersのcleaner、放棄検出、timeout時の理由設定と失敗回数に応じたバックオフの準備実装がある。handleAbandonedJobsフラグに依存し、372529068による抑止はない。製品版での有効化状態は未確認。
- 比較先・旧target（35）の期待挙動: Android 16 r4／targetSdkVersion 35でも、JobParametersを保持せずjobFinished()を呼ばないjobが放棄状態のままtimeoutすると、handleAbandonedJobs有効かつ372529068無効ならTIMEOUT_ABANDONEDになる。頻発回数が閾値を超えると強いバックオフを使う。
- 比較先・新target（36）の期待挙動: Android 16 r4／targetSdkVersion 36でも、35と同じ条件で放棄timeoutとバックオフが適用される。372529068は既定無効の抑止用変更であり、target36で初めて有効になる変更ではない。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- WorkManager・DownloadManagerの非影響に関する説明は公式文書に基づく。Jetpack側の詳細実装とAndroid 15製品ビルドの有効化状態まで確認したものではない。
- WorkManager/DownloadManager非影響は公式説明であり、Jetpack/DownloadProviderやAndroid15製品flagは今回の再検証範囲に含まない。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Abandoned empty jobs stop reason](https://developer.android.com/about/versions/16/behavior-changes-all#abandoned-job-stop-reason)
- 検証対象の説明: JobParametersがGCされjobFinishedが呼ばれていないtimeoutにSTOP_REASON_TIMEOUT_ABANDONEDが割り当てられる。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/frameworks/base` / `apex/jobscheduler/framework/java/android/app/job/JobParameters.java` — `OVERRIDE_HANDLE_ABANDONED_JOBS|STOP_REASON_TIMEOUT_ABANDONED =|enableCleaner\(|JobCleanupCallback`。JobParameters GC→abandoned callback、定数と逆向きcompat override。
- `platform/frameworks/base` / `apex/jobscheduler/framework/java/android/app/job/JobServiceEngine.java` — `enableCleaner|disableCleaner|MSG_JOB_FINISHED`。onStartJobの継続とjobFinished時のcleaner lifecycle。
- `platform/frameworks/base` / `apex/jobscheduler/service/java/com/android/server/job/JobServiceContext.java` — `OVERRIDE_HANDLE_ABANDONED_JOBS|STOP_REASON_TIMEOUT_ABANDONED|doHandleAbandonedJob`。実行中jobのabandoned stateとtimeout理由の分岐。
- `platform/frameworks/base` / `apex/jobscheduler/service/java/com/android/server/job/JobSchedulerService.java` — `shouldUseAggressiveBackoff|ABANDONED_JOB_TIMEOUTS_BEFORE_AGGRESSIVE_BACKOFF|numAbandonedFailures\+\+`。閾値を超える放棄失敗のaggressive/exponential backoff。

### 差分解釈

条件変更。定数と基本cleanerはr36にもあり、r4では372529068による逆向き抑止と実行状態チェックを追加。単なる新定数追加ではない。

比較元で確認した挙動: Android 15 r36にもSTOP_REASON_TIMEOUT_ABANDONED=16、JobParametersのcleaner、放棄検出、timeout時の理由設定と失敗回数に応じたバックオフの準備実装がある。handleAbandonedJobsフラグに依存し、372529068による抑止はない。製品版での有効化状態は未確認。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「372529068=OVERRIDE_HANDLE_ABANDONED_JOBSは@Disabled/@Overridable。handleAbandonedJobs flag有効かつoverride無効・isAbandonedでTIMEOUT_ABANDONED。target36条件なし。」であり、分類 `OS_UPDATE_ALL_APPS` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

WorkManager・DownloadManagerの非影響に関する説明は公式文書に基づく。Jetpack側の詳細実装とAndroid 15製品ビルドの有効化状態まで確認したものではない。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

JobParametersがGCされjobFinishedが呼ばれていないtimeoutにSTOP_REASON_TIMEOUT_ABANDONEDが割り当てられる。 条件変更。定数と基本cleanerはr36にもあり、r4では372529068による逆向き抑止と実行状態チェックを追加。単なる新定数追加ではない。 信頼度はHigh。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 15 → Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 要約: [放棄された空ジョブの停止理由 調査レポートの要約](../../../summaries/all/core-functionality/abandoned-empty-jobs-stop-reason-summary.md)
- 詳細な再検証記録: [全件台帳](../../../analysis/REVALIDATION_2026-12-08.md)、[コマンド・出力指紋](../../../analysis/REVALIDATION_2026-12-08.json)

### AOSP証拠ワークスペース

ローカル作業ツリーを証拠には使用せず、以下の明示タグを使用した。パスが移管された場合はprojectをまたいだ比較を分けて記録する。

#### `platform/frameworks/base`

- 公式リモートURL: https://android.googlesource.com/platform/frameworks/base
- チェックアウト先: `frameworks-base`
- 比較元タグ・解決済みコミット: `android-15.0.0_r36` → `396d32905ded85c082232bc510b525c9e372e585`
- 比較先タグ・解決済みコミット: `android-16.0.0_r4` → `45034f0663f960d9ee5fb0a101a4732b71f6e2f4`
- 作業ツリーの変更リスク: 確認時clean。タグを明示し、作業ツリー差分を証拠に混ぜていない。
- 比較コマンド:

```sh
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- apex/jobscheduler/framework/java/android/app/job/JobParameters.java
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- apex/jobscheduler/framework/java/android/app/job/JobServiceEngine.java
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- apex/jobscheduler/service/java/com/android/server/job/JobServiceContext.java
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- apex/jobscheduler/service/java/com/android/server/job/JobSchedulerService.java
```

## 所有者の判断

最終優先度:
- Critical / High / Medium / Low

判断（Decision）:
- Explain / Monitor / Ignore / Further investigation required

補足:
- 最終優先度、顧客通知要否、release readiness は repository owner が判断する。

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `OS_UPDATE_ALL_APPS` → `OS_UPDATE_ALL_APPS`。信頼度: High → High。
- 今回の差分解釈: 条件変更。定数と基本cleanerはr36にもあり、r4では372529068による逆向き抑止と実行状態チェックを追加。単なる新定数追加ではない。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

Android 16 では、`JobService#onStartJob()` から非同期処理を開始した direct `JobScheduler` 利用アプリが、`JobParameters` への strong reference を失い、`jobFinished()` を呼ばないまま timeout した場合、従来の一般的な `STOP_REASON_TIMEOUT` ではなく、`STOP_REASON_TIMEOUT_ABANDONED` として報告される。

これは targetSdkVersion 36 化だけで発生する変更ではなく、Android 16 all apps の OS behavior change として扱う。targetSdkVersion 35 のままでも、該当する direct JobScheduler / JobService lifecycle bug がある場合は影響し得る。

この stop reason は単なるログ値ではなく、app 側が `JobParameters` lifecycle bug を検出するための signal である。さらに、同じ job で abandoned timeout が繰り返されると、AOSP では abandoned failure count を使って aggressive backoff に切り替える経路があるため、job frequency が下がる可能性がある。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: High

#### 最初に確認する対応候補

- direct `JobService` で `onStartJob()` が true を返す場合、`JobParameters` を strong reference として保持する。

- 非同期 work 完了時に必ず `JobService#jobFinished(params, wantsReschedule)` を呼ぶ。

- `onStartJob()` 内で完了できる work は false を返し、active job として残さない。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- WorkManager・DownloadManagerの非影響に関する説明は公式文書に基づく。Jetpack側の詳細実装とAndroid 15製品ビルドの有効化状態まで確認したものではない。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- `OS_UPDATE_ALL_APPS`

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 16 に OS アップデートしただけで適用されるか | Yes | 公式 all apps ページに掲載。AOSP の abandoned job 判定・stop reason 設定経路に targetSdkVersion 36 gate は見つからない。 |
| targetSdkVersion 36 以上が必要か | No | `JobServiceContext` / `JobParameters` / `JobSchedulerService` の abandoned job 経路は `Flags.handleAbandonedJobs()` と compat override を見るが、targetSdkVersion 36 を参照しない。 |
| 追加の実行時条件があるか | Yes | 直接 `JobScheduler` / `JobService` を使い、`onStartJob()` で非同期継続を示した後、`JobParameters` への strong reference を失い、`jobFinished()` を呼ばないまま timeout する場合。 |
| 新しい stop reason があるか | Yes | `JobParameters.STOP_REASON_TIMEOUT_ABANDONED = 16`。API surface 上は Android 15 tag にも flagged API として存在するが、Android 16 all apps 変更として公式文書が案内している。 |
| mitigation があるか | Yes | abandoned timeout 回数を `mNumAbandonedFailures` として数え、閾値超過後に aggressive backoff を使う経路がある。 |
| Compat Change ID が関係するか | Yes | Hidden compat change `OVERRIDE_HANDLE_ABANDONED_JOBS = 372529068`。`@Disabled` / `@Overridable`。enabled の場合は abandoned handling / report を抑止する方向に働く。 |

<a id="適用条件分類applicability-classification"></a>

#### 適用条件分類

適用される条件:
- [x] OS update / all apps on Android 16 regardless of targetSdkVersion
- [ ] targetSdkVersion >= 36 on Android 16+
- [ ] targetSdkVersion >= 36, with additional runtime conditions
- [ ] Mainline / Google Play system update dependent
- [ ] API addition only, not a behavior change
- [ ] Unknown / needs more evidence

必要な実行時条件:
- Androidバージョン: Android 16
- targetSdkVersion: 条件なし。35 と 36 の両方で同じ platform behavior が期待される。
- API condition: direct `JobScheduler` / `JobService` usage。
- Lifecycle condition: `onStartJob()` が true を返す、または job が active のまま非同期継続する。
- Bug condition: `JobParameters` strong reference を失い、`JobService#jobFinished(JobParameters, boolean)` を呼べない状態になる。
- Timeout condition: job が最大実行時間まで到達し、timeout stop が発生する。
- Mitigation condition: `STOP_REASON_TIMEOUT_ABANDONED` が繰り返し発生し、abandoned failure count が閾値を超える。

Compat framework:
- Change ID: `372529068`
- 変更名: `OVERRIDE_HANDLE_ABANDONED_JOBS`
- 既定状態: `@Disabled`
- テスト時の切替可否: Yes。`@Overridable`
- Semantics: enabled のとき abandoned job handling と `STOP_REASON_TIMEOUT_ABANDONED` reporting を抑止する方向に働く。
- Official compat framework page: 2026-07-04 時点の検索では該当名 / ID は見つからなかった。AOSP hidden compat change として確認した。

分類信頼度:
- High

分類根拠:
- 公式文書ページ: `behavior-changes-all` の `Abandoned empty jobs stop reason`。
- AOSPのtargetSdkVersion条件: abandoned job 判定・stop reason 設定経路には見つからない。
- Compat frameworkの項目: AOSP `JobParameters.OVERRIDE_HANDLE_ABANDONED_JOBS`。
- 期待挙動: Android 16 / targetSdkVersion 35 と Android 16 / targetSdkVersion 36 で同じ。

<a id="変更内容what-changed"></a>

#### 変更内容

##### 新しい stop reason

- `JobParameters.STOP_REASON_TIMEOUT_ABANDONED = 16` は、job が timeout し、かつ system が `JobParameters` strong reference 喪失により `jobFinished()` が呼べない可能性を検出した場合に使われる。
- `JobParameters#getStopReason()` はアプリが `onStopJob(JobParameters)` で stop reason を参照する API。
- API surface 上は Android 15 tag にも flagged API として存在する。したがって、本件は「定数が r15 から r16 で単純追加された」差分ではなく、Android 16 の all apps behavior として abandoned job を検出・報告・mitigation する項目として扱う。

##### abandoned job 判定

- `JobServiceEngine` は `MSG_EXECUTE_JOB` で `params.enableCleaner()` を呼び、`onStartJob(params)` を実行する。
- `onStartJob()` が false を返した場合は `params.disableCleaner()` する。
- `jobFinished(params, wantsReschedule)` が呼ばれる場合も `params.disableCleaner()` してから system callback へ完了通知する。
- `JobParameters.JobCleanupCallback` は cleaner が有効な状態で `JobParameters` が GC された場合、`IJobCallback.handleAbandonedJob(jobId)` を呼ぶ。
- `JobServiceContext.doHandleAbandonedJob()` は実行中の jobId と一致する場合だけ `JobStatus#setAbandoned(true)` を設定する。

##### timeout 時の分岐

- `JobServiceContext.handleOpTimeoutLocked()` は job が最大実行時間に到達した場合、通常は `STOP_REASON_TIMEOUT` / `INTERNAL_STOP_REASON_TIMEOUT` を設定する。
- `Flags.handleAbandonedJobs()` が有効で、hidden compat override が enabled ではなく、running job が `isAbandoned()` の場合、`STOP_REASON_TIMEOUT_ABANDONED` / `INTERNAL_STOP_REASON_TIMEOUT_ABANDONED` に切り替える。

<a id="repeated-abandoned-occurrences-mitigation"></a>

##### 放棄ジョブが繰り返される場合の抑制処理

- `JobSchedulerService#getRescheduleJobForFailureLocked()` は `INTERNAL_STOP_REASON_TIMEOUT_ABANDONED` の場合、`numAbandonedFailures` と `numFailures` を増やす。
- `shouldUseAggressiveBackoff()` は abandoned failure count が `ABANDONED_JOB_TIMEOUTS_BEFORE_AGGRESSIVE_BACKOFF` を超える場合、aggressive backoff を使う。
- default threshold は 3。つまり、実装上は count が 3 を超えた後に aggressive backoff 判定が true になる。

<a id="期待挙動マトリクスrequired-os--targetsdkversion-matrix"></a>

#### 期待挙動マトリクス

| OS | targetSdkVersion | 期待挙動 | 顧客向け説明での扱い |
| --- | --- | --- | --- |
| Android 15 | 35 | Android 16 の all-apps behavior としては扱わない。flagged API / 準備コードは存在し得るため、実機 build の flag 状態を記録する。 | baseline。 |
| Android 16 | 35 | 条件を満たす direct JobScheduler job では `STOP_REASON_TIMEOUT_ABANDONED` と mitigation が発生し得る。 | OS update impact。 |
| Android 16 | 36 | targetSdkVersion 35 と同じ期待挙動。targetSdkVersion 36 gate は見つからない。 | OS update impact。targetSdkVersion 36 化と混ぜない。 |
| Android 15 | 36 | targetSdkVersion 36 の値だけでは Android 16 all-apps behavior は発生しない。比較する場合は platform / flag 状態を明記する。 | targetSdkVersion 36 単独影響ではないことの比較対象。 |

<a id="詳細マトリクスrequired-scenario-matrix"></a>

#### 詳細マトリクス

| シナリオ | 期待挙動 | 根拠 / 備考 |
| --- | --- | --- |
| Android 16 / targetSdkVersion 35 / direct JobScheduler | 条件を満たすと影響あり。 | targetSdkVersion gate なし。 |
| Android 16 / targetSdkVersion 36 / direct JobScheduler | targetSdkVersion 35 と同じ。 | targetSdkVersion gate なし。 |
| Android 16 / JobService keeps strong JobParameters reference | abandoned 判定されにくい。timeout しても通常 timeout 側。 | cleaner が GC されない。 |
| Android 16 / JobService loses JobParameters reference | cleaner callback により abandoned mark され得る。 | `JobCleanupCallback#run()`。 |
| Android 16 / jobFinished() called | cleaner が disabled になり正常完了扱い。 | `MSG_JOB_FINISHED`。 |
| Android 16 / jobFinished() not called | active job が timeout し得る。JobParameters 喪失時は abandoned timeout。 | `handleOpTimeoutLocked()`。 |
| Android 16 / timeout with retained JobParameters | `STOP_REASON_TIMEOUT`。 | `isAbandoned()` false。 |
| Android 16 / timeout with abandoned JobParameters | `STOP_REASON_TIMEOUT_ABANDONED`。 | flag enabled + override disabled + `isAbandoned()`。 |
| Android 16 / STOP_REASON_TIMEOUT | 通常 timeout。 | non-abandoned / flag disabled / override enabled。 |
| Android 16 / STOP_REASON_TIMEOUT_ABANDONED | probable abandoned timeout。 | `STOP_REASON_TIMEOUT_ABANDONED = 16`。 |
| Android 16 / single abandoned occurrence | stop reason として観測。frequency mitigation は閾値次第。 | count increment。 |
| Android 16 / frequent abandoned occurrences | aggressive backoff により job frequency が下がり得る。 | threshold default 3、count > threshold で true。 |
| Android 16 / mitigation reduces job frequency | reschedule backoff policy が exponential/aggressive 側になる。 | `shouldUseAggressiveBackoff()`。 |
| Android 16 / WorkManager task | 公式文書上は非影響。WorkManager が lifecycle を管理。 | Jetpack 詳細は外部 evidence。 |
| Android 16 / DownloadManager task | 公式文書上は非影響。DownloadManager が lifecycle を管理。 | DownloadProvider 詳細は別 repo / module evidence。 |
| Android 16 / AsyncTask usage | 公式文書上は非影響。ただし direct JobService 内で AsyncTask を自前利用し `jobFinished()` を漏らす場合は direct JobScheduler bug として扱う。 | JobScheduler lifecycle 管理との境界に注意。 |
| Android 16 / app logs JobParameters#getStopReason() | `STOP_REASON_TIMEOUT_ABANDONED` を検出可能。 | recommended。 |
| Android 16 / app does not log stop reason | abandoned lifecycle bug の発見が遅れる。 | customer risk。 |
| Android 15 / targetSdkVersion 36 / same app behavior if technically comparable | Android 16 all-apps behavior ではない。flag 状態を記録して比較。 | API surface だけで同一挙動とは判断しない。 |

<a id="影響対象affected-apps"></a>

#### 影響対象

- JobScheduler を直接使うアプリ。
- JobService を独自実装しているアプリ。
- `onStartJob()` から非同期処理を開始するアプリ。
- `JobParameters` を strong reference として保持していないアプリ。
- `jobFinished()` 呼び出し漏れがあり得るアプリ。
- timeout / retry / reschedule を前提にしているアプリ。
- stop reason を `STOP_REASON_TIMEOUT` としてしか扱っていないアプリ。
- `JobParameters#getStopReason()` をログ化していないアプリ。
- repeated timeout / job frequency mitigation に影響を受けるアプリ。
- WorkManager を使うアプリ。
- DownloadManager を使うアプリ。
- AsyncTask を使う legacy app。

<a id="顧客向け説明customer-facing-explanation"></a>

#### 顧客向け説明

Android 16 では、直接 `JobScheduler` / `JobService` を使うアプリで、非同期 job の `JobParameters` を失い、`jobFinished()` を呼ばないまま timeout した場合、`STOP_REASON_TIMEOUT_ABANDONED` が報告される可能性があります。これは targetSdkVersion 36 に上げた時だけの変更ではなく、Android 16 へ OS アップデートした時の all-apps behavior として説明してください。

この stop reason は、job が単に長時間実行されたというよりも、アプリが job lifecycle を失っている可能性を示す診断 signal です。頻発すると backoff が強くなり、job の再実行頻度が下がる可能性があります。WorkManager、DownloadManager、AsyncTask など lifecycle を管理する API を使っている場合は公式文書上は非影響ですが、direct JobService 内で自前非同期処理を行う場合は `JobParameters` の保持と `jobFinished()` の呼び出しを確認してください。

### 対応と検証

<a id="テスト観点testing-guidance"></a>

#### テスト観点

##### OS / targetSdkVersion 比較

- Android 15 端末上の targetSdkVersion 35。
- Android 16 端末上の targetSdkVersion 35。
- Android 16 端末上の targetSdkVersion 36。
- Android 15 端末上の targetSdkVersion 36 が検証可能な場合の比較。

<a id="direct-jobscheduler-lifecycle"></a>

##### JobSchedulerを直接利用する場合のライフサイクル

- direct JobScheduler / JobService 実装。
- `onStartJob()` で true を返す async job。
- `JobParameters` を strong reference で保持する場合。
- `JobParameters` reference を意図的に失う場合。
- `jobFinished()` を呼ぶ場合。
- `jobFinished()` を呼ばない場合。
- normal timeout。
- abandoned timeout。

<a id="stop-reason--mitigation"></a>

##### 停止理由と抑制処理

- `JobParameters#getStopReason()`。
- `STOP_REASON_TIMEOUT`。
- `STOP_REASON_TIMEOUT_ABANDONED`。
- repeated abandoned occurrences。
- mitigation による job frequency 低下。
- dumpsys jobscheduler / logs / metrics の確認。
- retry / reschedule / backoff behavior。
- user-visible failure / silent failure。
- lifecycle fix 後に `STOP_REASON_TIMEOUT_ABANDONED` が減ること。
- regression testing for long-running jobs。

<a id="managed-apis"></a>

##### マネージドAPI

- WorkManager 実装。
- DownloadManager 実装。
- AsyncTask usage。
- managed API では lifecycle が管理されるという公式非影響主張を実機挙動で確認。

<a id="推奨対応候補recommended-action-candidates"></a>

#### 対応候補

- direct `JobService` で `onStartJob()` が true を返す場合、`JobParameters` を strong reference として保持する。
- 非同期 work 完了時に必ず `JobService#jobFinished(params, wantsReschedule)` を呼ぶ。
- `onStartJob()` 内で完了できる work は false を返し、active job として残さない。
- `JobParameters#getStopReason()` をログ化し、`STOP_REASON_TIMEOUT_ABANDONED` を `STOP_REASON_TIMEOUT` と分けて集計する。
- `STOP_REASON_TIMEOUT_ABANDONED` が発生した jobId / namespace / source package / retry count / backoff を記録する。
- frequent occurrences がある場合、job frequency mitigation の前に app lifecycle bug を修正する。
- WorkManager / DownloadManager に移行できる work は managed API への移行を検討する。

### 調査の根拠

<a id="公式ドキュメント確認original-documentation"></a>

#### 公式ドキュメント確認

<a id="原文statements"></a>

##### 原文

公式文書では次を説明している。

- abandoned job は、job に関連付く `JobParameters` object が garbage collected された一方で、完了通知として `JobService#jobFinished(JobParameters, boolean)` が呼ばれていない場合に発生する。
- これは、アプリが認識しないまま job が実行・再スケジュールされている可能性を示す。
- `JobScheduler` に依存し、`JobParameters` の strong reference を維持せず、timeout するアプリには、従来の `STOP_REASON_TIMEOUT` ではなく新しい `STOP_REASON_TIMEOUT_ABANDONED` が付与される。
- 新しい abandoned stop reason が頻発する場合、system は job frequency を減らす mitigation を行う。
- アプリは新しい stop reason を使い、abandoned job を検出・削減すべき。
- WorkManager、AsyncTask、DownloadManager を使う場合は、それらの API が job lifecycle を管理するため影響を受けない。

<a id="ドキュメント差分確認documentation-delta"></a>

##### ドキュメント差分確認

- 依頼された Original statements と、2026-07-04 時点で確認した公式本文に実質的な差分はない。
- 公式ページは `behavior-changes-all` であり、targetSdkVersion 36 専用ページではない。

<a id="aosp-調査aosp-investigation"></a>

#### AOSP 調査

<a id="関連ファイルrelated-files"></a>

##### 関連ファイル

- `frameworks-base/apex/jobscheduler/framework/java/android/app/job/JobParameters.java`
- `frameworks-base/apex/jobscheduler/framework/java/android/app/job/JobService.java`
- `frameworks-base/apex/jobscheduler/framework/java/android/app/job/JobServiceEngine.java`
- `frameworks-base/apex/jobscheduler/framework/aconfig/job.aconfig`
- `frameworks-base/apex/jobscheduler/service/java/com/android/server/job/JobServiceContext.java`
- `frameworks-base/apex/jobscheduler/service/java/com/android/server/job/JobSchedulerService.java`
- `frameworks-base/apex/jobscheduler/service/java/com/android/server/job/controllers/JobStatus.java`
- `frameworks-base/apex/jobscheduler/service/java/com/android/server/job/JobStore.java`
- `frameworks-base/core/api/current.txt`
- `frameworks-base/services/tests/mockingservicestests/src/com/android/server/job/JobServiceContextTest.java`
- `frameworks-base/services/tests/mockingservicestests/src/com/android/server/job/JobSchedulerServiceTest.java`

<a id="checkout-hygiene"></a>

##### チェックアウトの状態確認

- `frameworks-base` は status 確認時点で clean。
- `android-15.0.0_r36` と `android-16.0.0_r4` tag が存在することを確認した。
- local working tree の未追跡ファイルや別作業ファイルは AOSP evidence として扱っていない。

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Android 15の基準動作 | Android 16 behavior | このコードパスを根拠にする理由 |
| --- | --- | --- | --- |
| `JobParameters.STOP_REASON_TIMEOUT_ABANDONED` | `@FlaggedApi(Flags.FLAG_HANDLE_ABANDONED_JOBS)` として定義済み。 | 同じ値 `16` として public API surface に存在。 | アプリが `getStopReason()` で観測する stop reason の public API 根拠。 |
| `JobParameters.OVERRIDE_HANDLE_ABANDONED_JOBS` | r15 には見つからない。 | `@ChangeId` / `@Disabled` / `@Overridable`、ID `372529068` として追加。 | Android 16 で abandoned handling を compat override できる根拠。 |
| `JobParameters.enableCleaner()` / `disableCleaner()` | cleaner を有効化 / 無効化するが、hidden compat override gate はない。 | `Flags.handleAbandonedJobs()` と `OVERRIDE_HANDLE_ABANDONED_JOBS` を見て cleaner 処理を有効化 / 抑止する。 | `JobParameters` GC による abandoned detection の入口。 |
| `JobParameters.JobCleanupCallback.run()` | cleaner が有効なら `mCallback.handleAbandonedJob(mJobId)` を呼ぶ。 | 同左。 | `JobParameters` GC から system callback へ到達する根拠。 |
| `JobServiceEngine.JobHandler#MSG_EXECUTE_JOB` | `onStartJob(params)` の前に `params.enableCleaner()` を呼び、work ongoing でなければ disable。 | 同左。 | `onStartJob()` で非同期継続する job だけ abandoned risk が残る根拠。 |
| `JobServiceEngine.JobHandler#MSG_JOB_FINISHED` | `jobFinished()` 時に `params.disableCleaner()` してから `callback.jobFinished()` を呼ぶ。 | 同左。 | 正常完了時に abandoned と判定されない根拠。 |
| `JobService#onStartJob()` / `jobFinished()` | `onStartJob()` が true の場合、`jobFinished()` まで active と説明。 | 同左。 | app developer が守るべき lifecycle contract の根拠。 |
| `JobServiceContext.doHandleAbandonedJob()` | running jobId と一致すれば `JobStatus#setAbandoned(true)`。 | running state check がより明確化され、実行中 job だけ abandoned mark する。 | GC callback から job status へ abandoned state を反映する根拠。 |
| `JobStatus#mIsAbandoned` | `jobFinished()` なしで `JobParameters` strong reference が失われた可能性を保持。 | 同左。 | timeout 時の分岐条件 `isAbandoned()` の根拠。 |
| `JobServiceContext.handleOpTimeoutLocked()` | flag enabled かつ `isAbandoned()` の場合は `STOP_REASON_TIMEOUT_ABANDONED` に切り替える準備コードあり。 | flag enabled、override disabled、`isAbandoned()` の場合に `STOP_REASON_TIMEOUT_ABANDONED` に切り替える。 | `STOP_REASON_TIMEOUT` から `STOP_REASON_TIMEOUT_ABANDONED` へ変わる直接根拠。 |
| `JobSchedulerService#getRescheduleJobForFailureLocked()` | abandoned internal reason の場合 `numAbandonedFailures` と `numFailures` を増やす準備コードあり。 | flag enabled、override disabled の場合に abandoned failure として数え、backoff policy に反映する。 | frequent occurrences の mitigation 根拠。 |
| `JobSchedulerService#shouldUseAggressiveBackoff()` | abandoned failure count が threshold を超えると true。 | uid ごとの compat override を見たうえで true / false を返す。 | job frequency mitigation の具体的実装根拠。 |
| `JobServiceContextTest` | abandoned / non-abandoned timeout の stop reason を検証。 | flag enabled + override disabled で abandoned timeout が `STOP_REASON_TIMEOUT_ABANDONED`、override enabled / flag disabled / non-abandoned では `STOP_REASON_TIMEOUT` になることを検証。 | 分岐条件の test evidence。 |
| `JobSchedulerServiceTest` | abandoned timeout count と aggressive backoff を検証。 | threshold 超過で aggressive backoff が true、override enabled では false になることを検証。 | mitigation の test evidence。 |

必須記入項目（Required context）:
- 入口 / 呼出元: direct `JobScheduler` job が `JobService#onStartJob(JobParameters)` を受ける。アプリが true を返して非同期 work を続ける場合、`JobParameters` は後続の `jobFinished()` に必要な job handle になる。
- 実行経路: `JobSchedulerService` -> `JobServiceContext` -> app `JobServiceEngine` -> `onStartJob(params)` -> cleaner enabled -> `JobParameters` GC -> `IJobCallback.handleAbandonedJob()` -> `JobStatus#setAbandoned(true)` -> timeout -> `STOP_REASON_TIMEOUT_ABANDONED`。
- Why relevant: 公式文書が述べる `JobParameters` GC、`jobFinished()` 未呼び出し、timeout、new stop reason、frequency mitigation を直接実装している経路。
- Excluded code paths: `ANR_PRE_UDC_APIS_ON_SLOW_RESPONSES`、network permission job changes、unsupported bias usage など JobScheduler 内の targetSdk gated compat changes は今回の abandoned stop reason とは別経路のため除外した。

<a id="差分解釈diff-interpretation"></a>

##### 差分解釈

| 確認した差分 | 解釈 | Behavior Change との関係 | 信頼度 |
| --- | --- | --- | --- |
| Android 16 `JobParameters` に `OVERRIDE_HANDLE_ABANDONED_JOBS = 372529068` が追加され、`enableCleaner()` / `disableCleaner()` が flag と override を見る。 | Changed condition / added compat override。abandoned detection を package / uid 単位で抑止できる hidden testing path が追加。 | default behavior は abandoned handling。override enabled は例外。 | High |
| `JobServiceContext.handleOpTimeoutLocked()` が `OVERRIDE_HANDLE_ABANDONED_JOBS` を見たうえで `STOP_REASON_TIMEOUT_ABANDONED` に切り替える。 | Changed condition。timeout reason と abandoned timeout reason を明確に分岐。 | 公式の「STOP_REASON_TIMEOUT ではなく STOP_REASON_TIMEOUT_ABANDONED」を支持。 | High |
| `JobSchedulerService#getRescheduleJobForFailureLocked()` / `shouldUseAggressiveBackoff()` が abandoned count と compat override を見る。 | Changed condition / mitigation behavior。頻発時に aggressive backoff を適用。 | 公式の「frequent occurrences で job frequency を下げる mitigation」を支持。 | High |
| API surface では Android 15 tag にも `STOP_REASON_TIMEOUT_ABANDONED` が flagged API として存在。 | No simple API-addition diff。Android 16 behavior change は public constant の単純追加ではない。 | API addition only ではなく all-apps behavior change として扱う。 | Medium |
| abandoned job 判定経路に targetSdkVersion 36 gate は見つからない。 | No targetSdk gate found。 | `OS_UPDATE_ALL_APPS` 分類を支持。 | High |

<a id="facts--observations--hypotheses--conclusions"></a>

#### 事実・観察・仮説・調査上の結論

<a id="facts"></a>

##### 事実

- 公式文書は Android 16 all apps ページで `Abandoned empty jobs stop reason` を説明している。
- `JobParameters.STOP_REASON_TIMEOUT_ABANDONED` は `@FlaggedApi(Flags.FLAG_HANDLE_ABANDONED_JOBS)` の public constant として存在する。
- `JobServiceEngine` は `onStartJob()` 前に cleaner を有効化し、`onStartJob()` が false を返す場合と `jobFinished()` 呼び出し時に cleaner を無効化する。
- `JobParameters` cleaner は有効状態で GC されると `handleAbandonedJob(jobId)` を呼ぶ。
- `JobServiceContext` は実行中 job と callback / jobId が一致する場合だけ `JobStatus#setAbandoned(true)` を設定する。
- timeout 時に abandoned と判定されていれば `STOP_REASON_TIMEOUT_ABANDONED` が設定される。
- repeated abandoned timeout は abandoned failure count として reschedule backoff に反映される。

<a id="observations"></a>

##### 観察

- `STOP_REASON_TIMEOUT_ABANDONED` は Android 15 tag の API surface にも flagged API として存在するため、r15 -> r16 の単純な API 追加とは言い切れない。
- Android 16 では hidden compat override `OVERRIDE_HANDLE_ABANDONED_JOBS` が追加され、検証や互換性対応で abandoned handling を抑止できる構造になっている。
- `STOP_REASON_TIMEOUT_ABANDONED` は「確実に app が abandoned した」という断定ではなく、「system が jobFinished() を呼べない状態を検出した probable abandoned signal」として扱うべき。
- `JobParameters` の API comment は、active job を `cancel()` した場合でも strong reference を失っていると system が真の abandoned と区別できない可能性に触れている。

<a id="hypotheses"></a>

##### 仮説

- WorkManager / DownloadManager の非影響は、各 API が `JobParameters` lifecycle と `jobFinished()` 相当の完了通知を管理するためという公式説明に基づく。Jetpack WorkManager の詳細実装は AOSP `frameworks-base` 外の evidence が必要。
- Android 15 tag には flagged API と準備コードが存在するが、Android 15 製品上で同じ behavior が常に有効だったとは判断しない。公式には Android 16 all apps 変更として扱われている。

<a id="conclusions"></a>

##### 調査上の結論

- Primary classification は `OS_UPDATE_ALL_APPS`。
- Android 16 / targetSdkVersion 35 と Android 16 / targetSdkVersion 36 の期待挙動は同じ。targetSdkVersion 36 化だけでこの挙動が発生する evidence はない。
- 影響の中心は direct `JobScheduler` / custom `JobService` の lifecycle bug。`JobParameters` を保持し、必ず `jobFinished()` を呼ぶ実装では影響しにくい。
- `STOP_REASON_TIMEOUT_ABANDONED` を logging / telemetry に追加し、頻発時は app 側の lifecycle 修正を優先する。
- `STOP_REASON_TIMEOUT_ABANDONED` が頻発すると aggressive backoff により job frequency が低下し得る。

### 調査情報と参照

<a id="基本情報metadata"></a>

#### 基本情報

<a id="調査対象-android-バージョンandroid-versions"></a>

##### 調査対象 Android バージョン

比較元:
- android-15.0.0_r36

比較先:
- android-16.0.0_r4

注記:

以前のtargetSdkVersion:
- 35

対象targetSdkVersion:
- 36

<a id="behavior-change-文書behavior-change-source"></a>

##### Behavior Change 文書

文書:
- https://developer.android.com/about/versions/16/behavior-changes-all#abandoned-job-stop-reason

Page:
- Behavior changes: all apps

カテゴリ:
- Core functionality

セクション:
- Abandoned empty jobs stop reason

<a id="調査日investigation-date"></a>

##### 調査日

2026-07-04

<a id="信頼度confidence"></a>

##### 信頼度

- High

理由:
- 公式文書の all apps セクションを再確認し、依頼された Original statements と一致することを確認した。
- AOSP `JobParameters`、`JobServiceEngine`、`JobServiceContext`、`JobSchedulerService`、`JobStatus`、unit test で abandoned 判定、timeout stop reason、backoff mitigation の経路を確認した。
- targetSdkVersion 36 gate は該当経路には見つからない。
- WorkManager / DownloadManager / AsyncTask の非影響は公式文書上の主張として扱い、AOSP で確認できる direct JobScheduler lifecycle の範囲と分けて記録した。

### 所有者の判断

<a id="human-decision-placeholder"></a>


最終優先度:
- Critical / High / Medium / Low

判断（Decision）:
- Explain / Monitor / Ignore / Further investigation required

補足:
- 最終優先度、顧客通知要否、release readiness は repository owner が判断する。

### 更新・再検証履歴

#### 再検証記録（2026-08-22）

<a id="調査日investigation-date-1"></a>

##### 調査日

- 2026-08-22

<a id="公式ドキュメント再確認original-documentation-recheck"></a>

##### 公式ドキュメント再確認

- Android 16 の all-apps / target Behavior Change ページを再取得し、このレポートが参照する公式 section の掲載と適用範囲を再確認した。
- 公式ページの最終更新表示: all-apps: 2026-08-14 UTC / target: 2026-08-17 UTC。
- Android 16 compat framework 一覧も 2026-08-22 に再取得した。
- 既存の引用は短い要約として扱い、適用条件は公式ページ種別と AOSP gate の両方で再評価した。

<a id="aosp-証拠ワークスペースaosp-evidence-workspaces"></a>

##### AOSP 証拠ワークスペース


###### `platform/frameworks/base`

- AOSPプロジェクト: `platform/frameworks/base`
- 公式リモートURL: `https://android.googlesource.com/platform/frameworks/base`
- チェックアウト先: `frameworks-base/`
- 作業ツリー: Clean
- 比較元タグ / 解決済みコミット: `android-15.0.0_r36` / `396d32905ded85c082232bc510b525c9e372e585`
- 比較先タグ / 解決済みコミット: `android-16.0.0_r4` / `45034f0663f960d9ee5fb0a101a4732b71f6e2f4`
- 比較コマンド: `git -C frameworks-base diff --no-renames --name-only android-15.0.0_r36 android-16.0.0_r4`
- 作業ツリーの変更リスク・制約: なし。明示タグ比較のため working tree の内容は根拠に含めない。


<a id="ソース文脈差分解釈の再確認source-context-reviewed--diff-interpretation"></a>

##### ソース文脈・差分解釈の再確認

- 各 official remote で Android 15 / 16 の最新通常リリースタグが `android-15.0.0_r36` / `android-16.0.0_r4` のままであることを確認した。
- 上表の project-level `--name-only` 比較を再実行し、既存本文の path / symbol 別 source context、gate、追加・削除・条件変更・既定値変更・差分なしの解釈を再確認した。
- タグと解決済み commit が既存調査の比較対象から変わっていないため、本文の evidence record を別タグへ機械的に置換していない。
- 実機 Observed は新規実施していない。既存の「未実施」「未確認」および不足根拠はそのまま維持した。

<a id="事実facts"></a>

##### 事実

- `android-15.0.0_r36` と `android-16.0.0_r4` は 2026-08-22 時点の最新通常リリースタグである。
- 上表に再検証時の working tree 状態を記録し、official remote、両タグ、解決済み commit を確認した。展開中または dirty の working tree は根拠に使用していない。
- 公式 section と AOSP evidence の比較 pair は一致している。

<a id="観察observations"></a>

##### 観察

- 最新タグが変わっていないため、今回の再検証で既存の source diff 解釈を変更する新しい AOSP tag evidence は生じなかった。
- report 内に残る Medium / Low confidence、OEM / Mainline / QPR 条件、未確認の module enforcement は解消したものとして扱わない。

<a id="仮説hypotheses"></a>

##### 仮説

- 新しい仮説は追加しない。既存本文で仮説または可能性として記載した事項は、実機・製品 build・未確認 module の evidence が得られるまで事実へ昇格しない。

<a id="結論conclusions"></a>

##### 調査上の結論

- 既存本文の主分類、confidence、対応候補を維持する。既存の不足根拠がある場合はその制約も維持する。
- 全件再検証の横断記録は [`android16/analysis/REVALIDATION_2026-08-22.md`](../../../analysis/REVALIDATION_2026-08-22.md) を参照する。

<a id="human-decision"></a>

##### 所有者の判断

- この再検証では最終 priority、severity、release readiness、顧客説明優先度を変更していない。
- 人間の判断は [Android 16 Decision Log](../../../decisions/DECISION_LOG.md) を正とする。

### 要約の補足記録

[関連要約](../../../summaries/all/core-functionality/abandoned-empty-jobs-stop-reason-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

<a id="対象target"></a>

#### 対象

Android 16 Behavior Change:
- Abandoned empty jobs stop reason

公式文書:
- https://developer.android.com/about/versions/16/behavior-changes-all#abandoned-job-stop-reason

比較元:
- android-15.0.0_r36

比較先:
- android-16.0.0_r4

注記:

<a id="早見マトリクスat-a-glance-matrix"></a>

#### 早見表

| シナリオ | 期待挙動 |
| --- | --- |
| Android 16 / targetSdkVersion 35 / direct JobScheduler | 条件を満たすと `STOP_REASON_TIMEOUT_ABANDONED` が発生し得る。 |
| Android 16 / targetSdkVersion 36 / direct JobScheduler | targetSdkVersion 35 と同じ。 |
| Android 15 / targetSdkVersion 36 | Android 16 all-apps behavior としては扱わない。flag 状態を記録して比較。 |
| JobService keeps strong JobParameters reference | abandoned 判定されにくい。 |
| JobService loses JobParameters reference | cleaner callback により abandoned mark され得る。 |
| jobFinished() called | cleaner disabled、正常完了扱い。 |
| jobFinished() not called | timeout し得る。JobParameters 喪失時は abandoned timeout。 |
| timeout with retained JobParameters | `STOP_REASON_TIMEOUT`。 |
| timeout with abandoned JobParameters | `STOP_REASON_TIMEOUT_ABANDONED`。 |
| single abandoned occurrence | stop reason として観測。 |
| frequent abandoned occurrences | aggressive backoff による frequency mitigation があり得る。 |
| WorkManager task | 公式文書上は非影響。 |
| DownloadManager task | 公式文書上は非影響。 |
| AsyncTask usage | 公式文書上は非影響。ただし direct JobService 内の自前 lifecycle bug は別。 |

<a id="テスト観点test-points"></a>

#### 検証観点

| 観点 | 確認内容 |
| --- | --- |
| OS / targetSdkVersion | Android 15 target 35、Android 16 target 35、Android 16 target 36、可能なら Android 15 target 36 を比較。 |
| Direct JobScheduler | custom JobService で `onStartJob()` が true を返す非同期 job を検証。 |
| JobParameters retained | strong reference を保持し、`jobFinished()` を呼ぶ場合に abandoned が出ないこと。 |
| JobParameters lost | reference を失い、`jobFinished()` を呼ばない場合に abandoned timeout になること。 |
| Stop reason | `STOP_REASON_TIMEOUT` と `STOP_REASON_TIMEOUT_ABANDONED` を分けてログ化。 |
| Repeated occurrences | abandoned timeout を繰り返し、backoff / frequency mitigation を確認。 |
| Managed APIs | WorkManager / DownloadManager / AsyncTask で公式非影響主張を実機で確認。 |
| Diagnostics | dumpsys jobscheduler、logs、metrics、retry / reschedule / backoff behavior を確認。 |

<a id="根拠evidence"></a>

#### 根拠

- 公式文書: https://developer.android.com/about/versions/16/behavior-changes-all#abandoned-job-stop-reason
- AOSP source context:
  - `JobParameters.STOP_REASON_TIMEOUT_ABANDONED`
  - `JobParameters.OVERRIDE_HANDLE_ABANDONED_JOBS`
  - `JobParameters.enableCleaner()` / `disableCleaner()`
  - `JobParameters.JobCleanupCallback#run()`
  - `JobServiceEngine.JobHandler#MSG_EXECUTE_JOB`
  - `JobServiceEngine.JobHandler#MSG_JOB_FINISHED`
  - `JobService#onStartJob()` / `jobFinished()`
  - `JobServiceContext#doHandleAbandonedJob()`
  - `JobServiceContext#handleOpTimeoutLocked()`
  - `JobSchedulerService#getRescheduleJobForFailureLocked()`
  - `JobSchedulerService#shouldUseAggressiveBackoff()`
  - `JobServiceContextTest`
  - `JobSchedulerServiceTest`
- 差分解釈:
  - `STOP_REASON_TIMEOUT_ABANDONED` は Android 15 tag にも flagged API として存在するため、単純な API 追加ではない。
  - Android 16 では hidden compat override と abandoned handling / mitigation の条件が明確化されている。
  - targetSdkVersion 36 gate は該当経路に見つからない。

<a id="顧客向け説明customer-explanation"></a>

#### 顧客向け説明

Android 16 では、direct `JobScheduler` / `JobService` の非同期 job が `JobParameters` を失い、`jobFinished()` を呼ばずに timeout すると、`STOP_REASON_TIMEOUT_ABANDONED` が報告される可能性があります。これは targetSdkVersion 36 化の影響ではなく、Android 16 へ OS アップデートした時の all-apps behavior として説明してください。

この stop reason が出た場合、単なる timeout ではなく、アプリが job lifecycle を失っている可能性を優先的に確認します。頻発すると backoff が強くなり、job の再実行頻度が下がる可能性があります。

#### 再検証記録（2026-08-22）

- Android 16 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](abandoned-empty-jobs-stop-reason.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
