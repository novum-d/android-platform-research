# アプリごとのKeystore利用上限：要約

## 結論

Android 17のKeystore鍵数上限を、keystore2の作成・import経路まで確認した。非systemでtargetSdkVersion 37以上はUID当たり50,000鍵、その他とsystem appは200,000鍵で新規作成が拒否される。返却される公開エラーはtarget37以上でERROR_TOO_MANY_KEYS、旧targetではERROR_INCORRECT_USAGEとなる。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: High

## 必要な対応

- 無制限の鍵生成を避け、再利用・rotation・削除と例外処理を確認する。

## 対象条件

- Android17のKeystore Domain::APPで鍵を作成・importする。
- 50,000鍵は非systemかつtargetSdkVersion>=37。system appはtargetに関係なく200,000鍵。
- shared UIDはUID内の最低targetとsystem appの有無を使う。鍵数の読取り失敗はfail-open、PackageManager情報取得失敗はdefault側へ進む。

KeystoreSecurityLevel.check_key_countsのAPP domain・UID単位。非systemかつtarget>=37は50,000、他は200,000。shared UIDは最低targetとany-systemを評価。取得失敗時の例外経路は条件を参照する。

## 検証と未確認

- 50,000/200,000鍵の実作成、例外・ストレージ・競合時の実機検証は未実施。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/all/security/per-app-keystore-limits.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Per-app keystore limits](https://developer.android.com/about/versions/17/behavior-changes-all#per-app-keystore-limits)
- 主レポート: [アプリごとのKeystore利用上限](../../../behavior-changes/all/security/per-app-keystore-limits.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-16.0.0_r4` → `android-17.0.0_r2` を比較した。以前未確認だったkeystore2本体を追加し、数値上限・system判定・target条件・response codeから公開エラーへの対応を確認した。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
