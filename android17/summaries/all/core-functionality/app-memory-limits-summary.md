<a id="app-memory-limits---1ページ要約"></a>

# アプリのメモリ制限 - 1ページ要約

## 結論

Android 17 では、端末の合計 RAM に基づくアプリごとのメモリ制限が導入される。AOSP では `MemoryLimiter` が `ActivityManagerService` / `ProcessRecord` に接続され、プロセス状態に応じたメモリ / swap 制限を native cgroup 層に渡す。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: High

## 必要な対応

- 必須対応: メモリ使用量のベースラインを測定し、`ApplicationExitInfo` で `REASON_OTHER` / `MemoryLimiter:AnonSwap` を収集できるようにする。
- 対応候補: `am memory-limiter status`、`manual <pid> <percent>|none`、`ignore <uid>|none|all` と trigger-based profiling を使って、制限到達時の挙動と heap dump を確認する。
- 不要: memory limiter 非対象端末、または制限に到達しないアプリ セッションでは直接影響は限定的。

## 対象条件

### 適用条件

- 主分類: OS_UPDATE_ALL_APPS
- OS アップデート / 全アプリ: はい / 条件付き。AOSP に targetSdkVersion ゲートは確認されず、端末 / ベンダー設定条件で有効化される。
- targetSdkVersion 37 以上: 不要。targetSdkVersion ゲートは確認されない。
- その他の必須条件: 一部の Android 端末のみ。`/vendor/etc/memory-limiter-config.xml`、端末 RAM、プロセス状態、メモリ使用量が関係する。
- Compat Change ID: 確認されず
- Compat既定状態: compat framework ではなく feature flag / ベンダー設定 / DeviceConfig に依存

### 顧客影響

- 対象端末で極端なメモリリーク / メモリ使用量の外れ値があるセッションは、`REASON_OTHER` / `MemoryLimiter:AnonSwap` としてプロセス終了する可能性がある。

### 影響対象

- 対象アプリ: Android 17 上で動作し、memory limiter 対象端末上で実行されるアプリ。
- 対象機能: 大きなメモリ使用、画像 / 動画処理、ML inference、WebView、大量 cache、background sync、native heap usage。
- 対象条件: アプリ セッションがメモリ制限に到達する場合。

## 検証と未確認

- ベンダー設定の実端末別デフォルト、native cgroup eventの実機挙動、端末ごとの制限値は未確認。
- 2026-08-22の再検証では、実機観測を新規実施していない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/all/core-functionality/app-memory-limits.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/all/core-functionality/app-memory-limits.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/all/core-functionality/app-memory-limits.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- 人間による判断が必要

判断（Decision）:
- 人間による判断が必要
