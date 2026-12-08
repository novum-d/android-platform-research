# Android 17 をターゲットにするアプリで必要になるローカルネットワーク権限 - 1ページ要約

## 結論

Android 17 では、targetSdkVersion 37 以上のアプリが LAN 上の device を discover / connect する場合、新しい `ACCESS_LOCAL_NETWORK` runtime permission または system-mediated picker が必要になる。AOSP `frameworks-base` では permission 定義、API surface、AppOps、permission policy、BPF permission map、MediaRouter の compat path まで確認できた。

信頼度は Medium。`frameworks-base` は permission infrastructure を裏付けるが、network traffic の実 enforcement と `RESTRICT_LOCAL_NETWORK` の定義本体は connectivity module 側の追加確認が必要。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: Medium

## 必要な対応

- 必須対応候補: local network access 箇所を棚卸しし、system picker path と runtime permission path のどちらを採用するか決める。system picker を使わない direct access は manifest とコードの permission 対応を実装する。
- 対応候補: Android 17 / targetSdkVersion 37 で permission 未許可、許可、取り消し後の動作をテストする。
- 不要な可能性: local network access を行わないアプリ、または system-mediated picker だけで要件を満たすアプリ。

## 対象条件

### 適用条件

- 主分類: TARGET_SDK_37_CONDITIONAL
- OS アップデート / 全アプリ（OS update / all apps）: 主条件ではない。旧 targetSdkVersion は compat / implicit grant の対象と考えられるが、connectivity module evidence が未確認。
- targetSdkVersion 37 以上: 該当。
- その他の必須条件（Other required conditions）: direct local network access、LAN device discovery / connection、`ACCESS_LOCAL_NETWORK` grant state、system picker 利用有無、`access_local_network_permission_enabled` flag。
- Compat Change ID: `365139289L`
- Compat既定状態: frameworks-base では未確認。`MediaRouter2ServiceImpl` はこの ID を connectivity module の `RESTRICT_LOCAL_NETWORK` として参照する。

### 顧客影響

- smart home、IoT、casting、mDNS / NSD、`.local` resolution、local endpoint socket、WebView local network access を使うアプリは targetSdkVersion 37 更新時に影響を受ける可能性が高い。
- system-mediated picker で要件を満たせる場合は、広い runtime permission request を避けられる。
- system picker でユーザー許可を取得しない direct / persistent access では、manifest への `ACCESS_LOCAL_NETWORK` 宣言、コード上の runtime permission request、denial / revocation handling が必要。

<a id="picker-と-runtime-permission-の違い"></a>

### システムの選択画面と実行時権限の違い

- system-mediated picker は、ユーザーが選択した device / service への接続をシステムが仲介する path。broad な `ACCESS_LOCAL_NETWORK` runtime permission prompt を避けられるが、LAN 全体への direct / persistent access を許可するものではない。
- `ACCESS_LOCAL_NETWORK` runtime permission は、direct / persistent / broad local network access が必要な場合の path。manifest に明示宣言し、runtime request して grant されれば、direct local network access が許可される想定。
- picker の許可は `ACCESS_LOCAL_NETWORK` request の前提条件ではない。両者は用途別の代替経路として扱う。
- `ACCESS_LOCAL_NETWORK` の formal な manifest `permissionGroup` は `android.permission-group.UNDEFINED` であり、`NEARBY_DEVICES` group に直接属するわけではない。ただし AOSP の permission policy / migration / default grant handling では nearby devices 系 permission set に含められる。
- 既に nearby devices 系 permission が許可済みの場合、`ACCESS_LOCAL_NETWORK` request 時の追加 prompt が省略される可能性がある。ただしこれは formal permission group 所属ではなく内部 permission set / state handling による可能性として扱い、アプリ実装としては grant / denied / revoked handling を明示的に持つ必要がある。

## 検証と未確認

- packet / socket制限と`RESTRICT_LOCAL_NETWORK`の定義・既定状態・targetSdkVersionゲートの本体はConnectivity module側の追加確認が必要。
- 2026-08-22の再検証では、実機観測を新規実施していない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/privacy/local-network-permission.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/privacy/local-network-permission.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/privacy/local-network-permission.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断
