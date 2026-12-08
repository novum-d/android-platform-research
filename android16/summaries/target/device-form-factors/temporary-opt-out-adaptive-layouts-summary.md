<a id="temporary-opt-out---1ページ要約one-page-summary"></a>

<a id="temporary-opt-out---1ページ要約"></a>

# 大画面対応の一時的な適用除外 - 1ページ要約

## 結論

`Temporary opt-out` は、Android 16 adaptive layouts の base behavior を一時的に抑止する manifest property mechanism である。
`PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY=true` を `<application>` に置くと全 activity、`<activity>` に置くと該当 activity が opt-out される。
AOSP では `AppCompatResizeOverrides` が application-level property を先に読み、true でなければ activity-level property を読む。true の場合、`ActivityRecord#isUniversalResizeable()` が false になり、base behavior から外れる。

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- 信頼度: High

## 必要な対応

- 必須対応: targetSdkVersion 36 化する large screen 対応対象アプリで、base behavior により UI が崩れる場合。
- 推奨: application-level opt-out より先に activity-level opt-out で最小範囲に限定できるか検討する。
- 要確認: property false / 未指定では opt-out されない。
- 要確認: manifest merge 後の final manifest に property が期待通り入っているか確認する。
- 恒久対応: API 37 以降に向け、adaptive layout、window metrics、multi-window / desktop windowing、state preservation に対応する。

## 対象条件

<a id="適用条件applicability"></a>

### 適用条件

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- OS アップデート / 全アプリ（OS update / all apps）: No。Android 16 へ OS アップデートしただけで targetSdkVersion 35 以下の全アプリに既定適用されるとは判断しない。
- targetSdkVersion 36 以上: Yes。`UNIVERSAL_RESIZABLE_BY_DEFAULT` / 357141415 が targetSdkVersion 36 以上で default enabled。
- その他の必須条件（Other required conditions）: Android 16 以上、display `sw >= 600dp`、game ではない、user aspect ratio setting exception なし。
- 一時回避設定: `android.window.PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY=true` を application または activity property として指定。
- Compat Change ID: `UNIVERSAL_RESIZABLE_BY_DEFAULT` / 357141415
- Compat既定状態: Android 16 / API level 36 以上を target するアプリで enabled。
- Future scope: 公式文書は API level 37 target では opt-out が適用されないと説明。AOSP に SDK 37 removal TODO がある。

<a id="顧客影響customer-impact"></a>

### 顧客影響

- 要確認

理由:
- opt-out は Android 16 / targetSdkVersion 36 / large screen で base behavior が問題になる場合の一時策。
- application-level opt-out は全 activity に効くため、対応済み activity まで previous behavior に戻す可能性がある。
- API 37 以降は使えない前提で、adaptive layout 対応が必要。

<a id="影響対象who-is-affected"></a>

### 影響対象

- temporary opt-out を検討しているアプリ。
- Application-level opt-out を指定するアプリ。
- Activity-level opt-out を指定するアプリ。
- mixed opt-out strategy を使うアプリ。
- portrait / landscape 固定に依存するアプリ。
- `resizeableActivity=false` に依存するアプリ。
- `minAspectRatio` / `maxAspectRatio` に依存するアプリ。
- pillarboxing / compatibility mode に依存するアプリ。
- large screen / tablet / foldable / desktop windowing 対応が未完了のアプリ。
- games。
- Compose UI / View UI のどちらも対象。

## 検証と未確認

- 一時的な適用除外で従来の互換表示側へ戻しても、端末設定やユーザー設定によって見え方は変わり得る。API 37以降への恒久策ではなく、Android 16の調査時点の回避方法として扱う。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/device-form-factors/temporary-opt-out-adaptive-layouts.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/device-form-factors/temporary-opt-out-adaptive-layouts.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/device-form-factors/temporary-opt-out-adaptive-layouts.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- 未判断

判断（Decision）:
- 未判断

所有者のメモ:
- 最終優先度、severity、release readiness、顧客 communication priority は repository owner が判断する。
