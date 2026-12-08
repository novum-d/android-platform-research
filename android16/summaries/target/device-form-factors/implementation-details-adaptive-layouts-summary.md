<a id="implementation-details---1ページ要約one-page-summary"></a>

# Implementation details - 1ページ要約

## 結論

`Implementation details` は、Android 16 の adaptive layout behavior で無視される manifest attributes / runtime APIs を列挙する節である。
対象は `screenOrientation`、`resizeableActivity`、`minAspectRatio`、`maxAspectRatio`、`setRequestedOrientation()`、`getRequestedOrientation()`。
AOSPでは値自体はparsing / retentionされるが、Android 16 / targetSdkVersion 36 / `sw >= 600dp`条件下ではWindowManager policyにより最終的な制約として採用されなくなる。

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- 信頼度: High

## 必要な対応

- 必須対応: targetSdkVersion 36 化するアプリで、listed attributes / APIs を large screen 表示制御に使っている場合。
- 対応候補: actual window metrics / configuration に基づく adaptive layout、split screen、desktop windowing、visual regression の確認。
- 一時対応: Android 16 target では `PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY=true` を activity または application に指定できるが、恒久対応として扱わない。
- 不要に近い: large screen でも既に responsive に動作し、orientation / aspect ratio / non-resizable 制約に依存していないアプリ。

## 対象条件

<a id="適用条件applicability"></a>

### 適用条件

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- OS アップデート / 全アプリ（OS update / all apps）: No。Android 16 へ OS アップデートしただけで targetSdkVersion 35 以下の全アプリに既定適用されるとは判断しない。
- targetSdkVersion 36 以上: Yes。`UNIVERSAL_RESIZABLE_BY_DEFAULT` / 357141415 が targetSdkVersion 36 以上で default enabled。
- その他の必須条件（Other required conditions）: Android 16 以上、display `sw >= 600dp`、game ではない、temporary opt-out なし、user aspect ratio setting exception なし。
- Compat Change ID: `UNIVERSAL_RESIZABLE_BY_DEFAULT` / 357141415
- Compat既定状態: Android 16 / API level 36 以上を target するアプリで enabled。
- 一時回避設定: `android.window.PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY=true` を application または activity property として指定。ただし公式文書と AOSP TODO は API 37 以降で使えなくなる予定を示す。

<a id="顧客影響customer-impact"></a>

### 顧客影響

- 要確認

理由:
- targetSdkVersion 36 化、Android 16、`sw >= 600dp`、非 game、opt-out なし、user exception なしが重なった場合に発生する。
- 固定方向、サイズ変更不可、min/max aspect ratio、pillarboxingを前提とするUIでは、実際の画面表示が変わる。
- `getRequestedOrientation()`は、戻り値と、システムが実際に採用した画面の向き・アプリに割り当てられたウィンドウ領域を分けて確認する必要がある。

<a id="影響対象who-is-affected"></a>

### 影響対象

- `android:screenOrientation` に依存するアプリ。
- portrait / landscape / reverse / sensor / user orientation 固定に依存するアプリ。
- `Activity#setRequestedOrientation()` を runtime に呼ぶアプリ。
- `Activity#getRequestedOrientation()` の戻り値に依存するアプリ。
- `resizeableActivity=false` に依存するアプリ。
- `minAspectRatio` / `maxAspectRatio` に依存するアプリ。
- pillarboxing / compatibility mode に依存するアプリ。
- full-screen 前提の固定 orientation UI を持つアプリ。
- multi-window / split screen / desktop windowing 対応が不十分なアプリ。
- Compose UI / View UI のどちらも対象。

## 検証と未確認

- getRequestedOrientation()が「無視される」とする説明を、戻り値が常に書き換えられる意味へ読み替えない。原調査では戻り値・実際の向き・ウィンドウ領域を分け、端末とアプリの構成による差を確認する必要があるとしている。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/device-form-factors/implementation-details-adaptive-layouts.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/device-form-factors/implementation-details-adaptive-layouts.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/device-form-factors/implementation-details-adaptive-layouts.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- 未判断

判断（Decision）:
- 未判断

所有者のメモ:
- 最終優先度、severity、release readiness、顧客 communication priority は repository owner が判断する。
