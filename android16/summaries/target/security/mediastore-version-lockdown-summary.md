<a id="mediastore-version-lockdown---one-page-summary"></a>

<a id="mediastoreのバージョン固定---one-page-summary"></a>

# MediaStoreのバージョン固定 - 1ページ要約

## 結論

Android 16 / targetSdkVersion 36 以上では、`MediaStore#getVersion()` の戻り値がアプリごとに unique になる。AOSP では `LOCKDOWN_MEDIASTORE_VERSION` (`343977174`) が `@EnabledSince(targetSdkVersion = BAKLAVA)` として定義され、MediaProvider が `versionLockdown()` と compat change を確認したうえで `dbUuid + calling uid` の hash を返す。

この変更は `MediaStore#getVersion()` の戻り値から database version や UUID のような identifying properties を直接読み取れないようにし、fingerprinting / cross-app correlation 的な利用を抑止するためのもの。

- 信頼度: High

## 必要な対応

- `MediaStore#getVersion()` の戻り値を opaque string として扱う。
- format parsing、cross-app comparison、device identifier 的な利用を削除する。
- cache invalidation では same app 内の equality comparison に限定する。
- media item 単位の差分検出には generation API の利用を検討する。
- targetSdkVersion 36 化の検証では、Android 16 端末で異なるアプリから同じ volume の `getVersion()` を呼び、値が一致しないことを確認する。

## 対象条件

<a id="applicability"></a>

### 適用条件

- 適用分類: `TARGET_SDK_36_CONDITIONAL`
- 適用される条件:
  - Android 16 以上の MediaProvider behavior が使われる
  - app targets Android 16 / API level 36 以上
  - app calls `MediaStore#getVersion(Context)` or `MediaStore#getVersion(Context, String)`
  - MediaProvider `versionLockdown()` flag と compat change が enabled
- Does not primarily affect:
  - Android 16 / targetSdkVersion 35 apps, unless compat / module behavior is explicitly changed
  - apps that treat the value only as an opaque same-app cache invalidation token

<a id="customer-impact"></a>

### 顧客への影響

影響が大きいのは、`MediaStore#getVersion()` の戻り値を opaque token ではなく、識別子や parse 可能な format として扱っているアプリ。

要注意:

- `number:uuid` のような format を parse している
- 複数アプリ間で値を比較している
- 複数端末間で値を比較している
- media database / provider / build / storage 状態を推測している
- analytics / SDK が fingerprinting input として使っている

自アプリ内 cache invalidation で「前回保存値と今回値が等しいか」だけを見ている場合は、多くのケースで継続可能。ただし app reinstall、work profile、volume unavailable、media database reset の扱いは実機で確認する。

## 検証と未確認

- アプリ更新・再インストール、仕事用プロファイル、ユーザーやvolumeの違いによるトークン変化は、原調査では実装からの推論を含む。端末上での実測結果と区別する。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/security/mediastore-version-lockdown.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/security/mediastore-version-lockdown.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/security/mediastore-version-lockdown.md#要約の補足記録)を参照する。

<a id="human-decision-placeholder"></a>

### 所有者の判断

- 最終優先度: TBD by human
- Final severity: TBD by human
- Release readiness impact: TBD by human
- 顧客説明の優先度: TBD by human
- Owner decision / next action: TBD by human
