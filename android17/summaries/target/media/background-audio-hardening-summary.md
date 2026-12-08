# バックグラウンド音声の制限強化 - 1ページ要約

> 役割メモ:
> この要約は、バックグラウンド音声の制限強化の targetSdkVersion 37 追加条件を中心に扱う。
> Android 17 上の全アプリに関係する共通制限は [all/media/background-audio-hardening-summary.md](../../all/media/background-audio-hardening-summary.md) を参照する。

## 結論

Android 17 では、targetSdkVersion 37 以上のアプリに対して background audio hardening がより厳しくなる。AOSP では `HardeningEnforcer` の CINNAMON_BUN target check、AppOps、alarm exception、foreground audio control capability が確認できる。

これは、全アプリ向けの変更とは独立した別の変更ではない。Android 17 の全アプリに共通する「ユーザーに表示されている Activity、または実行中の FGS」という条件に加えて、targetSdkVersion 37 以上では、WIU capability または exact alarm permission + `USAGE_ALARM` の例外が必要になる。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: Medium

## 必要な対応

- 必須対応: targetSdkVersion 37 へ上げる前に background audio API 呼び出し箇所を棚卸しする。
- 対応候補: Media3 `MediaSessionService` または user-initiated な `mediaPlayback` FGS flow を使う。
- alarm 対応: exact alarm permission と `AudioAttributes.USAGE_ALARM` を明確にする。

## 対象条件

### 適用条件

- 主分類: TARGET_SDK_37_CONDITIONAL
- OS アップデート / 全アプリ: 共通制限は [all/media/background-audio-hardening-summary.md](../../all/media/background-audio-hardening-summary.md) 側で扱う。
- targetSdkVersion 37 以上: Android 17 の `HardeningEnforcer` は `targetSdk < Build.VERSION_CODES.CINNAMON_BUN` を緩和条件にしており、37 以上では strict level に進みうる。
- その他の必須条件: background audio interaction、AppOps denial、FGS / foreground audio control capability 不足、exact alarm + `USAGE_ALARM` exception を満たさないこと。
- Compat Change ID: 確認できず
- Compat既定状態: audio flags / AppOps / AudioPolicy hardening override に依存
- 信頼度: Medium

### 顧客影響

- targetSdkVersion 37 化後、background の audio focus request が失敗しやすくなる。
- background の volume / ringer mode 変更が no-op になる可能性がある。
- FGS があっても foreground audio control capability を満たせない場合、playback / focus / volume が制限される可能性がある。

### 影響対象

- 対象アプリ: background で audio playback、audio focus request、volume change APIs を使うアプリ。
- 対象機能: 音楽、ポッドキャスト、アラーム、通話、ナビゲーション、音声通知。
- 対象条件: targetSdkVersion 37 以上、background state、FGS / foreground audio control capability 不足、alarm exception 不成立。

## 検証と未確認

- Java framework側のtargetSdkVersionゲート、アラーム例外、focus / volumeの失敗条件は確認済みだが、再生ミュートの最終判定はnative AudioPolicy / audioserver側にもまたがる。
- 2026-08-22の再検証では、実機観測を新規実施していない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/media/background-audio-hardening.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/media/background-audio-hardening.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/media/background-audio-hardening.md#要約の補足記録)を参照する。

<a id="人間の判断欄"></a>

### 所有者の判断

最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断
