# axiomtrust 回归锚

本文件记录信玺（公理信任根）的三条回归底线。每次改动核心算子后，除单元测试全绿外，须逐条确认以下回归场景不破。

## R1 玺不私铸：信任锚不可改写

**底线**：同玺重铸不同指纹必须抛 `AxiomTrustError` 现形，绝不静默覆盖；同玺同指纹幂等放行，账本不膨胀。
**背景**：信任锚是全链之根——根若可改写，全链信任形同虚设。
**回归校验**：`test_axiomtrust.TestAnchor.test_recast_with_different_digest_rejected / test_recast_same_digest_idempotent`；`axiomtrust_cli.py self` 断言2。

## R2 无源之信不予授出

**底线**：`endorse` 的 parent 必须是锚或可达锚的受信主体，否则抛 `AxiomTrustError`；自钤（parent==child）与重复钤印一并拒绝。
**背景**：凭空声明的信任一旦入账，验玺回溯就会把它当成合法环节——无源之信是冒名的入口。
**回归校验**：`test_axiomtrust.TestEndorse.test_endorse_from_void_rejected / test_endorse_orphan_chain_rejected / test_self_endorse_rejected / test_duplicate_endorse_rejected`。

## R3 验玺现形：断链、越界、缴玺不静默

**底线**：`verify` 对无信主体、范围越界、链上缴玺三种失守都必须当场抛 `AxiomTrustError`；`revoke` 后其下整链验玺必现形；`audit` 对每条失守授信逐条报告，绝不静默放行。
**背景**：验玺是信玺的保合之门——门若静默，失信将无声扩散至全链。
**回归校验**：`test_axiomtrust.TestVerify.test_scope_mismatch_surfaced / test_untrusted_subject_surfaced / test_revoked_subject_surfaced / test_revoked_upstream_breaks_chain`；`TestAudit.test_audit_reports_revoked_chain`；`axiomtrust_cli.py self` 断言5。
