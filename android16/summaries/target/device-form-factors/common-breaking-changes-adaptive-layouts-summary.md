<a id="common-breaking-changes---1ページ要約one-page-summary"></a>

# Common breaking changes - 1ページ要約

## 結論

`Common breaking changes` は、Android 16 の adaptive layout behavior により、固定 orientation / fixed aspect ratio / non-resizable 前提の UI が large screen で崩れる可能性を説明する節である。
platform が直接 UI を壊すのではなく、orientation・resizability・aspect ratio constraints が無視されることで、アプリ側の小画面 portrait 前提、固定座標 animation、状態保存不足が露出する。

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- 信頼度: High

## 必要な対応

- 必須対応: targetSdkVersion 36化するアプリで、large screen上の固定方向 / 固定aspect ratio / state preservation不足がある場合。
- 対応候補: adaptive layout、state preservation、split screen、desktop windowing、foldable posture、rotation、visual regression の確認。
- 一時対応: Android 16 target では `PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY=true` を activity または application に指定できるが、恒久対応として扱わない。
- 不要に近い: large screen でも既に responsive に動作し、rotation / resize / recreation で状態を保持できるアプリ。

## 対象条件

<a id="適用条件applicability"></a>

### 適用条件

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- OS アップデート / 全アプリ（OS update / all apps）: No。Android 16 へ OS アップデートしただけで targetSdkVersion 35 以下の全アプリに既定適用されるとは判断しない。
- targetSdkVersion 36 以上: Yes。上位 behavior の `UNIVERSAL_RESIZABLE_BY_DEFAULT` / 357141415 が targetSdkVersion 36 以上で default enabled。
- その他の必須条件（Other required conditions）: Android 16 以上、display `sw >= 600dp`、game ではない、temporary opt-out なし、user aspect ratio setting exception なし。
- Compat Change ID: `UNIVERSAL_RESIZABLE_BY_DEFAULT` / 357141415
- Compat既定状態: Android 16 / API level 36 以上を target するアプリで enabled。
- 一時回避設定: `android.window.PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY=true` を application または activity property として指定。ただし公式文書と AOSP TODO は API 37 以降で使えなくなる予定を示す。

<a id="顧客影響customer-impact"></a>

### 顧客影響

- 要確認

理由:
- targetSdkVersion 36 化、Android 16、`sw >= 600dp`、非 game、opt-out なし、user exception なしが重なった場合に発生する。
- fixed layout / fixed aspect ratio / off-screen animation / state preservation 不足の有無で影響度が変わる。
- opt-out は一時的で、API 37 以降を見据えた adaptive layout 対応が必要。

<a id="影響対象who-is-affected"></a>

### 影響対象

- small layout locked in portrait orientation 前提のアプリ。
- portrait / landscape 固定に依存するアプリ。
- fixed aspect ratio 前提の UI を持つアプリ。
- `resizeableActivity=false`、`minAspectRatio`、`maxAspectRatio`、pillarboxing に依存するアプリ。
- off-screen animation / fixed-position component を持つアプリ。
- Activity recreation 時の state preservation が不十分なアプリ。
- configuration change / bounds change を十分に扱っていないアプリ。
- `setRequestedOrientation()` / `getRequestedOrientation()` に依存するアプリ。
- large screen / tablet / foldable / desktop windowing 対応が不十分なアプリ。
- Compose UI / View UI のどちらも対象。window bounds と lifecycle の問題なので UI toolkit だけでは回避できない。

## 検証と未確認

- 画面再生成や状態消失の影響は、configChanges・UI構成・状態管理の実装に依存する。原調査の影響予測はOEM設定やユーザー設定の差を含むため、特定アプリでの発生確認と同一視しない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/device-form-factors/common-breaking-changes-adaptive-layouts.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/device-form-factors/common-breaking-changes-adaptive-layouts.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/device-form-factors/common-breaking-changes-adaptive-layouts.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- 未判断

判断（Decision）:
- 未判断

所有者のメモ:
- 最終優先度、severity、release readiness、顧客 communication priority は repository owner が判断する。
