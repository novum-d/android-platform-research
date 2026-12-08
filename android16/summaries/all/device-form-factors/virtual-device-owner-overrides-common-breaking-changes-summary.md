<a id="common-breaking-changes-one-page-summary"></a>

# Common breaking changes 要約

## 結論

主分類:
- `OS_UPDATE_ALL_APPS`

ただし無条件の all apps impact ではない。Android 16 上で、trusted / privileged virtual device owner が管理する selected virtual device / trusted virtual display へ app が投影され、orientation / aspect ratio / resizability restrictions が無視される場合に影響し得る。

targetSdkVersion 36 化は本件の必要条件ではない。Android 16 / targetSdkVersion 35 と Android 16 / targetSdkVersion 36 のどちらも、virtual device owner projection 条件を満たす場合は同様に large screen UI impact を受け得る。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: Medium-High

## 必要な対応

- orientation / aspect / resizability restrictions を UI correctness の主要な防御策として扱わない。
- adaptive layouts、WindowMetrics、responsive resources、large screen QA を整備する。
- projection 環境を再現できない場合でも、large landscape / freeform / external display 相当の bounds で先に検証する。
- customer communication では OS update impact、targetSdkVersion impact、projection-only impact、local display non-impact を分離する。

## 対象条件

### 影響が出る条件

| 条件 | 判定 |
| --- | --- |
| Android 16 OS update | Conditional impact。projection 条件が必要。 |
| targetSdkVersion 36 | 必須ではない。 |
| local physical phone display | 原則として本件の影響外。 |
| virtual device owner projection | 主な影響条件。 |
| trusted / privileged owner | 必要。ordinary app は任意に同じ override を使えない。 |
| selected virtual display override enabled | 必要。 |
| large screen / external display | breakage が顕在化しやすい。 |
| small portrait phone UI assumption | high risk。 |
| adaptive layout 対応済み | lower risk。 |

### 影響対象

- companion app streaming / virtual device projection で利用されるアプリ。
- phone portrait 専用 UI のアプリ。
- 固定方向 / 固定aspect ratio / `resizeableActivity=false`に依存するアプリ。
- car display / Chromebook / PC / VR display で利用され得るアプリ。
- camera、media、map、game、productivity、form、document editing など window size / orientation / input modality に敏感なアプリ。
- custom `DisplayMetrics` / `WindowMetrics` assumptions を持つアプリ。

## 検証と未確認

- 関連APIとフラグはAndroid 15タグにも存在するため、タグ差分だけで完全な新規導入と断定しない。投影先ごとの有効化状態と画面・入力の挙動は、OEMや製品実装を分けて確認する必要がある。

- 関連APIとフラグはAndroid 15タグにも存在するため、タグ差分だけで完全な新規導入と断定しない。投影先ごとの有効化状態と画面・入力の挙動は、OEMや製品実装を分けて確認する必要がある。

<a id="evidence-gaps"></a>

### 不足している根拠

- `android-15.0.0_r36` にも関連 API / aconfig flag が存在するため、AOSP diff だけで導入時点は断定しない。
- Android 15 product build での feature enablement は device / product config / 実機確認が必要。
- car / Chromebook / PC / VR の具体挙動は OEM / product implementation と framework evidence を分ける必要がある。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/all/device-form-factors/virtual-device-owner-overrides-common-breaking-changes.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/all/device-form-factors/virtual-device-owner-overrides-common-breaking-changes.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/all/device-form-factors/virtual-device-owner-overrides-common-breaking-changes.md#要約の補足記録)を参照する。

<a id="human-decision-placeholder"></a>

### 所有者の判断

- 最終優先度:
- Final severity:
- 顧客説明の優先度:
- リリース可否:
- Required app-side migration:
- Required QA scope:
