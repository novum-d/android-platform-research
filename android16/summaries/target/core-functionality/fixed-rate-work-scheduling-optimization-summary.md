# 固定間隔処理のスケジューリング最適化（Fixed rate work scheduling optimization）- 1ページ要約

## 結論

targetSdkVersion 36 以上では、`ScheduledThreadPoolExecutor` / `ScheduledExecutorService` と `Timer` の `scheduleAtFixedRate` は、実行できなかった複数周期分の処理を復帰直後にまとめて実行しない。
復帰時に即時実行される未実行処理は最大1回となる。復帰直後の負荷は下がる一方で、実行回数に依存する処理は見直しが必要である。
API 自体は `@Deprecated` ではない。ただし Android Lint は、cached process の復帰時に処理が集中する同じ問題を理由に、`DiscouragedApi` として警告する。Android 16 の変更で警告理由の一部は緩和されるが、古い OS や fixed-rate 固有の挙動に起因するリスクは残る。

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- 信頼度: High

## 必要な対応

- 必須対応: 未実行回数を業務ロジックとして扱っている場合は、最終処理時刻から明示的に差分を計算する設計へ見直す。

- 対応候補: `scheduleAtFixedRate` の利用箇所を棚卸しし、compat flag の有効時 / 無効時で復帰時の実行回数を比較する。

- 移行候補: 前回の実際の開始時刻基準でよい場合は `Timer#schedule(..., period)`、前回処理完了から一定間隔を空ける場合は `ScheduledExecutorService#scheduleWithFixedDelay`。

追加の対応は[主レポートの補足記録](../../../behavior-changes/target/core-functionality/fixed-rate-work-scheduling-optimization.md#要約の補足記録)を参照する。

## 対象条件

<a id="適用条件applicability"></a>

### 適用条件

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- OS アップデート / 全アプリ: いいえ。Android 16 へ OS アップデートしただけで、targetSdkVersion 35 以下のアプリに既定で適用される根拠は確認していない。
- targetSdkVersion 36 以上: はい。executor 側の Change ID 288912692 と Timer 側の Change ID 351566728 は、いずれも targetSdkVersion 36 以上で既定で有効になる。
- その他の必須条件: `ScheduledExecutorService` / `ScheduledThreadPoolExecutor` または `Timer` の `scheduleAtFixedRate` を使用し、プロセスの凍結や一時停止などによって複数周期を実行できないまま復帰すること。
- Compat Change ID: executor は `STPE_SKIP_MULTIPLE_MISSED_PERIODIC_TASKS` / 288912692、Timer は `SKIP_MULTIPLE_MISSED_PERIODIC_TASKS` / 351566728
- Compat の既定状態: Android 16 / API level 36 以上を対象とするアプリで有効。

<a id="顧客影響customer-impact"></a>

### 顧客影響

- 要確認

理由:
- `scheduleAtFixedRate` を使わないアプリには直接影響しない。
- fixed-rate の未実行分を、ポーリング、再試行、同期、後処理、メトリクス送信の実行回数として見込んでいる場合は影響がある。

<a id="影響対象who-is-affected"></a>

### 影響対象

- `ScheduledThreadPoolExecutor` / `ScheduledExecutorService` または `Timer` の `scheduleAtFixedRate` を使うアプリ。
- 未実行分がまとめて実行されることに依存している処理。
- 定期的なポーリング、同期、メトリクス送信、再試行、後処理を fixed-rate で実装している処理。
- fixed-rate の処理が冪等でない実装。

## 検証と未確認

- Android 15タグにも同じ実装があり、端末のモジュール状態や強制有効化フラグによる差は別途確認が必要である。原調査の顧客向け主範囲はAndroid 16・targetSdkVersion 36以上としている。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/core-functionality/fixed-rate-work-scheduling-optimization.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/core-functionality/fixed-rate-work-scheduling-optimization.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/core-functionality/fixed-rate-work-scheduling-optimization.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- 未判断

判断（Decision）:
- 未判断

管理者向け注記:
- 最終優先度、影響度、リリース判断、顧客通知の優先度は、リポジトリ管理者が判断する。
