<a id="for-applications-compiling-against-android-15-api-level-35-or-lower---1ページ要約one-page-summary"></a>

# For applications compiling against Android 15 (API level 35) or lower - 1ページ要約

## 結論

この subsection は Android 16 default hardening そのものではなく、compileSdkVersion 35 以下のアプリが `Intent#removeLaunchSecurityProtection()` を reflection で呼ぶ fallback guidance である。

公式文書は reflection を「可能だが非推奨」とし、将来 API 変更に弱いこと、可能なら compileSdkVersion 36 以上に更新して direct API を使うことを勧めている。AOSP では method body が missing / invalid creator token flag と creator token info を削除することを確認した。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: Medium

## 必要な対応

- reflection fallback を使う前に nested Intent validation を修正する。
- reflection opt-out は first-party / allowlisted flow に限定する。
- reflection failure を log / telemetry に残す。
- compileSdkVersion 36 へ移行し、direct API path にする。
- direct API 化後も opt-out を広げず、最終的には opt-out 削除を目指す。

## 対象条件

<a id="適用条件applicability"></a>

### 適用条件

- 主分類: `OS_UPDATE_ALL_APPS`
- OS アップデート / 全アプリ（OS update / all apps）: Yes / Conditional。親項目の Android 16 Intent redirection hardening に関係する。
- targetSdkVersion 36 以上: No。targetSdkVersion 36 は reflection fallback の runtime gate ではない。
- compileSdkVersion 35 以下: この subsection の中心条件。direct API 参照ができない場合の reflection fallback。
- compileSdkVersion 36 以上: sibling subsection の direct API path。
- runtime 条件: nested / sub-level Intent launch が default hardening 対象になり、アプリが reflection で `removeLaunchSecurityProtection()` を呼ぶ場合。

<a id="影響対象who-is-affected"></a>

### 影響対象

- compileSdkVersion 35 以下のアプリ
- compileSdkVersion 36 へまだ更新できないアプリ
- nested Intent forwarding を持つアプリ
- Intent router / dispatcher Activity を持つアプリ
- auth callback / deep link / SSO / payment flow を中継するアプリ
- URI grant / ClipData を伴う Intent を forwarding するアプリ
- reflection fallback を検討しているアプリ
- security review なしに opt-out すると危険なアプリ

## 検証と未確認

- 当初調査では、API 35 SDKの実物とAndroid 15端末でのreflection・直接呼出しの利用可否は別途確認としている。Activity以外の経路やビルド最適化を含め、回避策の成功を一律に保証しない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/all/security/improved-security-against-intent-redirection-attacks-targeting-before-16.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/all/security/improved-security-against-intent-redirection-attacks-targeting-before-16.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/all/security/improved-security-against-intent-redirection-attacks-targeting-before-16.md#要約の補足記録)を参照する。

<a id="human-decision-placeholder"></a>

### 所有者の判断

最終優先度:
- TBD by human

最終 severity（Final Severity）:
- TBD by human

顧客説明優先度:
- TBD by human

reflection fallback 許可方針（Reflection fallback approval policy）:
- TBD by human

リリース判定（Release readiness decision）:
- TBD by human
