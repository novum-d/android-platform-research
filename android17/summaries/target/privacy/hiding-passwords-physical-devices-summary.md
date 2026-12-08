# 物理デバイス入力時のパスワード非表示 - 1ページ要約

## 結論

Android 17 では、targetSdkVersion 37 以上のアプリで physical input device を使って password field に入力する場合、`show_passwords_physical` setting により既定で全 password characters が非表示になる、と公式文書は説明している。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High

## 必要な対応

- 必須対応: password field と custom password UI を棚卸しし、physical keyboard / touchscreen の両方で Android 17 テストを行う。
- 対応候補: UI test、support 文言、custom transformation が last-character reveal を前提としていないか確認する。
- 不要: password field を持たないアプリでは直接影響は限定的。

## 対象条件

### 適用条件

- 主分類: TARGET_SDK_37_CONDITIONAL
- OS アップデート / 全アプリ（OS update / all apps）: No。AOSP の Change ID は targetSdkVersion 37 以上で デフォルト有効。
- targetSdkVersion 37 以上: Yes。`@EnabledSince(targetSdkVersion = Build.VERSION_CODES.CINNAMON_BUN)` で確認。
- その他の必須条件（Other required conditions）: password field、physical input device、touchscreen input の setting 分岐。
- Compat Change ID: `417951523` / `SPLIT_SHOW_PASSWORDS_TO_TOUCH_AND_PHYSICAL`
- Compat既定状態: targetSdkVersion 36 では デフォルト無効、targetSdkVersion 37 以上で デフォルト有効

### 顧客影響

- 要確認

<a id="影響対象who-is-affected"></a>

### 影響対象

- 対象アプリ: targetSdkVersion 37 へ更新し、password field を持つアプリ。
- 対象機能: login、sign-up、password confirmation、custom password field、password visibility toggle。
- 対象条件: external keyboard など physical input device で password を入力する場合。touchscreen input は `show_passwords_touch` が適用される。

## 検証と未確認

- 2026-08-22の再検証では、実機観測を新規実施していない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/privacy/hiding-passwords-physical-devices.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/privacy/hiding-passwords-physical-devices.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/privacy/hiding-passwords-physical-devices.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- 人間による判断が必要

判断（Decision）:
- 人間による判断が必要
