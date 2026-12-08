<a id="gpu-syscall-filtering-faq-summary"></a>

<a id="gpuシステムコールの制限-faq-summary"></a>

# GPUシステムコールの制限 - FAQ - 1ページ要約

## 結論

GPU syscall filtering FAQ は、targetSdkVersion 36 で有効になる API behavior change ではなく、Pixel Mali production build と OEM opt-in device に関係する platform-level SELinux / IOCTL policy hardening として扱うのが妥当である。

現在の公式 `#faq` は、依頼文の診断系 FAQ とは異なり、OEM opt-in、AOSP release default、SoC / OEM の IOCTL list 更新責任、Pixel 6-9 適用、performance、userspace / kernel driver との同期を説明している。SELinux denial、supported graphics APIs、AGI / Streamline、bug filing path は親セクション / Testing 側の記述として確認した。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: Medium

## 必要な対応

- `/dev/mali0` を直接 open / ioctl している native code / SDK / middleware を確認する。

- Pixel 6-9 / Android 16 production build で `avc: denied { ioctl }` を確認する。

- denial の `ioctlcmd`, `scontext`, `tcontext`, `tclass`, package name を記録する。

追加の対応は[主レポートの補足記録](../../../behavior-changes/target/security/gpu-syscall-filtering-faq.md#要約の補足記録)を参照する。

## 対象条件

<a id="applicability-classification"></a>

### 適用条件分類

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: Medium

理由:

- 公式文書は targetSdkVersion gate ではなく Pixel Mali / production build / platform-level policy / OEM opt-in を述べている。
- Android 16 `system/sepolicy` には `set_xperm_filter(...)` があり、IOCTL command category ごとの allow / neverallow を表現できる。
- compat framework Change ID は確認できず、targetSdkVersion 36 gate も確認できなかった。

## 検証と未確認

- 具体的なMaliベンダーポリシーとArmのIOCTL分類資料、実機の拒否結果までは確認されていない。公式説明とSELinuxマクロからの推定を、個別端末での適用確認やアプリ障害の証明としない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/security/gpu-syscall-filtering-faq.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/security/gpu-syscall-filtering-faq.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/security/gpu-syscall-filtering-faq.md#要約の補足記録)を参照する。

<a id="human-decision-placeholder"></a>

### 所有者の判断

- 所有者の判断: 未判断
- 優先度: 未判断
- 深刻度: 未判断
- リリース可否: 未判断
- 顧客説明の優先度: 未判断
