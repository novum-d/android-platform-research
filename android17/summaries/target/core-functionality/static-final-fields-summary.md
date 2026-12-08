# static finalフィールドの変更禁止：要約

## 結論

Android17/target37以上で、初期化済みstatic final fieldのreflection/JNI書換えが制限される。reflectionはIllegalAccessException、JNIはfatalとなり、System.setIn/out/err等の正式APIとdebug/redefinitionの例外を区別する。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High

## 必要な対応

- reflection/JNIでstatic finalを書き換える自社コード・SDK・テストhookを削除する。

## 対象条件

- Android17以上かつtargetSdkVersion37以上。ARTはtarget/sdkがSdkVersion::kB(36)以下なら従来動作を保持する。
- static final書換え、型別早期保護、write-protected fieldの特別処理、debugger例外。

ArtField::IsUnmodifiable/GetTargetSdkVersion/GetSdkVersion、SdkVersion::kB以下の互換保持。Compat IDなし。

## 検証と未確認

- 実機crash観測未実施。JNI debug/redefinitionは一般アプリ回避策にしない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/target/core-functionality/static-final-fields.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Static final fields are now unmodifiable](https://developer.android.com/about/versions/17/behavior-changes-17#static-final-fields)
- 主レポート: [static finalフィールドの変更禁止](../../../behavior-changes/target/core-functionality/static-final-fields.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-16.0.0_r4` → `android-17.0.0_r2` を比較した。declaring_classの受け渡し方式変更等のART内部改修はあるが、target<=B保持、OS<=B保持、static最終判定、reflection/JNI失敗条件は維持。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
