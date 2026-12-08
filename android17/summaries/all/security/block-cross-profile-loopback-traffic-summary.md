<a id="cross-profile-loopback-traffic-のブロック---1ページ要約"></a>

<a id="プロファイル間ループバック通信-traffic-のブロック---1ページ要約"></a>

# プロファイル間ループバック通信のブロック - 1ページ要約

## 結論

Android 17 では、cross-profile loopback traffic が default で許可されなくなる。same-profile loopback traffic は影響を受けないため、localhost 全般の禁止ではなく、profile boundary を跨ぐ loopback communication の制限として扱う。

AOSP framework では `USE_LOOPBACK_INTERFACE` / `FORCE_USE_LOOPBACK_INTERFACE` permission と関連 feature flags、BPF permission allowlist への追加を確認した。packet-level enforcement は Connectivity / netd / BPF 側の追加確認が必要。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium

## 必要な対応

- 必須対応: localhost / loopback 利用箇所を棚卸しし、same-profile か cross-profile かを確認する。
- 対応候補: cross-profile communication は managed profile / enterprise 向けの公式 mechanism へ移行する。
- 不要: single profile device、same-profile loopback のみ、loopback を使わないアプリでは直接影響は限定的。

## 対象条件

### 適用条件

- 主分類: OS_UPDATE_ALL_APPS
- OS アップデート / 全アプリ（OS update / all apps）: 該当。Android 17 以上で動作する全アプリに target API level に関係なく適用と明記されている。
- targetSdkVersion 37 以上: 不要。target API level に関係なく適用。
- その他の必須条件（Other required conditions）: 複数 profile があり、loopback traffic が profile boundary を跨ぐこと。same-profile loopback は対象外。
- Compat Change ID: 確認できず
- Compat既定状態: 未確認
- 信頼度: Medium

### 顧客影響

- work profile / personal profile 間で localhost service に接続する設計が失敗する可能性がある。
- enterprise companion、DPC support、profile 間 helper、testing / diagnostic bridge などで影響が出る可能性がある。

<a id="影響対象who-is-affected"></a>

### 影響対象

- 対象アプリ: work profile / personal profile など複数 profile 間で localhost / loopback communication を使うアプリ。
- 対象機能: enterprise companion、DPC support、profile 間 helper、testing / diagnostic bridge。
- 対象条件: one profile で server を起動し、別 profile から `localhost` / `127.0.0.1` / `::1` へ接続する場合。

## 検証と未確認

- パケット単位のブロック、プロファイル間の判定、同一プロファイルの例外は`frameworks-base`だけでは確認できず、Connectivity / netd / BPF側の追加根拠が必要。
- 2026-08-22の再検証では、実機観測を新規実施していない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/all/security/block-cross-profile-loopback-traffic.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/all/security/block-cross-profile-loopback-traffic.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/all/security/block-cross-profile-loopback-traffic.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断
