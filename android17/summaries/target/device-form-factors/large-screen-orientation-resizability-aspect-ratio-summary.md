# 大画面で画面向き・リサイズ可否・アスペクト比制約を無視するプラットフォーム API の変更（sw >= 600dp） - 1ページ要約

## 結論

Android 17 では、targetSdkVersion 37 以上のアプリで、Android 16 / SDK 36 では可能だった large screen 制約無視への opt-out が利用できなくなる。

AOSP では `UNIVERSAL_RESIZABLE_BY_DEFAULT = 357141415L` が Android 16 target 以上で制約無視を有効化し、`DISABLE_OPT_OUT_UNIVERSAL_RESIZABLE_BY_DEFAULT = 447301631L` が Android 17 target 以上で `PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY` を無効化する。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High

## 必要な対応

- 必須対応候補: Android 16 opt-out property、`screenOrientation`、`resizeableActivity`、`minAspectRatio` / `maxAspectRatio`、`setRequestedOrientation()` 依存を棚卸しする。
- 対応候補: `sw >= 600dp` の tablet / foldable / desktop windowing でレイアウトを検証する。
- 例外確認: game category、user aspect ratio setting、`sw < 600dp`。

## 対象条件

### 適用条件

- 主分類: TARGET_SDK_37_CONDITIONAL
- OS アップデート / 全アプリ（OS update / all apps）: 主条件ではない。Android 17 target で opt-out が無効化される。
- targetSdkVersion 37 以上: 該当。
- その他の必須条件（Other required conditions）: `sw >= 600dp`、game 以外、orientation / resizability / aspect ratio restriction、Android 16 opt-out 依存。
- Compat Change ID: `357141415L` (`UNIVERSAL_RESIZABLE_BY_DEFAULT`), `447301631L` (`DISABLE_OPT_OUT_UNIVERSAL_RESIZABLE_BY_DEFAULT`)
- Compat既定状態: Android 16 target で制約無視 enabled、Android 17 target で opt-out disabled。

### 顧客影響

- 固定 portrait、non-resizable、固定 aspect ratio を前提にした UI は、tablet、foldable、desktop windowing、multi-window で想定外に resize / full area 表示される可能性がある。
- Android 17 target では Android 16 opt-out に依存できない。
- large screen adaptive UI、configuration change、fold / unfold、multi-window resize の検証が必要。

## 検証と未確認

- 2026-08-22の再検証では、実機観測を新規実施していない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/device-form-factors/large-screen-orientation-resizability-aspect-ratio.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/device-form-factors/large-screen-orientation-resizability-aspect-ratio.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/device-form-factors/large-screen-orientation-resizability-aspect-ratio.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断
