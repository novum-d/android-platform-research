<a id="opt-out-of-intent-redirection-handling---1ページ要約one-page-summary"></a>

<a id="opt-out-of-intent-redirection-handling---1ページ要約"></a>

# Intentリダイレクト保護の適用除外 - 1ページ要約

## 結論

Android 16 は Intent redirection attack に対する launch security protection を既定で提供する。`Opt out of Intent redirection handling` は、その protection が正当な互換性 flow を妨げる場合に、対象 Intent object から protection を外すための例外 API を説明する subsection である。

AOSP では `Intent#removeLaunchSecurityProtection()` が `EXTENDED_FLAG_MISSING_CREATOR_OR_INVALID_TOKEN` を消し、creator token info を削除することを確認した。これは security protection を弱める操作なので、通常の推奨対応は opt-out ではなく nested Intent の allowlist validation である。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: Medium

## 必要な対応

- nested Intent forwarding 箇所を棚卸しする。
- allowlist validation または `IntentSanitizer` 相当の sanitizer を使う。
- URI grant flags / ClipData URI を必要最小限にする。
- `removeLaunchSecurityProtection()` は first-party / allowlisted flow に限定する。
- opt-out 使用箇所は threat model と code review を必須にする。

## 対象条件

<a id="適用条件applicability"></a>

### 適用条件

- 主分類: `OS_UPDATE_ALL_APPS`
- OS アップデート / 全アプリ（OS update / all apps）: Yes / Conditional。Android 16 default Intent redirection hardening の一部として扱う。
- targetSdkVersion 36 以上: No。targetSdkVersion 36 は opt-out API の runtime gate ではない。
- compileSdkVersion 36 以上: `Intent#removeLaunchSecurityProtection()` を直接呼べる。
- compileSdkVersion 35 以下: reflection fallback は公式文書上可能だが非推奨。
- その他の必須条件（Other required conditions）: nested / sub-level Intent launch に Android 16 hardening がかかり、アプリが対象 Intent object に明示的に opt-out を行う場合。

<a id="顧客影響customer-impact"></a>

### 顧客影響

影響を受けやすいのは、外部または SDK から受け取った Intent extras から nested Intent を取り出し、`startActivity()` などで launch するアプリである。互換性問題が出た場合でも、広く opt-out するのではなく、Intent の origin / component / package / action / data / flags / ClipData / URI grants を検証する必要がある。

## 検証と未確認

- Activity起動と同じ強制適用がservice・bind・broadcast経路にもあるとは確認できていない。Android 15製品上のAPI利用可否と、Intentの複製・転送を経た適用除外の挙動には追加確認が残る。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/all/security/improved-security-against-intent-redirection-attacks-opt-out.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/all/security/improved-security-against-intent-redirection-attacks-opt-out.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/all/security/improved-security-against-intent-redirection-attacks-opt-out.md#要約の補足記録)を参照する。

<a id="human-decision-placeholder"></a>

### 所有者の判断

最終優先度:
- TBD by human

最終 severity（Final Severity）:
- TBD by human

顧客説明優先度:
- TBD by human

opt-out 許可方針（Opt-out approval policy）:
- TBD by human

リリース判定（Release readiness decision）:
- TBD by human
