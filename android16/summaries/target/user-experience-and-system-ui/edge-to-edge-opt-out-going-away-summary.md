<a id="edge-to-edge-opt-out-going-away---1ページ要約one-page-summary"></a>

<a id="edge-to-edge-opt-out-going-away---1ページ要約"></a>

# 画面端までの描画の適用除外を廃止 - 1ページ要約

## 結論

Android 16 では、targetSdkVersion 36 以上のアプリで `windowOptOutEdgeToEdgeEnforcement` による edge-to-edge opt-out が無効になる。
Android 15 端末では targetSdkVersion 36 でも opt-out は引き続き機能すると公式文書が説明しているため、OS 条件と targetSdkVersion 条件を分けて扱う。

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- 信頼度: High

## 必要な対応

- 必須対応: `windowOptOutEdgeToEdgeEnforcement` 利用箇所の棚卸しと Android 16 / targetSdkVersion 36 での UI 検証。
- 対応候補: Compose / Views の insets guidance に沿って edge-to-edge 対応を実装し、opt-out 属性を削除する。
- 不要: すでに edge-to-edge 対応済みで、opt-out 属性に依存していない画面。

## 対象条件

<a id="適用条件applicability"></a>

### 適用条件

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- OS アップデート / 全アプリ（OS update / all apps）: No。targetSdkVersion 35 以下のアプリに OS アップデートだけで適用される根拠は確認していない。
- targetSdkVersion 36 以上: Yes。AOSP の `DISABLE_OPT_OUT_EDGE_TO_EDGE` は `@EnabledSince(targetSdkVersion = Build.VERSION_CODES.BAKLAVA)`。
- その他の必須条件（Other required conditions）: Android 16 端末上で動作し、アプリが `R.attr.windowOptOutEdgeToEdgeEnforcement=true` に依存している場合に実質影響が出る。
- Compat Change ID: 377864165 / `DISABLE_OPT_OUT_EDGE_TO_EDGE`
- Compat既定状態: targetSdkVersion 36 以上で default enabled。公開 compat framework changes ページには該当 entry は見つからなかった。

<a id="顧客影響customer-impact"></a>

### 顧客影響

- 影響あり

<a id="影響対象who-is-affected"></a>

### 影響対象

- Android 15 の edge-to-edge 強制に対して `windowOptOutEdgeToEdgeEnforcement=true` で回避していたアプリ。
- targetSdkVersion 36 に更新し、Android 16 端末上で動作するアプリ。
- edge-to-edge / insets 対応が未完了の Activity / Window。

## 検証と未確認

- 当初調査では、互換性フラグで旧挙動へ戻せる可能性は推定にとどまり、公開互換性一覧にも掲載を確認できていない。顧客向けの確実な切戻し手段として案内しない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/user-experience-and-system-ui/edge-to-edge-opt-out-going-away.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/user-experience-and-system-ui/edge-to-edge-opt-out-going-away.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/user-experience-and-system-ui/edge-to-edge-opt-out-going-away.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- Critical / High / Medium / Low

判断（Decision）:
- Explain / Monitor / Ignore / Further investigation required
