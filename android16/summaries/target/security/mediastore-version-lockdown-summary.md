# MediaStoreのバージョン固定：要約

## 結論

MediaStoreのversion文字列はtarget36以上かつversionLockdownフラグが有効なら、DB UUIDと呼出UIDから生成するopaqueな値になる。r36にも同じ主要実装があるため、OSタグ差による新規hash処理の追加ではなく、公式の適用方針・compat既定状態・モジュール状態を分けて説明する。

- 主分類: TARGET_SDK_36_CONDITIONAL
- 信頼度: High

## 必要な対応

- `MediaStore#getVersion(...)` の戻り値を opaque string として扱い、format parsing を削除する。
- cross-app / cross-device correlation の input として使わない。
- 自アプリ cache invalidation では、保存済み token との equality comparison のみに留める。

## 対象条件

- Android16/target36以上、MediaStore version文字列利用。 343977174=LOCKDOWN_MEDIASTORE_VERSIONは@EnabledSince(BAKLAVA)、versionLockdown flagと呼出UID。target35は既定旧形式。

343977174=LOCKDOWN_MEDIASTORE_VERSIONは@EnabledSince(BAKLAVA)、versionLockdown flagと呼出UID。target35は既定旧形式。

## 検証と未確認

- アプリ更新・再インストール、仕事用プロファイル、ユーザーやvolumeの違いによるトークン変化は、原調査では実装からの推論を含む。端末上での実測結果と区別する。
- 戻り値をアプリ間比較/format parseする顧客実装は未調査。shared UIDでは同UIDで同値になり得るのでper-package固有保証とはしない。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/target/security/mediastore-version-lockdown.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [MediaStore version lockdown](https://developer.android.com/about/versions/16/behavior-changes-16#mediastore-lockdown)
- 主レポート: [MediaStoreのバージョン固定](../../../behavior-changes/target/security/mediastore-version-lockdown.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。指定したr36／r4の両タグに343977174とDB UUID＋UID hash／旧形式の分岐が存在する。target36以上のcompat既定状態とversionLockdownフラグが結果を分けるため、比較元が常に旧形式だったとする追加差分の説明は訂正する。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
