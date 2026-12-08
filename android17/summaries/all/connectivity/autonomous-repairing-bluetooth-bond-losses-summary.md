<a id="bluetooth-bond-loss-に対する-autonomous-re-pairing---1ページ要約"></a>

<a id="bluetoothのボンド喪失-に対する-autonomous-re-pairing---1ページ要約"></a>

# Bluetoothのボンド喪失時の自動再ペアリング - 1ページ要約

## 結論

Android 17 では、Bluetooth bond loss 後に system が autonomous re-pairing を試行できる。`ACTION_PAIRING_REQUEST` の context と `ACTION_KEY_MISSING` の timing が変わるため、companion app / peripheral app は recovery flow を確認する必要がある。

Bluetooth module では `EXTRA_PAIRING_CONTEXT`、`PAIRING_CONTEXT_REPAIRING`、bond loss 検出後の autonomous repairing、失敗時の `ACTION_KEY_MISSING` broadcast path を確認した。targetSdkVersion ゲートは見つからないため、OS 更新で Bluetooth bond loss recovery flow に影響する all-apps change と扱う。

公式文書によると、既存のセキュリティ鍵が置き換えられるのは、再ペアリングに成功し、新しい接続が以前の bond と同等以上のセキュリティレベルを満たす場合に限られる。セキュリティレベルの比較と鍵の置き換え条件については、Bluetooth module と周辺機器を使った検証が残っている。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: High

## 必要な対応

- 手動でのペアリング解除 / 再ペアリング手順を棚卸しする。
- `EXTRA_PAIRING_CONTEXT` を使い、通常のペアリングと自動再ペアリングを区別する。
- `ACTION_KEY_MISSING` は自動再ペアリングに失敗した場合だけ届くことを前提にテストする。
- `ACTION_BOND_STATE_CHANGED` / `getBondState()` から `BOND_NONE`、`BOND_BONDING`、`BOND_BONDED` の全分岐を確認する。特に、`BOND_NONE` で即座に `createBond()` や独自のペアリング UI を開始する実装は、システムによる自動修復と競合する可能性がある。
- ペアリング / 復旧に関する broadcast や独自 UI を持たない一般的なアプリは、コード変更が必要になる可能性が低い。連携アプリでは、自動修復の成功 / 失敗、ユーザーによる拒否、システム UI とアプリ UI が重複しないことを確認する。

## 対象条件

### 適用条件

- 主分類: OS_UPDATE_ALL_APPS
- OS アップデート / 全アプリ（OS update / all apps）: 公式文書上は該当候補。targetSdkVersion 条件なし。
- targetSdkVersion 37 以上: 公式文書上は不要。
- その他の必須条件: Bluetooth peripheral bond loss、system autonomous re-pairing attempt、Bluetooth module feature flag が有効、companion app の pairing / key missing handling。
- Compat Change ID: 見つからない。AOSP 根拠 は Bluetooth module feature flag と platform flag。
- 信頼度: High

## 検証と未確認

- 2026-08-22の再検証では、実機観測を新規実施していない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/all/connectivity/autonomous-repairing-bluetooth-bond-losses.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/all/connectivity/autonomous-repairing-bluetooth-bond-losses.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/all/connectivity/autonomous-repairing-bluetooth-bond-losses.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断
