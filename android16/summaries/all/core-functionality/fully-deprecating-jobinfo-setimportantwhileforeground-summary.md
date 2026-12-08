# JobInfo#setImportantWhileForegroundの全面的な非推奨化 調査レポート：要約

## 結論

setImportantWhileForeground呼出しは無視され、isImportantWhileForegroundはfalseを返す。 実効処理削除。r36のignoreImportantWhileForeground flag依存API/controller経路を、r4の無条件no-op/falseと比較した。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: High

## 必要な対応

- `setImportantWhileForeground(` と `isImportantWhileForeground(` の利用箇所をコード検索する。
- SDK / library dependency も含めて deprecated API の内部利用有無を確認する。
- API 呼び出しが見つかった場合、その job が何を期待していたかを分類する。

## 対象条件

- Android16上で当該APIを利用。target36専用とは書かれていない。 targetSdkVersion gateもAPIのflag分岐もなく、APIを利用するtarget35/36の双方で同じ。

targetSdkVersion gateもAPIのflag分岐もなく、APIを利用するtarget35/36の双方で同じ。

## 検証と未確認

- 当初調査では、WorkManager内部の呼出し有無は依存バージョン別の追加確認、Android 15製品ビルドのフラグ状態は端末依存としている。保存済みジョブに旧フラグが残る場合の挙動も、実機確認候補として記録されている。
- 保存済みjobの旧flagやWorkManager/外部SDKの内部呼出しは実機・依存バージョン別に未確認。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/all/core-functionality/fully-deprecating-jobinfo-setimportantwhileforeground.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Fully deprecating JobInfo#setImportantWhileForeground](https://developer.android.com/about/versions/16/behavior-changes-all#jobinfo-setimportantwhileforeground)
- 主レポート: [JobInfo#setImportantWhileForegroundの全面的な非推奨化 調査レポート](../../../behavior-changes/all/core-functionality/fully-deprecating-jobinfo-setimportantwhileforeground.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。実効処理削除。r36のignoreImportantWhileForeground flag依存API/controller経路を、r4の無条件no-op/falseと比較した。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
