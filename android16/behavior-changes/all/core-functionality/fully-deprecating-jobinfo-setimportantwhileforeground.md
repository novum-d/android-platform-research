<a id="fully-deprecating-jobinfosetimportantwhileforeground-調査レポート"></a>

# JobInfo#setImportantWhileForegroundの全面的な非推奨化 調査レポート

## 結論と対応

setImportantWhileForeground呼出しは無視され、isImportantWhileForegroundはfalseを返す。 実効処理削除。r36のignoreImportantWhileForeground flag依存API/controller経路を、r4の無条件no-op/falseと比較した。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: High
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- `setImportantWhileForeground(` と `isImportantWhileForeground(` の利用箇所をコード検索する。
- SDK / library dependency も含めて deprecated API の内部利用有無を確認する。
- API 呼び出しが見つかった場合、その job が何を期待していたかを分類する。

### 主な未確認・制約

- 当初調査では、WorkManager内部の呼出し有無は依存バージョン別の追加確認、Android 15製品ビルドのフラグ状態は端末依存としている。保存済みジョブに旧フラグが残る場合の挙動も、実機確認候補として記録されている。
- 保存済みjobの旧flagやWorkManager/外部SDKの内部呼出しは実機・依存バージョン別に未確認。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Android16上で当該APIを利用。target36専用とは書かれていない。 targetSdkVersion gateもAPIのflag分岐もなく、APIを利用するtarget35/36の双方で同じ。

### OS更新・targetSdkVersion・Compat条件

targetSdkVersion gateもAPIのflag分岐もなく、APIを利用するtarget35/36の双方で同じ。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- `setImportantWhileForeground(` と `isImportantWhileForeground(` の利用箇所をコード検索する。
- SDK / library dependency も含めて deprecated API の内部利用有無を確認する。
- API 呼び出しが見つかった場合、その job が何を期待していたかを分類する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-15.0.0_r36` の期待挙動: Android 15 r36ではignoreImportantWhileForegroundが無効ならsetterがFLAG_IMPORTANT_WHILE_FOREGROUNDを変更し、必要に応じて優先度も変更する。getterとDoze・quota・thermalの特別扱いにも同フラグ条件の旧経路が残る。
- 比較先・旧target（35）の期待挙動: Android 16 r4／targetSdkVersion 35ではsetterは警告してbuilderを返すだけで、getterは常にfalse。JobSchedulerの各controllerも旧important flagによる特別扱いを行わない。
- 比較先・新target（36）の期待挙動: Android 16 r4／targetSdkVersion 36でも35と同じno-op／false。target36への変更ではなく、Android16の当該API実装を使うことによる差となる。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- 当初調査では、WorkManager内部の呼出し有無は依存バージョン別の追加確認、Android 15製品ビルドのフラグ状態は端末依存としている。保存済みジョブに旧フラグが残る場合の挙動も、実機確認候補として記録されている。
- 保存済みjobの旧flagやWorkManager/外部SDKの内部呼出しは実機・依存バージョン別に未確認。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Fully deprecating JobInfo#setImportantWhileForeground](https://developer.android.com/about/versions/16/behavior-changes-all#jobinfo-setimportantwhileforeground)
- 検証対象の説明: setImportantWhileForeground呼出しは無視され、isImportantWhileForegroundはfalseを返す。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/frameworks/base` / `apex/jobscheduler/framework/java/android/app/job/JobInfo.java` — `boolean isImportantWhileForeground|Builder setImportantWhileForeground`。r4は常にfalse、setterは警告してreturn this。
- `platform/frameworks/base` / `apex/jobscheduler/service/java/com/android/server/job/controllers/DeviceIdleJobsController.java` — `FLAG_IMPORTANT_WHILE_FOREGROUND|allowInIdle`。baselineのimportantによるDoze緩和が削除。
- `platform/frameworks/base` / `apex/jobscheduler/service/java/com/android/server/job/controllers/QuotaController.java` — `isJobImportant|FLAG_IMPORTANT_WHILE_FOREGROUND`。important job判定からlegacy flagが削除。
- `platform/frameworks/base` / `apex/jobscheduler/service/java/com/android/server/job/restrictions/ThermalStatusRestriction.java` — `isImportantWhileForeground|BIAS_FOREGROUND_SERVICE`。thermal例外の旧API依存経路が削除。

### 差分解釈

実効処理削除。r36のignoreImportantWhileForeground flag依存API/controller経路を、r4の無条件no-op/falseと比較した。

比較元で確認した挙動: Android 15 r36ではignoreImportantWhileForegroundが無効ならsetterがFLAG_IMPORTANT_WHILE_FOREGROUNDを変更し、必要に応じて優先度も変更する。getterとDoze・quota・thermalの特別扱いにも同フラグ条件の旧経路が残る。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「targetSdkVersion gateもAPIのflag分岐もなく、APIを利用するtarget35/36の双方で同じ。」であり、分類 `OS_UPDATE_ALL_APPS` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

当初調査では、WorkManager内部の呼出し有無は依存バージョン別の追加確認、Android 15製品ビルドのフラグ状態は端末依存としている。保存済みジョブに旧フラグが残る場合の挙動も、実機確認候補として記録されている。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

setImportantWhileForeground呼出しは無視され、isImportantWhileForegroundはfalseを返す。 実効処理削除。r36のignoreImportantWhileForeground flag依存API/controller経路を、r4の無条件no-op/falseと比較した。 信頼度はHigh。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 15 → Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 要約: [JobInfo#setImportantWhileForegroundの全面的な非推奨化 調査レポートの要約](../../../summaries/all/core-functionality/fully-deprecating-jobinfo-setimportantwhileforeground-summary.md)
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
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- apex/jobscheduler/framework/java/android/app/job/JobInfo.java
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- apex/jobscheduler/service/java/com/android/server/job/controllers/DeviceIdleJobsController.java
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- apex/jobscheduler/service/java/com/android/server/job/controllers/QuotaController.java
git -C frameworks-base diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- apex/jobscheduler/service/java/com/android/server/job/restrictions/ThermalStatusRestriction.java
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
- 今回の差分解釈: 実効処理削除。r36のignoreImportantWhileForeground flag依存API/controller経路を、r4の無条件no-op/falseと比較した。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

Android 16では、`JobInfo.Builder#setImportantWhileForeground(true)`は呼び出しても動作を変えなくなる。`FLAG_IMPORTANT_WHILE_FOREGROUND`は設定されず、warning logを出してbuilder自体を返すだけになる。`JobInfo#isImportantWhileForeground()`も常に`false`を返す。

これは targetSdkVersion 36 化による変更ではなく、Android 16 all apps の OS behavior change として扱う。targetSdkVersion 35 のままでも、Android 16 上では同じ挙動が期待される。

Android 12以降、このAPIは既にdeprecatedだった。今回のポイントはdeprecation warningではなく、Android 15ではflag状態によって残っていたimportant-while-foregroundの処理経路が、Android 16でAPIとJobScheduler controllerの両方から除去されたこと。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: High

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- 当初調査では、WorkManager内部の呼出し有無は依存バージョン別の追加確認、Android 15製品ビルドのフラグ状態は端末依存としている。保存済みジョブに旧フラグが残る場合の挙動も、実機確認候補として記録されている。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- `OS_UPDATE_ALL_APPS`

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 16 に OS アップデートしただけで適用されるか | Yes | 公式 all apps ページに掲載。Android 16 の `JobInfo.Builder#setImportantWhileForeground()` は targetSdkVersion を見ず常に ignored。 |
| targetSdkVersion 36 以上が必要か | No | AOSP の `JobInfo` / JobScheduler controller 経路に targetSdkVersion 36 gate は見つからない。 |
| 追加の実行時条件があるか | Yes | `JobInfo.Builder#setImportantWhileForeground(true)` または `JobInfo#isImportantWhileForeground()` を使う場合。 |
| `setImportantWhileForeground(true)` は flag を立てるか | No | Android 16 の builder は warning log を出して `return this` するだけで、`FLAG_IMPORTANT_WHILE_FOREGROUND` を set しない。 |
| `isImportantWhileForeground()` は true を返すか | No | Android 16 の実装は常に `return false`。 |
| Compat Change ID が関係するか | No public compat entry found | 公式 compat framework ページでは該当 Change ID を確認できない。Android 15 にあった exported aconfig flag は Android 16 でも残るが、public API 実装は flag 条件なしで no-op 化されている。 |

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
- API condition: `JobInfo.Builder#setImportantWhileForeground(boolean)` または `JobInfo#isImportantWhileForeground()` を使う。
- Impact condition: important-while-foreground による priority / quota / doze relaxation / thermal restriction 例外を期待している。

Compat framework:
- Public compat framework page: 2026-07-04 時点で `setImportantWhileForeground`、`ImportantWhileForeground`、`ignore_important_while_foreground`、`374175032` の該当 entry は見つからない。
- AOSP aconfig flag:
  - `android.app.job.ignore_important_while_foreground`
  - bug: `374175032`
  - description: important-while-foreground flag と関連 API を effective でなくする。
- Android 15 tag ではこの aconfig flag が API / controller 経路の条件として使われていた。
- Android 16 tag では public API 実装が flag 条件なしで no-op / false になっている。

分類信頼度:
- High

分類根拠:
- 公式文書ページ: `behavior-changes-all` の `Fully deprecating JobInfo#setImportantWhileForeground`。
- AOSPのtargetSdkVersion条件: `JobInfo`、`DeviceIdleJobsController`、`QuotaController`、`ThermalStatusRestriction` の該当経路には見つからない。
- 期待挙動: Android 16 / targetSdkVersion 35 と Android 16 / targetSdkVersion 36 で同じ。

<a id="変更内容what-changed"></a>

#### 変更内容

##### Android 12 からの deprecation と Android 16 の functional removal は別

`setImportantWhileForeground(boolean)` は Android 12 から deprecated だった。Android 15 tag の API surface でも `setImportantWhileForeground(boolean)` と `isImportantWhileForeground()` は `@Deprecated` として公開されている。

Android 16の変更は、deprecated APIが残っていること自体ではなく、runtimeで挙動を変える処理が削除されたこと。Android 16 tagでは:

- `setImportantWhileForeground(boolean)` は `importantWhileForeground` の値に関係なく warning log を出して `return this` する。
- `isImportantWhileForeground()` は内部 flags を読まず、常に `false` を返す。
- JobScheduler controller 側も `FLAG_IMPORTANT_WHILE_FOREGROUND` を特別扱いしない。

<a id="android-15-baseline"></a>

##### Android 15の基準動作

Android 15 tag では、`Flags.ignoreImportantWhileForeground()` が false の場合、従来挙動が残っていた。

- `isImportantWhileForeground()` は `Flags.ignoreImportantWhileForeground()` が true なら false、false なら `flags & FLAG_IMPORTANT_WHILE_FOREGROUND` を返す。
- `setImportantWhileForeground(true)` は `mFlags |= FLAG_IMPORTANT_WHILE_FOREGROUND` し、priority が default の場合は `PRIORITY_HIGH` に上げる。
- `setImportantWhileForeground(false)` は flag を落とし、必要に応じて priority を default に戻す。
- `DeviceIdleJobsController` は flag が立っている job を foreground uid / temp whitelist 条件で doze 中に許可する `allowInIdle` 経路を持つ。
- `QuotaController` は privileged state かつ important job の判定に `FLAG_IMPORTANT_WHILE_FOREGROUND` を含め、runtime-free quota max limit を返す経路を持つ。
- `ThermalStatusRestriction` は foreground-service bias と important-while-foreground の組み合わせを thermal restriction 判定に使う経路を持つ。

<a id="android-16-target"></a>

##### Android 16の調査対象動作

Android 16 tagでは、上記の実際に挙動へ影響する処理経路が削除または無効化されている。

- `JobInfo#isImportantWhileForeground()` は `return false` のみ。
- `Builder#setImportantWhileForeground(boolean)` は warning log のみで、`mFlags` や `mPriority` を変更しない。
- `DeviceIdleJobsController` は `allowInIdle` の important-while-foreground 判定を削除し、doze 中に許可する条件は device idle mode ではないこと、または power allowlist だけになる。
- `QuotaController` は important job 判定から `FLAG_IMPORTANT_WHILE_FOREGROUND` を削除し、`jobStatus.getEffectivePriority() >= JobInfo.PRIORITY_HIGH` のみを見る。
- `ThermalStatusRestriction` は `job.getJob().isImportantWhileForeground()` を使った foreground job exception を削除する。

<a id="api-surface"></a>

##### API定義

- Android 15 `core/api/current.txt`:
  - `isImportantWhileForeground()` は `@Deprecated @FlaggedApi("android.app.job.ignore_important_while_foreground")`。
  - `setImportantWhileForeground(boolean)` は `@Deprecated`。
- Android 16 `core/api/current.txt`:
  - `isImportantWhileForeground()` は `@Deprecated` のみ。`@FlaggedApi` が外れている。
  - `setImportantWhileForeground(boolean)` は引き続き `@Deprecated`。

この API surface 差分は、Android 16 で `isImportantWhileForeground()` が flagged optional API ではなく public deprecated API として存在しつつ、常に false を返すことを示す。

<a id="期待挙動マトリクスexpected-behavior-matrix"></a>

#### 期待挙動の比較

<a id="os--targetsdkversion-matrix"></a>

##### OS・targetSdkVersionによる比較

| OS / targetSdkVersion | 期待挙動 | 分類上の扱い |
| --- | --- | --- |
| Android 15 / targetSdkVersion 35 | tag 上は deprecated API。`ignore_important_while_foreground` flag 状態により挙動が変わり得る。 | Android 16 behavior change の baseline。 |
| Android 16 / targetSdkVersion 35 | `setImportantWhileForeground()` は ignored。`isImportantWhileForeground()` は false。 | OS update impact。 |
| Android 16 / targetSdkVersion 36 | target 35 と同じ。 | targetSdkVersion 36 固有 impact ではない。 |
| Android 15 / targetSdkVersion 36 | 技術的には compile SDK / target SDK と platform 実装を分けて検証。Android 16 unconditional behavior は期待しない。 | 比較用。 |

<a id="detailed-scenario-matrix"></a>

##### 詳細シナリオの比較

| シナリオ | Android 16 期待挙動 |
| --- | --- |
| targetSdkVersion 35 / `setImportantWhileForeground(true)` | ignored。flag / priority は変更されない。 |
| targetSdkVersion 36 / `setImportantWhileForeground(true)` | target 35 と同じ。 |
| `setImportantWhileForeground(false)` | ignored。既にbuilder上でflagが立っていない限り、実際の動作に変化なし。 |
| `JobInfo#isImportantWhileForeground()` | 常に false。 |
| direct JobScheduler job | deprecated API を使っても important-while-foreground の特別扱いは得られない。 |
| WorkManager task | AOSP では Jetpack 内部実装までは確認不可。WorkManager がこの deprecated API に依存していなければ低影響。 |
| app in foreground when scheduling | この API による特別扱いはない。Android 16 JobScheduler quota optimizations の top state behavior は別項目。 |
| app in background when scheduling | この API による特別扱いはない。 |
| temporary background restriction exemption | `setImportantWhileForeground(true)` では doze relaxation を期待できない。 |
| job expected to be important while foreground | 期待は成立しない。expedited / user-initiated / FGS 等へ設計変更を検討。 |
| priority / quota relying on important-while-foreground | `FLAG_IMPORTANT_WHILE_FOREGROUND` は quota 判定の important condition から外れる。 |
| expedited job alternative | `setExpedited(true)` は引き続き API として存在。用途・quota・制約を別途評価。 |
| user-initiated data transfer job alternative | `setUserInitiated(true)` は `RUN_USER_INITIATED_JOBS` permission が必要。user-visible transfer に適用候補。 |
| foreground service alternative | ユーザー可視の継続処理では候補。ただし FGS policy と Android 16 quota optimizations は別途確認。 |
| Android 15 / targetSdkVersion 36 / `setImportantWhileForeground(true)` | baseline。flag 状態により従来挙動が残る可能性あり。 |
| Android 15 / targetSdkVersion 36 / `isImportantWhileForeground()` | baseline。flag 状態により false または flag value。 |
| Android 12-15 deprecated API baseline | deprecated API として扱う。Android 16 の functional removal とは分ける。 |

<a id="影響対象affected-apps"></a>

#### 影響対象

- `JobScheduler` を直接使うアプリ。
- `JobInfo.Builder#setImportantWhileForeground(true)` を呼ぶアプリ。
- `JobInfo#isImportantWhileForeground()` の戻り値に依存するアプリ。
- foreground 中の job を重要扱いにする前提のアプリ。
- temporary background restriction exemption 中の job behavior に依存するアプリ。
- priority / quota / timing を important-while-foreground に依存しているアプリ。
- legacy JobScheduler code を持つアプリ。
- SDK / library が `setImportantWhileForeground(true)` を内部で呼ぶアプリ。
- WorkManager を使うアプリ。ただし影響は WorkManager または SDK が deprecated API を内部利用している場合に限定して確認する。
- expedited jobs / user-initiated data transfer jobs / foreground services へ移行すべきアプリ。
- battery optimization / background execution 制限に敏感なアプリ。

<a id="非影響低影響ケースexpected-non-impact--lower-impact-cases"></a>

#### 非影響・低影響ケース

- `setImportantWhileForeground()` を使っていないアプリ。
- Android 12 以降の deprecation に従って既に移行済みのアプリ。
- important-while-foreground による priority / quota / doze relaxation を前提にしていない job。
- 用途に応じて expedited job、user-initiated data transfer job、foreground service へ既に移行済みのアプリ。
- WorkManager を使っていて、内部的にもこの deprecated API に依存していないケース。

<a id="推奨アクション候補recommended-action-candidates"></a>

#### 推奨アクション候補

最終優先度や採用判断は repository owner / 開発チームが決める。

1. `setImportantWhileForeground(` と `isImportantWhileForeground(` の利用箇所をコード検索する。
2. SDK / library dependency も含めて deprecated API の内部利用有無を確認する。
3. API 呼び出しが見つかった場合、その job が何を期待していたかを分類する。
4. 「すぐ実行すべき短時間 work」は `setExpedited(true)` への移行を検討する。
5. 「ユーザーが明示的に開始した data transfer」は `setUserInitiated(true)` と `RUN_USER_INITIATED_JOBS` permission を検討する。
6. 「ユーザー可視で継続する処理」は foreground service が適切かを policy と合わせて確認する。
7. Android 16 実機 / emulator で `dumpsys jobscheduler`、execution timing、quota、stop reason を比較する。
8. Android 16 JobScheduler quota optimizations と混同せず、top state / FGS concurrent job quota は別項目として評価する。

<a id="顧客向け説明customer-facing-explanation"></a>

#### 顧客向け説明

Android 16 では、`JobInfo.Builder#setImportantWhileForeground(true)` を呼んでも job は important-while-foreground として扱われません。`JobInfo#isImportantWhileForeground()` も常に `false` を返します。

これは targetSdkVersion 36 化による影響ではなく、Android 16 に OS アップデートした端末上で、該当 API を使う全アプリに関係する可能性があります。

この API は Android 12 から deprecated でしたが、Android 16 では deprecation warning に留まらず、priority / doze relaxation / quota / thermal restriction などの特別扱いに使われなくなります。必要な work の性質に応じて expedited job、user-initiated data transfer job、foreground service、または通常 job へ整理し直してください。

<a id="残課題open-questions--missing-evidence"></a>

#### 残課題

- WorkManager の現行 version が内部で `setImportantWhileForeground()` を呼ぶかどうかは、Jetpack 側 source / dependency version ごとに別途確認が必要。
- Android 15 製品ビルドで `ignore_important_while_foreground` aconfig flag がどの状態だったかは device / module build に依存し得る。本調査では Android 15 tag の conditional implementation と Android 16 tag の unconditional implementation を evidence とした。
- 既存 persisted job に古い `FLAG_IMPORTANT_WHILE_FOREGROUND` が残る場合の migration は、実機で `dumpsys jobscheduler` と execution behavior を確認するのが望ましい。ただし Android 16 controller 側の特別扱いは削除済み。

### 対応と検証

<a id="テスト観点test-points"></a>

#### 検証観点

| 観点 | 確認内容 |
| --- | --- |
| OS / targetSdkVersion | Android 15 target 35、Android 16 target 35、Android 16 target 36、可能なら Android 15 target 36 を比較。 |
| setter true | `setImportantWhileForeground(true)` 後に `JobInfo#isImportantWhileForeground()` が false になること。 |
| setter false | `setImportantWhileForeground(false)` が behavior change を起こさないこと。 |
| dumpsys / parcel / persistence | scheduled job の flags / priority / dumpsys 表示を確認。 |
| app foreground state | foreground scheduling でもこの API による特別扱いがないこと。 |
| app background state | background scheduling でも同様に no-op であること。 |
| temporary allowlist | temporary background restriction exemption 中に doze relaxation を期待できないこと。 |
| job execution | execution timing / quota / stop reason が deprecated API に依存していないこと。 |
| alternatives | expedited job、user-initiated data transfer job、foreground service と比較。 |
| WorkManager / SDK | deprecated API を内部利用していないか。 |
| logs | warning log、job stop reason、user-visible delay、retry behavior を確認。 |

### 調査の根拠

<a id="公式ドキュメント確認original-documentation"></a>

#### 公式ドキュメント確認

<a id="原文statements"></a>

##### 原文

公式文書では次を説明している。

- `JobInfo.Builder#setImportantWhileForeground(boolean)` は、scheduling app が foreground にいる間、または background restriction から一時的に exempt されている間の job の重要性を示す。
- この method は Android 12 / API level 31 から deprecated。
- Android 16以降、このmethodは実際の動作を変えず、呼び出しはignoredになる。
- この functionality removal は `JobInfo#isImportantWhileForeground()` にも適用される。
- Android 16 以降、`JobInfo#isImportantWhileForeground()` を呼ぶと `false` を返す。

<a id="ドキュメント差分確認documentation-delta"></a>

##### ドキュメント差分確認

- 依頼された Original statements と、2026-07-04 時点で確認した公式本文に実質的な差分はない。
- 公式ページは `behavior-changes-all` であり、targetSdkVersion 36 専用ページではない。
- 公式本文は targetSdkVersion gate を述べていない。

<a id="aosp-調査aosp-investigation"></a>

#### AOSP 調査

<a id="関連ファイルrelated-files"></a>

##### 関連ファイル

- `frameworks-base/apex/jobscheduler/framework/java/android/app/job/JobInfo.java`
- `frameworks-base/apex/jobscheduler/framework/aconfig/job.aconfig`
- `frameworks-base/apex/jobscheduler/service/java/com/android/server/job/controllers/DeviceIdleJobsController.java`
- `frameworks-base/apex/jobscheduler/service/java/com/android/server/job/controllers/QuotaController.java`
- `frameworks-base/apex/jobscheduler/service/java/com/android/server/job/restrictions/ThermalStatusRestriction.java`
- `frameworks-base/core/api/current.txt`

<a id="checkout-hygiene"></a>

##### チェックアウトの状態確認

- `frameworks-base` は status 確認時点で clean。
- `android-15.0.0_r36` と `android-16.0.0_r4` tag が存在することを確認した。
- local working tree の未追跡ファイルや別作業ファイルは AOSP evidence として扱っていない。

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Android 15の基準動作 | Android 16 behavior | このコードパスを根拠にする理由 |
| --- | --- | --- | --- |
| `JobInfo#isImportantWhileForeground()` | `Flags.ignoreImportantWhileForeground()` が true なら false、false なら `FLAG_IMPORTANT_WHILE_FOREGROUND` を返す。`@FlaggedApi` 付き。 | `return false` のみ。`@FlaggedApi` は外れ、`@Deprecated` の public API。 | 公式文書の「Starting in Android 16 ... returns false」を直接実装している。 |
| `JobInfo.Builder#setImportantWhileForeground(boolean)` | flag が無効なら `mFlags` を更新し、true の場合は default priority を high にする。flag が有効なら ignored。 | 常に warning log を出し、`mFlags` / `mPriority` を変更せず `return this`。 | 公式文書の「calling this method will be ignored」を直接実装している。 |
| `JobInfo.FLAG_IMPORTANT_WHILE_FOREGROUND` | hidden flag として存在し、builder / controller が参照する。 | hidden flag 自体は残るが、public builder は通常この flag を立てない。 | 互換上の定数残存と runtime no-op を分ける根拠。 |
| `JobInfo` parcel / flags | `flags` は parcel / builder / copy constructor で保持される。 | 同様に `flags` は保持されるが、`setImportantWhileForeground()` は flag を立てない。 | 既存 serialized / internal flag と public API behavior を分ける根拠。 |
| `job.aconfig` `ignore_important_while_foreground` | exported flag として存在し、API / controller 経路の条件。 | exported flag は残るが、public API 実装は flag 条件なしの no-op / false。 | Android 15 の flagged behavior と Android 16 の unconditional behavior を分ける根拠。 |
| `DeviceIdleJobsController#updateTaskStateLocked()` | `allowInIdle` に important-while-foreground flag を含める。 | `allowInIdle` 経路が削除され、whitelist / idle mode のみを見る。 | doze relaxation と temporary allowlist 期待が無効になる根拠。 |
| `QuotaController#getMaxJobExecutionTimeMsLocked()` | privileged state かつ high priority、または important-while-foreground flag の job に runtime-free quota max limit を返す。 | important 判定は effective priority >= high のみ。flag 参照は削除。 | important-while-foreground による quota / runtime 特別扱いが消える根拠。 |
| `ThermalStatusRestriction#isJobRestricted()` | thermal restrictionのforeground job例外に`isImportantWhileForeground()`を使う。 | `isImportantWhileForeground()`を使う分岐が削除。 | thermal restrictionの例外として扱われなくなる根拠。 |
| `core/api/current.txt` | `isImportantWhileForeground()` は `@Deprecated @FlaggedApi(...)`。 | `isImportantWhileForeground()` は `@Deprecated` のみ。 | API surface 上の Android 16 public behavior 固定化の根拠。 |

必須記入項目（Required context）:
- 入口 / 呼出元: app または library が `new JobInfo.Builder(...).setImportantWhileForeground(true).build()` で `JobInfo` を作成し、`JobScheduler#schedule(JobInfo)` に渡す。
- 実行経路: `JobInfo.Builder` -> `JobInfo` -> `JobSchedulerService` / `DeviceIdleJobsController` / `QuotaController` / `ThermalStatusRestriction`。
- Why relevant: 公式文書が述べるAPI call ignored、getter false、jobをforeground importanceに基づいて特別扱いする挙動を直接実装・参照している経路。
- Excluded code paths: Android 16 JobScheduler quota optimizations の top-started job / foreground-service-concurrent job quota enforcement は別 Behavior Change。`setImportantWhileForeground()` の代替ではなく、foreground state と quota の一般的な扱いなので混同しない。

<a id="差分解釈diff-interpretation"></a>

##### 差分解釈


###### `isImportantWhileForeground()` が flag 条件つき getter から unconditional `return false` に変更。

- 確認した差分: `isImportantWhileForeground()` が flag 条件つき getter から unconditional `return false` に変更。
- 種別: Changed default / removed behavior
- 解釈: getter は Android 16 で常に false。
- Behavior Change との関係: 公式の「method returns false」を支持。
- 信頼度: High


###### `setImportantWhileForeground()` が flag を set / clear する実装から warning log + `return this` に変更。

- 確認した差分: `setImportantWhileForeground()` が flag を set / clear する実装から warning log + `return this` に変更。
- 種別: Removed behavior
- 解釈: setter は引数に関係なく ignored。priority も変えない。
- Behavior Change との関係: 公式の「calling this method will be ignored」を支持。
- 信頼度: High


###### `DeviceIdleJobsController` から `allowInIdle` と flag tracking が削除。

- 確認した差分: `DeviceIdleJobsController` から `allowInIdle` と flag tracking が削除。
- 種別: Removed behavior
- 解釈: doze 中の important-while-foreground 例外がなくなる。
- Behavior Change との関係: foreground / temp allowlist 中の relaxation 期待に影響。
- 信頼度: High


###### `QuotaController` の important 判定から `FLAG_IMPORTANT_WHILE_FOREGROUND` が削除。

- 確認した差分: `QuotaController` の important 判定から `FLAG_IMPORTANT_WHILE_FOREGROUND` が削除。
- 種別: Removed behavior
- 解釈: quota-free max limit 判定に important-while-foreground flag が使われない。
- Behavior Change との関係: priority / quota 期待に影響。
- 信頼度: High


###### `ThermalStatusRestriction`から`isImportantWhileForeground()`分岐が削除。

- 確認した差分: `ThermalStatusRestriction`から`isImportantWhileForeground()`分岐が削除。
- 種別: Removed behavior
- 解釈: thermal restrictionの例外に使われない。
- Behavior Change との関係: scheduler restrictionへ実際に与える影響を補強。
- 信頼度: Medium


###### API surface で `isImportantWhileForeground()` の `@FlaggedApi` が外れ、deprecated public API として残る。

- 確認した差分: API surface で `isImportantWhileForeground()` の `@FlaggedApi` が外れ、deprecated public API として残る。
- 種別: API surface changed
- 解釈: API は削除ではなく残存し、戻り値 behavior が固定化。
- Behavior Change との関係: migration では compile break ではなく runtime behavior 変更として説明する根拠。
- 信頼度: High


###### targetSdkVersion 36 gate が見つからない。

- 確認した差分: targetSdkVersion 36 gate が見つからない。
- 種別: No target gate
- 解釈: Android 16 上の all-apps behavior。
- Behavior Change との関係: `OS_UPDATE_ALL_APPS` を支持。
- 信頼度: High


<a id="original-statements-verification"></a>

#### 公式記述の検証

| Original statement | 判定 | 根拠 | 補足 |
| --- | --- | --- | --- |
| `setImportantWhileForeground(boolean)` indicates job importance while scheduling app is foreground or temporarily exempted. | Verified for historical semantics | Android 15 `JobInfo` javadoc and implementation; `DeviceIdleJobsController` / `QuotaController` historical use. | Android 16ではこのsemanticsに基づく特別扱いは残らない。 |
| Deprecated since Android 12. | Verified by API docs / source javadoc | `@Deprecated` is present in Android 15 and Android 16 API surface. | Android 12 tag までは今回の tag diff 対象外だが、AOSP current API でも deprecated 状態は確認。 |
| Starting Android 16, no longer functions effectively and call is ignored. | Verified | Android 16 `setImportantWhileForeground()` logs warning and returns without touching `mFlags` / `mPriority`. | targetSdkVersion 条件なし。 |
| Removal also applies to `JobInfo#isImportantWhileForeground()`. | Verified | Android 16 getter no longer checks flags. | API remains present. |
| Starting Android 16, getter returns false. | Verified | Android 16 `isImportantWhileForeground()` is `return false;`. | targetSdkVersion 条件なし。 |

<a id="facts--observations--hypotheses--conclusions"></a>

#### 事実・観察・仮説・調査上の結論

<a id="facts"></a>

##### 事実

- 公式文書は all apps ページにこの項目を掲載している。
- Android 16 `JobInfo.Builder#setImportantWhileForeground(boolean)` は `importantWhileForeground` の引数を使わず、warning log を出して `return this` する。
- Android 16 `JobInfo#isImportantWhileForeground()` は常に false を返す。
- Android 16のJobScheduler controller側から、important-while-foreground flagを実際の判定に使う参照が削除されている。
- Android 16 の該当経路に targetSdkVersion 36 gate は見つからない。
- `JobInfo.Builder#setExpedited(boolean)` と `JobInfo.Builder#setUserInitiated(boolean)` は Android 16 API surface に存在し、`setUserInitiated(boolean)` は `RUN_USER_INITIATED_JOBS` permission を要求する。

<a id="observations"></a>

##### 観察

- Android 15 tag にも `ignore_important_while_foreground` aconfig flag は存在し、flag enabled の場合は API no-op / false の準備があった。
- Android 16 では API 実装が aconfig flag 条件から外れ、常に ignored / false になる。
- hidden `FLAG_IMPORTANT_WHILE_FOREGROUND` は Android 16 にも残るが、public builder が flag を立てないため、通常の app scheduling path では新規 job に反映されない。
- `JobInfo`の`flags` fieldはparcel / copyで保持されるため、内部的・互換的に古いflagが存在する可能性はある。ただしcontroller側で特別扱いされないため、実際のスケジューリング動作には影響しない。

<a id="hypotheses"></a>

##### 仮説

- WorkManager は通常 direct `setImportantWhileForeground()` を developer API として露出しないため、影響は direct JobScheduler または古い SDK / library が内部でこの deprecated API を呼ぶケースに偏る可能性が高い。
- Android 15 でも device の aconfig flag 状態によっては同様に no-op 化されていた可能性があるが、本調査では Android 16 all apps 変更として、Android 16 tag の unconditional behavior を確認した。
- 既存 persisted job に important-while-foreground flag が含まれていても、Android 16 controller 側で特別扱いされないため、期待された doze / quota / thermal の例外は得られない可能性が高い。

<a id="conclusions"></a>

##### 調査上の結論

- 本項目は `OS_UPDATE_ALL_APPS` と分類する。Android 16 上では targetSdkVersion 35 / 36 に関係なく、該当 API は ignored / false になる。
- 顧客向けには「targetSdkVersion 36に上げた時の影響」ではなく、「Android 16 OS上でdeprecated JobInfo APIを呼び出してもスケジューリング動作が変わらなくなる影響」として説明する。
- `setImportantWhileForeground(true)` による優先度上げ、doze 中の relaxation、quota / thermal restriction 例外を期待する設計は見直す必要がある。
- 代替候補は用途に応じて `setExpedited(true)`、`setUserInitiated(true)`、foreground service、または通常 job + stop reason / pending reason logging で検討する。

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
- https://developer.android.com/about/versions/16/behavior-changes-all#jobinfo-setimportantwhileforeground

Page:
- Behavior changes: all apps

カテゴリ:
- Core functionality

セクション:
- Fully deprecating JobInfo#setImportantWhileForeground

<a id="調査日investigation-date"></a>

##### 調査日

2026-07-04

<a id="信頼度confidence"></a>

##### 信頼度

- High

理由:
- 公式 all apps 文書の該当セクションを再確認し、依頼された Original statements と一致することを確認した。
- AOSP `JobInfo` の Android 15 / Android 16 tag 差分で、`setImportantWhileForeground()` が conditional behavior から unconditional no-op に変わり、`isImportantWhileForeground()` が unconditional false に変わったことを確認した。
- `DeviceIdleJobsController`、`QuotaController`、`ThermalStatusRestriction` から important-while-foreground 参照が削除されたことを確認した。
- targetSdkVersion 36 gate は該当経路に見つからない。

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

[関連要約](../../../summaries/all/core-functionality/fully-deprecating-jobinfo-setimportantwhileforeground-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

<a id="対象target"></a>

#### 対象

Android 16 Behavior Change:
- Fully deprecating JobInfo#setImportantWhileForeground

公式文書:
- https://developer.android.com/about/versions/16/behavior-changes-all#jobinfo-setimportantwhileforeground

比較元:
- android-15.0.0_r36

比較先:
- android-16.0.0_r4

注記:

<a id="早見マトリクスat-a-glance-matrix"></a>

#### 早見表

| シナリオ | 期待挙動 |
| --- | --- |
| Android 16 / targetSdkVersion 35 / `setImportantWhileForeground(true)` | ignored。flag / priority は変更されない。 |
| Android 16 / targetSdkVersion 36 / `setImportantWhileForeground(true)` | target 35 と同じ。 |
| Android 16 / `setImportantWhileForeground(false)` | ignored。 |
| Android 16 / `JobInfo#isImportantWhileForeground()` | 常に false。 |
| Android 16 / direct JobScheduler job | important-while-foreground の特別扱いは得られない。 |
| Android 16 / WorkManager task | Jetpack 実装次第。deprecated API に依存していなければ低影響。 |
| Android 16 / app foreground when scheduling | この API による特別扱いはない。 |
| Android 16 / app background when scheduling | この API による特別扱いはない。 |
| Android 16 / temporary background restriction exemption | この API では doze relaxation を期待できない。 |
| Android 16 / priority or quota relying on important-while-foreground | 成立しない。 |
| Android 16 / expedited job alternative | 用途が合えば `setExpedited(true)` を検討。 |
| Android 16 / user-initiated data transfer job alternative | user-visible data transfer なら `setUserInitiated(true)` と permission を検討。 |
| Android 16 / foreground service alternative | ユーザー可視の継続処理なら FGS policy と合わせて検討。 |
| Android 15 / targetSdkVersion 36 / same app | baseline。flag 状態により従来挙動が残る可能性あり。 |

<a id="テスト観点test-points-1"></a>

#### 検証観点

| 観点 | 確認内容 |
| --- | --- |
| OS / targetSdkVersion | Android 15 target 35、Android 16 target 35、Android 16 target 36、可能なら Android 15 target 36 を比較。 |
| setter true | `setImportantWhileForeground(true)` 後に `isImportantWhileForeground()` が false になること。 |
| setter false | `setImportantWhileForeground(false)`が実際の動作を変えないこと。 |
| dumpsys / persistence | scheduled job の flags / priority / dumpsys jobscheduler 表示。 |
| foreground scheduling | app foreground state でもこの API の特別扱いがないこと。 |
| background scheduling | app background state でも同様に no-op であること。 |
| temporary allowlist | temporary background restriction exemption 中に doze relaxation を期待できないこと。 |
| alternatives | expedited job、user-initiated data transfer job、foreground service との比較。 |
| library usage | WorkManager / SDK 経由で deprecated API が使われていないか。 |
| diagnostics | warning log、job stop reason、execution timing、quota、retry behavior。 |

<a id="根拠evidence"></a>

#### 根拠

- 公式文書: https://developer.android.com/about/versions/16/behavior-changes-all#jobinfo-setimportantwhileforeground
- AOSP source context:
  - `apex/jobscheduler/framework/java/android/app/job/JobInfo.java`
    - `JobInfo#isImportantWhileForeground()`
    - `JobInfo.Builder#setImportantWhileForeground(boolean)`
    - `FLAG_IMPORTANT_WHILE_FOREGROUND`
    - `flags` parcel / builder path
  - `apex/jobscheduler/framework/aconfig/job.aconfig`
    - `ignore_important_while_foreground`
  - `apex/jobscheduler/service/java/com/android/server/job/controllers/DeviceIdleJobsController.java`
  - `apex/jobscheduler/service/java/com/android/server/job/controllers/QuotaController.java`
  - `apex/jobscheduler/service/java/com/android/server/job/restrictions/ThermalStatusRestriction.java`
  - `core/api/current.txt`
- 差分解釈:
  - Android 15: flag 状態により `setImportantWhileForeground(true)` が flag と priority を設定し得る。
  - Android 16: setter は常に ignored、getter は常に false。
  - Android 16: controller 側から important-while-foreground の特別扱いが削除。
  - targetSdkVersion 36 gate は見つからない。

<a id="顧客向け説明customer-explanation"></a>

#### 顧客向け説明

Android 16 では、`JobInfo.Builder#setImportantWhileForeground(true)` を呼んでも job は重要扱いされません。`JobInfo#isImportantWhileForeground()` も常に `false` を返します。

これはtargetSdkVersion 36に上げた時の影響ではなく、Android 16にOSアップデートした端末上で発生するall-apps behaviorです。Android 12からdeprecatedだったAPIが、Android 16では呼び出しても実際の動作を変えないno-opになったと説明してください。

該当 API に priority / quota / doze relaxation を依存させている場合は、用途に応じて expedited job、user-initiated data transfer job、foreground service、または通常 job へ整理し直す必要があります。

#### 再検証記録（2026-08-22）

- Android 16 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](fully-deprecating-jobinfo-setimportantwhileforeground.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
