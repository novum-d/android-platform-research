<a id="companion-apps-no-longer-notified-of-discovery-timeouts---1ページ要約one-page-summary"></a>

<a id="companion-apps-no-longer-notified-of-discovery-timeouts---1ページ要約"></a>

# コンパニオンアプリへの探索タイムアウト通知の廃止 - 1ページ要約

## 結論

Android 16 では、Companion Device Manager の discovery timeout が app に `RESULT_DISCOVERY_TIMEOUT` として直接返らない。CDM の system UI が timeout message を表示し、ユーザーが閉じると app には `RESULT_USER_REJECTED` が返る。

AOSP では Android 15 の 20 秒 timeout direct result path が削除され、Android 16 で 20 秒 soft timeout / 5 分 hard timeout / timeout message UI に変更されている。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: High

## 必要な対応

- 必須対応: `RESULT_DISCOVERY_TIMEOUT` だけで timeout retry / UI を分岐している場合は Android 16 動作確認と修正候補。
- 対応候補: `RESULT_USER_REJECTED` を timeout dialog dismissal と user cancellation の両方を含み得る generic association failure として扱い、retry 導線を安全に出す。
- 不要: CDM pairing flow を使っていない場合。

## 対象条件

<a id="適用条件applicability"></a>

### 適用条件

- 主分類: `OS_UPDATE_ALL_APPS`
- OS アップデート / 全アプリ（OS update / all apps）: Yes / Conditional。Android 16 上で CDM association discovery flow を使う app に影響し得る。
- targetSdkVersion 36 以上: No。targetSdkVersion 36 は必要条件ではない。
- その他の必須条件（Other required conditions）: `CompanionDeviceManager#associate()` / `AssociationRequest` による companion device discovery flow を使い、discovery timeout / user cancellation / retry / analytics に依存すること。
- Compat Change ID: 見つからない。
- Compat既定状態: N/A

<a id="顧客影響customer-impact"></a>

### 顧客影響

- 影響あり: CDM pairing flow で `RESULT_DISCOVERY_TIMEOUT` を retry / UI / analytics / support log に使うアプリ。
- 影響軽微: CDM を使わないアプリ、または `RESULT_USER_REJECTED` を generic failure として graceful に扱えるアプリ。
- 要確認: app 独自 timeout UI と CDM system timeout message が重複しないか。

<a id="影響対象who-is-affected"></a>

### 影響対象

- `CompanionDeviceManager` / `AssociationRequest` を使うアプリ。
- wearable / earbuds / health device / IoT / camera / tracker / automotive accessory を CDM で pairing するアプリ。
- `RESULT_DISCOVERY_TIMEOUT` に依存するアプリ。
- `RESULT_USER_REJECTED` を純粋な user cancellation として扱うアプリ。
- pairing timeout / retry / fallback UI / onboarding analytics を持つアプリ。

## 検証と未確認

- 当初調査では、この挙動を直接確認するCTS・ユニットテストは検索範囲内で見つかっていない。システムUIの表示とアプリへの結果通知は、実機・エミュレーターで確認する候補として記録されている。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/all/security/companion-apps-no-longer-notified-of-discovery-timeouts.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/all/security/companion-apps-no-longer-notified-of-discovery-timeouts.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/all/security/companion-apps-no-longer-notified-of-discovery-timeouts.md#要約の補足記録)を参照する。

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
