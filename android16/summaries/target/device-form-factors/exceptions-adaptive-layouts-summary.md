<a id="exceptions---1ページ要約one-page-summary"></a>

# Exceptions - 1ページ要約

## 結論

`Exceptions` は、Android 16 adaptive layouts の base behavior が適用されない条件を扱う節である。
公式文書の例外は、game、user が aspect ratio settings で app default behavior を明示選択する場合、`sw600dp` 未満の screen。
AOSP では game は `ApplicationInfo.CATEGORY_GAME`、small screen は `DisplayContent#isLargeScreen()`、user setting は `AppCompatAspectRatioOverrides` を通じて `ActivityRecord#isUniversalResizeable()` に接続される。

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- 信頼度: High

## 必要な対応

- 必須対応: targetSdkVersion 36 化する large screen 対応対象アプリで、例外条件に入らない場合。
- 要確認: game は `ApplicationInfo.category` が `CATEGORY_GAME` になっているか確認する。
- 要確認: user aspect ratio settings の app default / fullscreen / custom ratio で表示差を確認する。
- 要確認: OEM device / emulator / Pixel で DeviceConfig や package opt-out による差を記録する。
- 一時対応: `PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY=true` は Android 16 では使えるが、API 37 以降に向けた恒久対応ではない。

## 対象条件

<a id="適用条件applicability"></a>

### 適用条件

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- OS アップデート / 全アプリ（OS update / all apps）: No。Android 16 へ OS アップデートしただけで targetSdkVersion 35 以下の全アプリに既定適用されるとは判断しない。
- targetSdkVersion 36 以上: Yes。`UNIVERSAL_RESIZABLE_BY_DEFAULT` / 357141415 が targetSdkVersion 36 以上で default enabled。
- その他の必須条件（Other required conditions）: Android 16 以上、display `sw >= 600dp`、game ではない、user aspect ratio setting exception なし、temporary opt-out なし、OEM / device config による抑止なし。
- Compat Change ID: `UNIVERSAL_RESIZABLE_BY_DEFAULT` / 357141415
- Compat既定状態: Android 16 / API level 36 以上を target するアプリで enabled。
- 一時回避設定: `android.window.PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY=true` を application または activity property として指定。ただし公式文書と AOSP TODO は API 37 以降で使えなくなる予定を示す。

<a id="顧客影響customer-impact"></a>

### 顧客影響

- 要確認

理由:
- 例外条件に入る場合、Android 16 / targetSdkVersion 36 でも base behavior は抑止される。
- 例外条件に入らないlarge screenでは、固定方向、サイズ変更不可、min/max aspect ratio、pillarboxingの前提が崩れる。
- OEM / DeviceConfig と user aspect ratio settings により、端末やユーザー設定ごとに見え方が変わる可能性がある。

<a id="影響対象who-is-affected"></a>

### 影響対象

- games / `android:appCategory="game"` を指定しているアプリ。
- game だが `appCategory` を指定していないアプリ。
- user aspect ratio settings に依存するアプリ。
- OEM device configuration の影響を受ける可能性があるアプリ。
- `sw < 600dp` の phone / small screen 前提のアプリ。
- temporary opt-out 済みアプリ。
- portrait / landscape 固定に依存するアプリ。
- `resizeableActivity=false` に依存するアプリ。
- `minAspectRatio` / `maxAspectRatio` に依存するアプリ。
- pillarboxing / compatibility mode に依存するアプリ。
- Compose UI / View UI のどちらも対象。

## 検証と未確認

- ゲームの例外はカテゴリ設定、ユーザーの例外はアスペクト比設定の条件に依存する。OEM・DeviceConfigによる小画面への上書きは、標準の大画面向け適用条件と区別する。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/device-form-factors/exceptions-adaptive-layouts.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/device-form-factors/exceptions-adaptive-layouts.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/device-form-factors/exceptions-adaptive-layouts.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- 未判断

判断（Decision）:
- 未判断

所有者のメモ:
- 最終優先度、severity、release readiness、顧客 communication priority は repository owner が判断する。
