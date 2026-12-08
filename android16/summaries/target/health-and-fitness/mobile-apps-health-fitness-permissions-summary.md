<a id="mobile-apps---1ページ要約one-page-summary"></a>

# Mobile apps - 1ページ要約

## 結論

`Mobile apps` は、Android 16 の health permission migration に伴う追加要件を扱う節である。
mobile app が `READ_HEART_RATE` などの granular health permissions へ移行する場合、Health Connect と同じく privacy policy / rationale activity を宣言する必要がある。
AOSP HealthFitness module は `ACTION_VIEW_PERMISSION_USAGE` + `CATEGORY_HEALTH_PERMISSIONS` の activity support を確認し、support がない場合に health permissions を revoke する経路を持つ。

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- 信頼度: High for mobile privacy policy / rationale activity requirement and revoke path.; Medium for Wear OS Health Services / ProtoLayout details.

## 必要な対応

- 必須対応: targetSdkVersion 36 化し、mobile app で granular health permission を明示 request する場合。
- manifest に `Intent.ACTION_VIEW_PERMISSION_USAGE` + `HealthConnectManager.CATEGORY_HEALTH_PERMISSIONS` に対応する activity を追加する。
- app update 後も activity が enabled / resolvable であることを確認する。
- `BODY_SENSORS` から granular permission への移行テストと、Health Connect permission UI のテストを分けて行う。

## 対象条件

<a id="適用条件applicability"></a>

### 適用条件

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- OS アップデート / 全アプリ（OS update / all apps）: No。Android 16 へ OS アップデートしただけで targetSdkVersion 35 以下の全アプリに同じ強制が既定適用されるとは判断しない。
- targetSdkVersion 36 以上: Yes。親項目の granular health permission migration が前提。
- 追加条件: mobile app、granular `android.permission.health.*` permissions の明示 request、privacy policy / rationale activity の有無。
- Compat Change ID: health permission / mobile rationale 専用の compat framework Change ID は見つからない。

<a id="顧客影響customer-impact"></a>

### 顧客影響

- 要確認

理由:
- permission 名を `BODY_SENSORS` から `READ_HEART_RATE` へ置き換えるだけでは不十分。
- mobile app では privacy policy / rationale activity が grant 維持の条件になる。
- activity が app update で消えた場合も revoke され得る。

<a id="影響対象who-is-affected"></a>

### 影響対象

- mobile app で `READ_HEART_RATE` を要求するアプリ。
- mobile app で `READ_HEALTH_DATA_IN_BACKGROUND` を要求するアプリ。
- mobile app でその他 `android.permission.health.*` granular permissions を要求するアプリ。
- `BODY_SENSORS` から granular permissions へ移行中のアプリ。
- privacy policy activity / rationale を未宣言の mobile app。
- Health Connect permission flow を使う mobile app。
- `Sensor.TYPE_HEART_RATE` / `FOREGROUND_SERVICE_TYPE_HEALTH` を使う mobile app。
- Wear OS Health Services を使う app。

## 検証と未確認

- モバイルアプリとWear OSの評価範囲・信頼度を混同しない。Activityの宣言だけでなく有効状態・解決可否、権限移行による付与と明示要求による付与の違いには、原調査の推定を含む。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/health-and-fitness/mobile-apps-health-fitness-permissions.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/health-and-fitness/mobile-apps-health-fitness-permissions.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/health-and-fitness/mobile-apps-health-fitness-permissions.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- 未判断

判断（Decision）:
- 未判断

所有者のメモ:
- 最終優先度、severity、release readiness、顧客 communication priority は repository owner が判断する。
