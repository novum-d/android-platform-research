<a id="safer-native-dcl-c---1ページ要約"></a>

# ネイティブコードの動的読み込みの安全性強化（DCL-C） - 1ページ要約

## 結論

Android 17 では、targetSdkVersion 37 以上のアプリで、`System.load()` する native file が read-only として mark されていない場合に `UnsatisfiedLinkError` になる、と公式文書は説明している。

libcore の `Runtime.load0()` と `VMRuntime` で、writable native file の検出、compat ChangeId `463348571`、targetSdkVersion 37 gate、`UnsatisfiedLinkError` path を確認した。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High

## 必要な対応

- `System.load()` 前に、読み込む native file を read-only にしておく必要がある。
- dynamic native loading は code injection / tampering risk が高いため、可能な限り避けることが推奨される。

## 対象条件

### 適用条件

- 主分類: TARGET_SDK_37_CONDITIONAL
- OS アップデート / 全アプリ（OS update / all apps）: 非該当。AOSP gate は targetSdkVersion 37 以上で有効。
- targetSdkVersion 37 以上: 該当。writable な native file を `System.load()` すると `UnsatisfiedLinkError` になる。
- その他の必須条件（Other required conditions）: `System.load()` による dynamic native library loading、native file が read-only でないこと。
- Compat Change ID: `463348571` (`THROW_ERROR_FOR_WRITABLE_DCL`)
- Compat既定状態: `@EnabledSince(targetSdkVersion = VersionCodes.CINNAMON_BUN)`
- 信頼度: High

### 影響する実装

- 実行時に `.so` をダウンロード、生成、展開、更新して `System.load()` するアプリに影響する可能性がある。
- 画像・動画処理、codec、AI / ML delegate、ネットワーク処理、暗号処理などの native library をアプリ起動後に展開・更新して読み込むアプリ / SDK も確認対象。

## 検証と未確認

- 2026-08-22の再検証では、実機観測を新規実施していない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/security/safer-native-dcl-c.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/security/safer-native-dcl-c.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/security/safer-native-dcl-c.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断
