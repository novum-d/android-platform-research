<a id="background-audio-hardening---1ページ要約"></a>

# バックグラウンド音声の制限強化 - 1ページ要約

> 役割メモ:
> この要約は Background audio hardening の Android 17 全アプリ共通制限を中心に扱う。
> targetSdkVersion 37 追加条件は [target/media/background-audio-hardening-summary.md](../../target/media/background-audio-hardening-summary.md) も参照する。

## 結論

Android 17 では、background からの audio playback、audio focus request、volume / ringer mode API が audio hardening の対象になる。AOSP では `HardeningEnforcer`、`AudioService`、AppOps、foreground audio control capability の連携が確認できる。

公式の全アプリ向けページと targetSdkVersion 37 向けページの両方に、同じ変更が掲載される二層構造である。全アプリ向けの共通条件として、ユーザーに表示されている Activity、または `SHORT_SERVICE` 以外の実行中の FGS が必要になる。targetSdkVersion 37 以上では、バックグラウンドの FGS に WIU capability があること、または exact alarm permission と `USAGE_ALARM` の例外を満たすことが追加で求められる。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium

## 必要な対応

- 必須対応: playback、audio focus、volume / ringer mode API の background 利用箇所を棚卸しする。
- 対応候補: Media3 `MediaSessionService` または user-initiated な `mediaPlayback` FGS flow を使う。
- 実装確認: audio focus result code、`AudioHardening` log、`dumpsys audio` を確認する。

## 対象条件

### 適用条件

- 主分類: OS_UPDATE_ALL_APPS
- OS アップデート / 全アプリ（OS update / all apps）: Android 17 上で background audio interaction を行い、audio AppOps / lifecycle / FGS capability 条件を満たせない場合に影響する。
- targetSdkVersion 37 以上: 共通制限の必須条件ではない。target 37 では strict level の追加条件がある。
- その他の必須条件（Other required conditions）: audio playback、audio focus request、volume / ringer mode API を background で利用すること。
- Compat Change ID: 確認できず
- Compat既定状態: audio flags / AppOps / AudioPolicy hardening override に依存
- 信頼度: Medium

### 顧客影響

- background から audio focus を取得する処理は `AUDIOFOCUS_REQUEST_FAILED` を受ける可能性がある。
- background から volume / ringer mode を変更する処理は例外なしで no-op になる可能性がある。
- playback は native AudioPolicy / audioserver 側で mute され、framework には `AudioHardening background playback ... muted` event が通知される。

<a id="影響対象who-is-affected"></a>

### 影響対象

- 対象アプリ: music、radio、podcast、audiobook、video streaming、alarm、timer、reminder、background sound、通話、ナビゲーション。
- 対象機能: background playback、audio focus request、volume / ringer mode change、boot / scheduled work からの audio interaction。
- 対象条件: visible activity または適切な foreground service / foreground audio control capability なしに background audio interaction を行う場合。

## 検証と未確認

- Java framework側は確認済みだが、native AudioPolicy / audioserver側にもまたがる再生ミュートの最終条件は、このcheckoutだけでは完全には確認できていない。
- 2026-08-22の再検証では、実機観測を新規実施していない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/all/media/background-audio-hardening.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/all/media/background-audio-hardening.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/all/media/background-audio-hardening.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断
