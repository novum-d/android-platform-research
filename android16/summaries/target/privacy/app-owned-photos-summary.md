<a id="app-owned-photos-summary"></a>

<a id="アプリが所有する写真-summary"></a>

# アプリが所有する写真 - 1ページ要約

## 結論

Android 16 / targetSdkVersion 36 以上では、photo/video permission prompt でユーザーが limited selected media access を選ぶ場合、app が所有する photos/videos が photo picker で pre-selected として扱われる。ユーザーがそれらを deselect すると、MediaProvider は grant を削除し、該当 media の `owner_package_name` を `NULL` にするため、app-owned media への owner package access は失われ得る。

Android 16 へ OS アップデートしただけの targetSdkVersion 35 app には、AOSP compat gate 上この変更は default では適用されない。Android 15 OS 上では該当 Android 16 実装を確認できない。

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- 信頼度: High

## 必要な対応

- App-created media へのアクセスを常に保証されたものとして扱わない。
- Limited access flow で app-owned photos/videos が deselect されるケースを query / openFile / thumbnail / metadata access でテストする。
- Full grant、limited selected grant、URI grant、owner package access を分けて実装・ログ化する。
- Deselect 後の missing media を permission revocation として扱い、説明・再選択・fallback を用意する。
- App update / reinstall / package name change 後の `OWNER_PACKAGE_NAME` 維持を確認する。

## 対象条件

<a id="applicability-classification"></a>

### 適用条件分類

- 主分類: `TARGET_SDK_36_CONDITIONAL`
- 信頼度: High

理由:

- 公式文書は Android 16 以上 + SDK 36 以上 + limited selected media access を条件としている。
- AOSP Android 16 r4 には `ENABLE_OWNED_PHOTOS = 310703690L` があり、`@EnabledAfter(targetSdkVersion = VANILLA_ICE_CREAM)`、つまり targetSdkVersion 36 以上で default enabled。
- `isOwnedPhotosEnabled()` は Android 16 OS gate、compat gate、`revoke_access_owned_photos` flag gate を持つ。
- Android 15 r36 には同名 feature / utility / flag を確認できない。

## 検証と未確認

- 当初調査ではPermissionControllerから選択画面を起動する全呼出し経路までは追跡していない。クラウドメディア、仕事用プロファイル、複製アプリ等の結果はローカルMediaProviderの根拠だけで断定しない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/privacy/app-owned-photos.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/privacy/app-owned-photos.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/privacy/app-owned-photos.md#要約の補足記録)を参照する。

<a id="human-decision-placeholder"></a>

### 所有者の判断

- 所有者の判断: 未判断
- 優先度: 未判断
- 深刻度: 未判断
- リリース可否: 未判断
- 顧客説明の優先度: 未判断
