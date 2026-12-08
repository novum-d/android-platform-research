<a id="messagequeue-の新しい-lock-free-実装---1ページ要約"></a>

# MessageQueueの新しいロックフリー実装 - 1ページ要約

## 結論

Android 17 では、targetSdkVersion 37 以上のアプリに新しい lock-free `android.os.MessageQueue` 実装が適用される、と公式文書は説明している。通常の public API 利用よりも、private field / private method への reflection が互換性リスクになる。

- 主分類: TARGET_SDK_37
- 信頼度: High

## 必要な対応

- 必須対応: `MessageQueue` private field / private method への reflection 利用を棚卸しする。
- 対応候補: 該当箇所を public API ベースに移行し、SDK を Android 17 対応版に更新する。Espresso は 3.7.0 以上、Robolectric は 4.17 以上に更新し、`@LooperMode(LEGACY)` は `@LooperMode(PAUSED)` へ移行する。
- 不要: public API のみを使っており、関連 SDK も private reflection していないことを確認できる場合は、互換性対応は限定的。

## 対象条件

### 適用条件

- 主分類: TARGET_SDK_37
- OS アップデート / 全アプリ: No。AOSP の `USE_NEW_MESSAGEQUEUE` は targetSdkVersion 37 以上で デフォルト有効。
- targetSdkVersion 37 以上: Yes。`@EnabledAfter(targetSdkVersion = Build.VERSION_CODES.BAKLAVA)` により Android 16 / API 36 より後で有効。
- その他の必須条件: `MessageQueue` private field / private method への reflection が互換性リスク条件。
- Compat Change ID: `421623328` / `USE_NEW_MESSAGEQUEUE`
- Compat既定状態: targetSdkVersion 36 では デフォルト無効、targetSdkVersion 37 以上で デフォルト有効

### 顧客影響

- 要確認

### 影響対象

- 対象アプリ: targetSdkVersion 37 への更新を予定している Android アプリ。
- 対象機能: main thread monitoring、message queue instrumentation、ANR / jank monitoring、performance diagnostics。
- 対象条件: 自社コードまたは SDK が `MessageQueue` の private implementation detail に reflection している場合。

## 検証と未確認

- `Flags.useConcurrentMessageQueueInApps()`の端末設定の既定値がOEM imageでどう設定されるかと、非公開構造へのreflectionに依存するSDKごとの実害は未確認。
- 2026-08-22の再検証では、実機観測を新規実施していない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/core-functionality/messagequeue-lock-free.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/core-functionality/messagequeue-lock-free.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/core-functionality/messagequeue-lock-free.md#要約の補足記録)を参照する。

<a id="人間の判断欄"></a>

### 所有者の判断

最終優先度:
- 人間による判断が必要

判断（Decision）:
- 人間による判断が必要
