<a id="elegant-font-apis-deprecated-and-disabled---1ページ要約one-page-summary"></a>

<a id="elegant-font-api-deprecated-and-disabled---1ページ要約"></a>

# Elegant font APIの非推奨化と無効化 - 1ページ要約

## 結論

Android 16 target のアプリでは、`elegantTextHeight=false` による compact font / compact metrics への opt-out が無視される。
影響は targetSdkVersion 36 化と、該当 API / attribute または対象言語 UI への依存が重なった場合に発生する。

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- 信頼度: Medium

## 必要な対応

- 必須対応: false override に依存する箇所があり、targetSdkVersion 36 へ上げる場合は layout 調整が必要。
- 対応候補: 対象言語で visual regression を実施し、固定高さ container / padding / line spacing を見直す。
- 不要: `elegantTextHeight` を使っておらず、対象言語の表示にも厳密な寸法依存がない場合。

## 対象条件

<a id="適用条件applicability"></a>

### 適用条件

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- OS アップデート / 全アプリ（OS update / all apps）: No。Android 16 へ OS アップデートしただけで targetSdkVersion 35 以下の false override が無効化される根拠は確認していない。
- targetSdkVersion 36 以上: Yes。`DEPRECATE_UI_FONT_ENFORCE` が targetSdkVersion 36 以上で default enabled。
- その他の必須条件（Other required conditions）: `elegantTextHeight=false`、`TextView#setElegantTextHeight(false)`、`Paint#setElegantTextHeight(false)` の利用、または対象言語の行高・クリッピング・固定高さ UI への依存。
- Compat Change ID: `DEPRECATE_UI_FONT` / 279646685、`DEPRECATE_UI_FONT_ENFORCE` / 349519475
- Compat既定状態: 279646685 は targetSdkVersion 35 以上、349519475 は targetSdkVersion 36 以上で default enabled。

<a id="顧客影響customer-impact"></a>

### 顧客影響

- 要確認

理由:
- 未指定アプリは targetSdkVersion 35 以降で既に default true のため、差分は限定的。
- false override に依存する UI では、Arabic、Lao、Myanmar、Tamil、Gujarati、Kannada、Malayalam、Odia、Telugu、Thai の表示で行高・baseline・クリッピングが変わる可能性がある。

<a id="影響対象who-is-affected"></a>

### 影響対象

- `android:elegantTextHeight="false"` を指定している TextView / TextAppearance。
- `TextView#setElegantTextHeight(false)` または `Paint#setElegantTextHeight(false)` を呼ぶコード。
- 対象言語の文字表示で固定高さ、baseline、line spacing、複数行 clipping を厳密に調整している UI。
- Compose-only UI は直接影響が小さいが、platform font metrics 依存がある箇所は確認対象。

## 検証と未確認

- Android 15にも同じ主要ゲートがあるため、targetSdkVersion 36アプリの実行可否と既定適用は端末・SDK条件の追加確認が必要である。Composeのみの画面を含む実表示の差は、原調査のplatform根拠だけで確定しない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/user-experience-and-system-ui/elegant-font-apis-deprecated-and-disabled.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/user-experience-and-system-ui/elegant-font-apis-deprecated-and-disabled.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/user-experience-and-system-ui/elegant-font-apis-deprecated-and-disabled.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- 未判断

判断（Decision）:
- 未判断

所有者のメモ:
- 最終優先度、severity、release readiness、顧客 communication priority は repository owner が判断する。
