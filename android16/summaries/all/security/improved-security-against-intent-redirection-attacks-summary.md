<a id="improved-security-against-intent-redirection-attacks---1ページ要約one-page-summary"></a>

<a id="improved-security-against-intent-redirection-attacks---1ページ要約"></a>

# Intentリダイレクト攻撃からの保護強化 - 1ページ要約

## 結論

Android 16 は、攻撃者が制御する top-level Intent の extras / ClipData 内にある nested Intent を、被害アプリが自分の context で Activity launch する Intent redirection attack に対して既定の hardening を提供する。

AOSP では nested Intent creator token、missing / invalid token flag、creator UID/package に基づく Activity launch permission / URI grant 再検証、`removeLaunchSecurityProtection()` opt-out API を確認した。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: Medium

## 必要な対応

- 必須対応: untrusted nested Intent をそのまま launch している箇所は修正候補。
- 対応候補: component / package / action / data / categories / flags / ClipData / URI grants を allowlist validation する。`IntentSanitizer` または同等の sanitizer を検討する。
- 非推奨: 互換性問題を広く `removeLaunchSecurityProtection()` で回避すること。必要な場合も first-party / allowlisted flow に限定する。

## 対象条件

<a id="適用条件applicability"></a>

### 適用条件

- 主分類: `OS_UPDATE_ALL_APPS`
- OS アップデート / 全アプリ（OS update / all apps）: Yes。Android 16 all apps ページ掲載で、AOSP confirmed path に targetSdkVersion 36 gate は見つからない。
- targetSdkVersion 36 以上: No。targetSdkVersion 36 は適用条件ではない。
- その他の必須条件（Other required conditions）: untrusted / external input 由来の top-level Intent から extras / ClipData 内の nested Intent を取り出し、Activity launch する flow。
- Compat Change ID: `29623414` (`ENABLE_PREVENT_INTENT_REDIRECT_TAKE_ACTION`)
- Compat既定状態: AOSP annotation は `@ChangeId` / `@Overridable`。公式 compat framework 一覧では未確認。

<a id="顧客影響customer-impact"></a>

### 顧客影響

- 影響あり: nested Intent forwarding / router / dispatcher pattern を持つアプリ。
- 影響軽微: 通常の explicit / implicit Intent launch だけのアプリ。
- 要確認: service / bind / broadcast で nested Intent forwarding を使うアプリ。今回 confirmed enforcement は Activity launch path。

<a id="影響対象who-is-affected"></a>

### 影響対象

- deep link router / navigation router
- OAuth / SSO / authentication redirect handler
- notification click / workflow router
- share target / file open / document handoff
- nested Intent extras を受け取って launch するアプリ
- private / non-exported component を内部 Intent で起動するアプリ
- URI permission grant / ClipData を伴う Intent forwarding
- plugin framework / mini app / SDK dispatcher / cross-app workflow
- SDK / library が nested Intent forwarding を内部利用するアプリ

## 検証と未確認

- 当初調査ではservice・bind・broadcast経路の制約をActivityStarterと同等には確認できていない。Android 15製品ビルドの既定フラグとAPI公開状態も、タグに準備コードがあるだけでは確定できない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/all/security/improved-security-against-intent-redirection-attacks.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/all/security/improved-security-against-intent-redirection-attacks.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/all/security/improved-security-against-intent-redirection-attacks.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- Critical / High / Medium / Low

判断（Decision）:
- Explain / Monitor / Ignore / Further investigation required

顧客説明優先度:
- TBD by human

リリース判定（Release readiness decision）:
- TBD by human
