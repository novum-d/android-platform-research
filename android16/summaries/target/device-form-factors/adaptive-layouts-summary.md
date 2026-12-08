<a id="adaptive-layouts---1ページ要約one-page-summary"></a>

# 大画面に適応するレイアウト - 1ページ要約

## 結論

Android 16 では、targetSdkVersion 36 以上のアプリが large screen（`sw >= 600dp`）で実行される場合、orientation、resizability、aspect ratio の制約が既定で無視される。
固定 orientation、`resizeableActivity=false`、`minAspectRatio` / `maxAspectRatio`、pillarboxing を前提にした UI は、tablet、foldable、desktop windowing、split screen で崩れる可能性がある。

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- 信頼度: High

## 必要な対応

- 必須対応: targetSdkVersion 36化するアプリで、large screen上の固定方向 / サイズ変更不可 / aspect ratio / pillarboxingの前提がある場合。
- 対応候補: adaptive layout、state preservation、split screen、desktop windowing、foldable posture、visual regression の確認。
- 一時対応: Android 16 target では `PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY=true` を activity または application に指定できるが、恒久対応として扱わない。
- 不要に近い: large screen でも既に responsive に動作し、orientation / aspect ratio / non-resizable 制約に依存していないアプリ。
- 実装例: [Compose / Navigation 3によるAdaptive layouts対応例](../../../behavior-changes/implementation-examples/adaptive-layouts-implementation-examples.md)。対象アプリのarchitectureへ調整して組み込む移行例として使用する。

## 対象条件

<a id="適用条件applicability"></a>

### 適用条件

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- OS アップデート / 全アプリ（OS update / all apps）: No。Android 16 へ OS アップデートしただけで targetSdkVersion 35 以下の全アプリに既定適用されるとは判断しない。
- targetSdkVersion 36 以上: Yes。`UNIVERSAL_RESIZABLE_BY_DEFAULT` / 357141415 が targetSdkVersion 36 以上で default enabled。
- その他の必須条件（Other required conditions）: Android 16 以上、display `sw >= 600dp`、game ではない、temporary opt-out なし、user aspect ratio setting exception なし。
- Compat Change ID: `UNIVERSAL_RESIZABLE_BY_DEFAULT` / 357141415
- Compat既定状態: Android 16 / API level 36 以上を target するアプリで enabled。AOSP annotation は `@EnabledAfter(VANILLA_ICE_CREAM)`。
- 一時回避設定: `android.window.PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY=true` を application または activity property として指定。ただし公式文書と AOSP TODO は API 37 以降で使えなくなる予定を示す。

<a id="顧客影響customer-impact"></a>

### 顧客影響

- 要確認

理由:
- 影響は targetSdkVersion 36 化と large screen 条件が重なった場合に発生する。
- Android 16 へ OS アップデートしただけの targetSdkVersion 35 以下アプリとは分けて説明する必要がある。
- opt-out は一時的で、API 37 以降を見据えた adaptive layout 対応が必要。

<a id="影響対象who-is-affected"></a>

### 影響対象

- portrait / landscape 固定に依存するアプリ。
- `resizeableActivity=false` に依存するアプリ。
- `minAspectRatio` / `maxAspectRatio` に依存するアプリ。
- pillarboxing / compatibility mode に依存するアプリ。
- `setRequestedOrientation()` を runtime に呼ぶアプリ。
- `getRequestedOrientation()`の戻り値と、システムが実際に採用した画面の向きを混同しているアプリ。
- large screen / tablet / foldable / desktop windowing 対応が不十分なアプリ。
- Compose UI / View UI のどちらも対象。window bounds の問題なので UI toolkit だけでは回避できない。

## 検証と未確認

- 当初調査ではAndroid 15・targetSdkVersion 36をAndroid 16と同じ挙動とは結論していない。OEM設定・ユーザー設定による表示差と、API 37以降の適用除外無効化は、このAndroid 16の調査範囲と分けて扱う。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/device-form-factors/adaptive-layouts.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/device-form-factors/adaptive-layouts.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/device-form-factors/adaptive-layouts.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- 未判断

判断（Decision）:
- 未判断

所有者のメモ:
- 最終優先度、severity、release readiness、顧客 communication priority は repository owner が判断する。
