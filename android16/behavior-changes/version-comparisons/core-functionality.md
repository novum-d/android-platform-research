<a id="android-15--16-core-functionality-挙動比較"></a>

# Android 15 → 16の基本機能の挙動比較

## 再検証に伴う確認（2026-12-08）

[主レポート全件の再検証記録](../../analysis/REVALIDATION_2026-12-08.md)と照合し、今回の条件訂正がこの資料へ影響する箇所を確認した。対象アプリの実装監査・ビルド・実機試験は未実施。個別の適用条件・証拠・信頼度はリンク先の主レポートを正とする。

- manifest指定による起動警告抑止はr4の実経路との整合が未確定。互換実行の制御と同じ確度で断定しない。

## 先に結論

Core functionality では、Android 16 への OS update だけで変わる項目が多い。
特に JobScheduler quota、abandoned job、ordered broadcast は targetSdkVersion 35 のままでも
影響し得る。fixed-rate scheduling だけは Android 16 + targetSdkVersion 36 が主条件である。

## 比較範囲

- [比較一覧](README.md)
- [ケース別対応手順](../case-guides/core-functionality.md)
- 比較元: Android 15 / `android-15.0.0_r36`
- 対象: Android 16 / `android-16.0.0_r4`
- 観測結果: 全項目とも対象アプリでの実機結果は未実施

同一アプリ build、同一 targetSdkVersion、同一 job / receiver / native artifact を基本条件とする。
targetSdkVersion 36 が gate の項目だけ、target 35 / 36 build を追加比較する。

## 項目別比較

<a id="jobscheduler-quota-optimizations"></a>

### JobSchedulerの割当量の最適化

- [主レポート](../all/core-functionality/jobscheduler-quota-optimizations.md)
- [要約](../../summaries/all/core-functionality/jobscheduler-quota-optimizations-summary.md)
- 適用: `OS_UPDATE_ALL_APPS`

| 観点 | Android 15 | Android 16 |
| --- | --- | --- |
| System behavior | top state 中に開始した job や FGS と同時実行する job を quota-free にする feature-flag path がある | default では top-started / FGS-concurrent job も quota を消費し、active bucket も generous but finite |
| App signal | 長時間 job が従来どおり継続し得る | `STOP_REASON_QUOTA`、pending reason、再実行遅延 |
| 対応 | baseline runtime を記録 | work を中断可能・idempotent にし、retry / resume と user-initiated data transfer job を評価 |

状態差:

```text
Android 15: visible中に開始 -> background継続 -> exemption経路ではquota外
Android 16: visible中に開始 -> background継続 -> quota消費 -> stop / pending
```

<a id="abandoned-empty-jobs-stop-reason"></a>

### 放棄された空ジョブの停止理由

- [主レポート](../all/core-functionality/abandoned-empty-jobs-stop-reason.md)
- [要約](../../summaries/all/core-functionality/abandoned-empty-jobs-stop-reason-summary.md)
- 適用: `OS_UPDATE_ALL_APPS`

| 観点 | Android 15 | Android 16 |
| --- | --- | --- |
| System behavior | `jobFinished()` 未呼び出しの timeout は一般的な timeout として扱われる | `JobParameters` が abandoned された timeout を識別し、反復時は aggressive backoff に進み得る |
| App signal | `STOP_REASON_TIMEOUT` | `STOP_REASON_TIMEOUT_ABANDONED` |
| 対応 | lifecycle leak を見落としやすい | strong reference と全完了経路の `jobFinished()` を保証し、abandoned を別集計 |

<a id="fully-deprecating-setimportantwhileforeground"></a>

### `setImportantWhileForeground`の完全な非推奨化

- [主レポート](../all/core-functionality/fully-deprecating-jobinfo-setimportantwhileforeground.md)
- [要約](../../summaries/all/core-functionality/fully-deprecating-jobinfo-setimportantwhileforeground-summary.md)
- 適用: `OS_UPDATE_ALL_APPS`

| 観点 | Android 15 | Android 16 |
| --- | --- | --- |
| System behavior | deprecated だが flag と scheduler path が残る | `setImportantWhileForeground(true)` は warning を出す no-op |
| App signal | `isImportantWhileForeground()` が flag を反映し得る | 常に `false` |
| 対応 | 利用箇所と期待する優先度を特定 | call を削除し、expedited job、user-initiated transfer、FGS を用途別に選択 |

<a id="fixed-rate-work-scheduling-optimization"></a>

### 固定周期の処理スケジュールの最適化

- [主レポート](../target/core-functionality/fixed-rate-work-scheduling-optimization.md)
- [要約](../../summaries/target/core-functionality/fixed-rate-work-scheduling-optimization-summary.md)
- 適用: `TARGET_SDK_36_CONDITIONAL`

| 観点 | Android 15 または target 35 | Android 16 / target 36 |
| --- | --- | --- |
| System behavior | freeze / pause 中の未実行回数を復帰直後に連続 catch-up し得る | 復帰直後に実行する未実行分を最大1回へ抑制 |
| App signal | callback が短時間に複数回 | callback は最大1回、その後は通常 cadence |
| 対応 | missed count を暗黙に callback 数から推測しない | 必要な差分は確定時刻から明示計算。要件により fixed-delay / WorkManager を選択 |

状態差:

```text
Android 15: t1,t2,t3をmiss -> resume -> run(t1),run(t2),run(t3)
Android 16 target36: t1,t2,t3をmiss -> resume -> run(latest相当を最大1回)
```

<a id="ordered-broadcast-priority-scope"></a>

### 順序付きブロードキャストの優先度範囲

- [主レポート](../all/core-functionality/ordered-broadcast-priority-scope-no-longer-global.md)
- [要約](../../summaries/all/core-functionality/ordered-broadcast-priority-scope-no-longer-global-summary.md)
- 適用: `OS_UPDATE_ALL_APPS`

| 観点 | Android 15 | Android 16 |
| --- | --- | --- |
| System behavior | receiver priority が別 process / 別 app を含む global order として働き得る | 公式はprocess間priority依存を避けると説明。r4のLIMIT_PRIORITY_SCOPEはunordered枝、ordered=trueの逐次処理は残る |
| App signal | high priority receiver が先に result / abort を変更する前提 | ordered/unorderedと同一/別processを分けて記録。未観測の入替えを断言しない |
| 対応 | cross-process 順序依存を検出 | service、provider、AIDL、queue など明示的 protocol へ移行 |

<a id="art-internal-changes"></a>

### ART内部の変更

- [主レポート](../all/core-functionality/art-internal-changes.md)
- [要約](../../summaries/all/core-functionality/art-internal-changes-summary.md)
- 適用: `MAINLINE_OR_PLAY_SYSTEM_UPDATE`

| 観点 | Android 15の基準動作 | Android 16 / updated ART module |
| --- | --- | --- |
| System behavior | その時点の ART internal layout / runtime behavior | internal implementation、performance、Java support が更新される |
| App signal | public API 利用では通常差なし | hidden API access error、JNI failure、instrumentation不整合、native crash など実装依存 |
| 対応 | SDK / library が runtime internals に依存するか棚卸し | public API へ移行し、Android 12+ の ART Mainline 更新端末も含めて回帰 |

単一の一律 callback 差ではない。OS version だけでなく ART module version と dependency versionを記録する。

<a id="16-kb-page-size-compatibility-mode"></a>

### 16 KBページサイズの互換モード

- [主レポート](../all/core-functionality/16-kb-page-size-compatibility-mode.md)
- [要約](../../summaries/all/core-functionality/16-kb-page-size-compatibility-mode-summary.md)
- 適用: `OS_UPDATE_ALL_APPS` + 16 KB device + native artifact 条件

| 観点 | Android 15 | Android 16 |
| --- | --- | --- |
| System behavior | 16 KB page support と staging / flagged backcompat code | 4 KB-aligned native app を検出し、compat mode、alignment detail、公開 manifest 制御へ統合 |
| App signal | product / flag 依存 | compat warning、native load / startup、性能差 |
| 対応 | 4 KB / 16 KB artifact を区別 | `pageSizeCompat` は一時 mitigation とし、全 `.so` を16 KB alignedで再build |

Android 15 tag にも staging code があるため、「コードが完全になかった」とは扱わない。
公式公開挙動と API surface の比較として Android 16 を target にする。

## OS / targetSdk マトリクス

| 項目 | Android 15 / target 35 | Android 16 / target 35 | Android 16 / target 36 |
| --- | --- | --- | --- |
| JobScheduler quota | baseline | 新 quota policy | target 35 と同じ |
| Abandoned job | generic timeout | abandoned reason | target 35 と同じ |
| Important while foreground | legacy flag path | no-op | target 35 と同じ |
| Fixed-rate | legacy catch-up | legacy catch-up | catch-up 最大1回 |
| Broadcast priority | process間priority依存があるか確認 | 公式は依存を避けると案内。unordered scopeとordered逐次処理を分ける | target 35と同じ条件を確認 |
| ART | module version依存 | platform / module更新 | target 35 と同じ |
| 16 KB compat | staging / product依存 | 公開compat mode | target 35 と同じ |

## 比較試験

| ケース | 固定条件 | Trigger | Expected Android 15 | Expected Android 16 | 観測結果 |
| --- | --- | --- | --- | --- | --- |
| C1 | 同一 long-running job | topからbackgroundへ | exemption経路を記録 | quota stop / pending | 未実施 |
| C2 | `jobFinished()`漏れ | timeout | generic timeout | abandoned reason | 未実施 |
| C3 | 同一 fixed-rate task | process freeze / resume | 複数catch-up | target36で最大1回 | 未実施 |
| C4a | 別process receivers | unordered broadcast | priorityに応じた制約を確認 | LIMIT_PRIORITY_SCOPEの経路を確認 | 未実施 |
| C4b | 別process receivers | ordered broadcast | 逐次配信/result/abortを確認 | 逐次処理は残る。公式の順序非依存指針と分離 | 未実施 |
| C5 | 同一 APK / `.so` | 16 KB device起動 | product依存 | compat mode / warning | 未実施 |

<a id="evidence--human-decision"></a>

## 根拠と所有者の判断

各比較の Facts、AOSP source context、confidence はリンク先主レポートを正とする。
このファイルの内容は documentation synthesis であり、Observed result と Human Decision は確定しない。
