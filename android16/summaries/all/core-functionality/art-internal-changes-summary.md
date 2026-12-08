# ART内部の変更 調査レポート：要約

## 結論

ART内部構造依存はAndroid16だけでなくARTのGoogle Play system updateを受ける旧OSでも壊れ得る。 ART内部定義・APEX構成が更新。hiddenapiの内部bit/precedenceなどを再比較したが、個別app/SDKの破損とは同一視しない。

- 主分類: MAINLINE_OR_PLAY_SYSTEM_UPDATE
- 信頼度: High

## 必要な対応

- app code と third-party dependencies に hidden API / non-SDK / ART internal usage がないか棚卸しする。
- known issues に掲載された HiddenApiBypass / FlyCore before `v2025.0224.1629` を含まないか確認する。
- runtime hooking / hotfix / instrumentation / profiling / monitoring / anti-tamper SDK は Android 16 と updated ART module device で個別に検証する。

## 対象条件

- Android12以上のARTモジュール更新を含む。プラットフォーム版だけで適用可否を決めない。 updatable ART APEX/moduleの配信状態。Android16 OS/target36単独では適用を決めず、対応過去OSのmodule更新も区別。

updatable ART APEX/moduleの配信状態。Android16 OS/target36単独では適用を決めず、対応過去OSのmodule更新も区別。

## 検証と未確認

- ARTの実配信バージョンは端末・配信経路・Google Playシステム更新の状態に依存し、AOSPタグだけでは確定できない。個別ライブラリの影響もバージョンと利用経路ごとの確認が必要である。
- 顧客SDKのhook/reflection/JNI内部依存の実装と製品ART module・パフォーマンスは未測定。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/all/core-functionality/art-internal-changes.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [ART internal changes](https://developer.android.com/about/versions/16/behavior-changes-all#art-changes)
- 主レポート: [ART内部の変更 調査レポート](../../../behavior-changes/all/core-functionality/art-internal-changes.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。ART内部定義・APEX構成が更新。hiddenapiの内部bit/precedenceなどを再比較したが、個別app/SDKの破損とは同一視しない。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
