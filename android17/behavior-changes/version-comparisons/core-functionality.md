<a id="android-16--17-core-functionality-挙動比較"></a>

# Android 16 → 17 コア機能 挙動比較

## 再検証に伴う確認（2026-12-08）

[主レポート全件の再検証記録](../../analysis/REVALIDATION_2026-12-08.md)と照合し、今回の条件訂正がこの資料へ影響する箇所を確認した。対象アプリの実装監査・ビルド・実機試験は未実施。個別の適用条件・証拠・信頼度はリンク先の主レポートを正とする。

- メモリ制限の現行設定はsystem配置。終了理由のQPR別条件と手動サイズの単位差は主レポートを参照する。
- target37のCompatに加え、プロセス種別・DeliQueueの全アプリflag等の条件があるため、旧targetが必ず旧queueになるとは扱わない。

## 先に結論

App memory limitsはOS updateだけでも端末条件次第で影響する。
MessageQueueとstatic final fieldはAndroid 17 + targetSdkVersion 37が主gateであり、
target36では新しいCompat gateは既定無効。ただし並行MessageQueueはAndroid16のfeature flag/core-process経路にもあり、17でもcore/Deli override条件を別に確認する。

## 比較範囲

- [比較一覧](README.md)
- [Android 17対応例](../implementation-examples/core-functionality.md)
- 比較元: Android 16 / `android-16.0.0_r4`
- 対象: Android 17 / `android-17.0.0_r2`
- App build: 同一build
- 観測結果: 対象アプリで未実施

## 項目別比較

<a id="app-memory-limits"></a>

### アプリのメモリ制限

- [主レポート](../all/core-functionality/app-memory-limits.md)
- [要約](../../summaries/all/core-functionality/app-memory-limits-summary.md)
- 適用: `OS_UPDATE_ALL_APPS` + system configuration（r2: `/system/etc/memory-limiter-config.xml`） / RAM / process state

| 観点 | Android 16 | Android 17 |
| --- | --- | --- |
| System behavior | Android 17の`MemoryLimiter`によるapp process別上限なし | total RAMとprocess visibilityに応じたlimitを設定し、極端なoutlierを終了させ得る |
| App signal |通常のLMK / OOM / process death | `REASON_MEMORY_LIMITER`（17）、または `REASON_OTHER` + `MemoryLimiter:AnonSwap`（公式のQPR別条件とr2 flagを確認）、process death |
| 対応 | peak RSS / anon swapをbaseline化 | image / video / cache / leakのpeakを削減し、process recreationとresumeを保証 |

状態差:

```text
Android 16: memory growth -> system-wide pressure時の既存memory management
Android 17: memory growth -> per-process configured limit超過 -> process終了
```

すべてのAndroid 17端末がlimitを課すわけではない。
`/system/etc/memory-limiter-config.xml`と`am memory-limiter status`で端末条件を確認する。

<a id="new-lock-free-implementation-of-messagequeue"></a>

### MessageQueueの新しいロックフリー実装

- [主レポート](../target/core-functionality/messagequeue-lock-free.md)
- [要約](../../summaries/target/core-functionality/messagequeue-lock-free-summary.md)
- 適用: `TARGET_SDK_37`
- Compat Change ID: `USE_NEW_MESSAGEQUEUE = 421623328`

| 観点 | Android 16 / target 36 | Android 17 / target 37 |
| --- | --- | --- |
| System behavior | Combined実装が既にあり、feature flag・core-process条件で選択 | target37 Compatが既定有効。core/Deli overrideも確認 |
| App signal | private fields / methodsへのreflectionが偶然動く場合がある | private layout依存でreflection failure、test failure、SDK不整合 |
| 対応 | hidden / private accessを検出 | public Looper / Handler APIへ移行し、Robolectric legacy modeも更新 |

通常のpublic APIだけを使うappでは、主な差はperformance / missed frame改善として現れる。

<a id="static-final-fields-are-now-unmodifiable"></a>

### static finalフィールドの変更禁止

- [主レポート](../target/core-functionality/static-final-fields.md)
- [要約](../../summaries/target/core-functionality/static-final-fields-summary.md)
- 適用: `TARGET_SDK_37_CONDITIONAL`

| 観点 | Android 16 / target 36 | Android 17 / target 37 |
| --- | --- | --- |
| System behavior | Android 17のtarget37強制ruleなし。runtime / field条件によりmutation pathが残る | reflection / JNIによる`static final`書き換えを拒否 |
| App signal | test hook / patchが動作し得る | reflectionは`IllegalAccessException`、JNI `SetStatic*Field()`はcrash |
| 対応 | app / SDK / testのfield mutationを検索 | dependency更新、DI / mutable test seam / supported configurationへ移行 |

「Java上推奨されない操作がAndroid 16で常に成功する」という意味ではない。
比較対象はAndroid 17で追加されたtarget37 enforcementである。

## OS / targetSdk マトリクス

| 項目 | Android 16 / target36 | Android 17 / target36 | Android 17 / target37 |
| --- | --- | --- | --- |
| App memory limits |新limiterなし | device条件で適用 | target36と同じ |
| MessageQueue | flag/core-process条件で並行実装も選択可能 | Compatは既定無効だがcore/Deli条件あり | Compat既定有効で並行queue |
| Static final | target37 enforcementなし | legacy compatibility | mutation拒否 |

## 比較試験

| ケース | Trigger | Expected Android 16 | Expected Android 17 | 観測結果 |
| --- | --- | --- | --- | --- |
| C1 | large image / cacheでmemory増加 |既存memory management | configured deviceでlimit終了 | 未実施 |
| C2 | Handler / Looper stress | 採用queueとflag/core条件を記録 | target37のCompat有効と採用queueを記録 | 未実施 |
| C3 | MessageQueue private reflection |動作し得る | target37で破損可能性 | 未実施 |
| C4 | reflection static final write | runtime依存 | `IllegalAccessException` | 未実施 |
| C5 | JNI static final write | runtime依存 | crash | 未実施 |

<a id="evidence--human-decision"></a>

## 根拠と所有者の判断

Facts、AOSP gate、device条件、confidenceは主レポートを正とする。
このファイルはExpected behaviorのsynthesisであり、Observed resultとHuman Decisionは確定しない。
