<a id="static-final-field-が変更不可に---1ページ要約"></a>

# static finalフィールドの変更禁止 - 1ページ要約

## 結論

Android 17 では、Android 17 以上で動作し targetSdkVersion 37 以上のアプリが static final field を実行時に変更できなくなる。影響は reflection または JNI で static final field を書き換えるコードに集中する。ART の `ArtField::IsUnmodifiable()` と reflection / JNI write path で gate を確認した。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High

## 必要な対応

- 必須対応: static final field の runtime write を棚卸しする。
- 対応候補: mutable config、dependency injection、server-side config など、static final field 書き換えに依存しない設計へ移行する。
- 不要: static final field を読み取るだけで変更せず、関連 SDK も runtime write していないことを確認できる場合は、互換性対応は限定的。

## 対象条件

### 適用条件

- 主分類: TARGET_SDK_37_CONDITIONAL
- OS アップデート / 全アプリ: 非該当。ART gate は targetSdkVersion / runtime SDK version 条件を持つ。
- targetSdkVersion 37 以上: 該当。static final field write が拒否される。
- その他の必須条件: static final field を reflection または JNI で変更しようとする場合。
- Compat Change ID: 見つからない。ART runtime の target SDK gate で制御。
- Compat既定状態: N/A
- 信頼度: High

### 顧客影響

- reflection による static final field write は `IllegalAccessException` になる。
- JNI `SetStatic*Field()` による static final field write は modifiability check で拒否される。

### 影響対象

- 対象アプリ: targetSdkVersion 37 への更新を予定している Android アプリ。
- 対象機能: 古いアプリ / SDK の reflection による private API / SDK 内部値 / feature flag 差し替え、hot patch、mocking、hooking、diagnostics、native instrumentation。
- 対象条件: 自社コードまたは SDK が reflection / JNI で static final field を変更している場合。

## 検証と未確認

- 2026-08-22の再検証では、実機観測を新規実施していない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/core-functionality/static-final-fields.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/core-functionality/static-final-fields.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/core-functionality/static-final-fields.md#要約の補足記録)を参照する。

<a id="人間の判断欄"></a>

### 所有者の判断

最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断
