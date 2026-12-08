# アプリが所有する写真：要約

## 結論

selected media権限でapp-owned写真が事前選択され、ユーザーが外すとアプリのアクセスが取り消される。 機能追加。r36にないFilesOwnershipUtilsとowner消去経路をr4で追加し、selected媒体のユーザー取り消しをapp-owned特権より優先する。

- 主分類: TARGET_SDK_36_CONDITIONAL
- 信頼度: High

## 必要な対応

- App-owned media へのアクセスを「常に可能」と仮定しない。
- Limited selected media access の permission flow で、app-owned item がユーザーに deselect され得る前提で query / open / thumbnail / metadata access を実装する。
- `READ_MEDIA_IMAGES` / `READ_MEDIA_VIDEO` の full grant、`READ_MEDIA_VISUAL_USER_SELECTED` の limited grant、URI grant を分けて扱う。

## 対象条件

- Android16以降/target36以上、写真動画権限要求時にselected mediaを選択。 310703690=ENABLE_OWNED_PHOTOSは@EnabledAfter(VANILLA_ICE_CREAM)。BAKLAVA以上+revokeAccessOwnedPhotos flag+selected-media操作。

310703690=ENABLE_OWNED_PHOTOSは@EnabledAfter(VANILLA_ICE_CREAM)。BAKLAVA以上+revokeAccessOwnedPhotos flag+selected-media操作。

## 検証と未確認

- 当初調査ではPermissionControllerから選択画面を起動する全呼出し経路までは追跡していない。クラウドメディア、仕事用プロファイル、複製アプリ等の結果はローカルMediaProviderの根拠だけで断定しない。
- Photo picker UIの実選択/解除、cloud provider/所有者DB・アプリ固有IOException/SecurityExceptionは未実行。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/target/privacy/app-owned-photos.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [App-owned photos](https://developer.android.com/about/versions/16/behavior-changes-16#owned-photos)
- 主レポート: [アプリが所有する写真](../../../behavior-changes/target/privacy/app-owned-photos.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。機能追加。r36にないFilesOwnershipUtilsとowner消去経路をr4で追加し、selected媒体のユーザー取り消しをapp-owned特権より優先する。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
