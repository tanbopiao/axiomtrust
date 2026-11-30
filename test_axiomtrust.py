# -*- coding: utf-8 -*-
"""axiomtrust 测试：铸玺、钤印、验玺、缴玺与巡玺。"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import axiomtrust
from axiomtrust import AxiomTrustError, anchor, audit, endorse, revoke, verify


def fresh_ledger():
    lg = axiomtrust._new_ledger()
    anchor(lg, "root-seal", "sha256:axiom")
    return lg


class TestAnchor(unittest.TestCase):
    def test_anchor_ok(self):
        lg = fresh_ledger()
        self.assertIn("root-seal", lg["anchors"])

    def test_recast_with_different_digest_rejected(self):
        lg = fresh_ledger()
        with self.assertRaises(AxiomTrustError):
            anchor(lg, "root-seal", "sha256:forged")  # 玺不可私铸，现形

    def test_recast_same_digest_idempotent(self):
        lg = fresh_ledger()
        anchor(lg, "root-seal", "sha256:axiom")  # 同玺同指纹，幂等
        self.assertEqual(len(lg["anchors"]), 1)


class TestEndorse(unittest.TestCase):
    def test_endorse_from_anchor_ok(self):
        lg = fresh_ledger()
        endorse(lg, "root-seal", "gateway", "route")
        self.assertEqual(len(lg["endorsements"]), 1)

    def test_endorse_from_void_rejected(self):
        lg = fresh_ledger()
        with self.assertRaises(AxiomTrustError):
            endorse(lg, "ghost", "gateway", "route")  # 无源之信，现形

    def test_endorse_orphan_chain_rejected(self):
        lg = fresh_ledger()
        endorse(lg, "root-seal", "gateway", "route")
        with self.assertRaises(AxiomTrustError):
            # island 不可达锚，不得为 gateway 再钤印
            endorse(lg, "island", "gateway", "audit")

    def test_self_endorse_rejected(self):
        lg = fresh_ledger()
        with self.assertRaises(AxiomTrustError):
            endorse(lg, "root-seal", "root-seal", "route")

    def test_duplicate_endorse_rejected(self):
        lg = fresh_ledger()
        endorse(lg, "root-seal", "gateway", "route")
        with self.assertRaises(AxiomTrustError):
            endorse(lg, "root-seal", "gateway", "route")


class TestVerify(unittest.TestCase):
    def test_direct_chain(self):
        lg = fresh_ledger()
        endorse(lg, "root-seal", "gateway", "route")
        path = verify(lg, "gateway", "route")
        self.assertEqual(path[0], "root-seal")
        self.assertEqual(path[-1], "gateway")

    def test_multi_hop_chain(self):
        lg = fresh_ledger()
        endorse(lg, "root-seal", "gateway", "route")
        endorse(lg, "gateway", "worker", "route")
        path = verify(lg, "worker", "route")
        self.assertEqual(path, ["root-seal", "gateway", "worker"])

    def test_wildcard_scope_transfers(self):
        lg = fresh_ledger()
        endorse(lg, "root-seal", "gateway", "*")
        endorse(lg, "gateway", "worker", "audit")
        self.assertTrue(verify(lg, "worker", "audit"))

    def test_scope_mismatch_surfaced(self):
        lg = fresh_ledger()
        endorse(lg, "root-seal", "gateway", "route")
        with self.assertRaises(AxiomTrustError):
            verify(lg, "gateway", "audit")  # 范围不符，现形

    def test_untrusted_subject_surfaced(self):
        lg = fresh_ledger()
        with self.assertRaises(AxiomTrustError):
            verify(lg, "stranger", "route")

    def test_revoked_subject_surfaced(self):
        lg = fresh_ledger()
        endorse(lg, "root-seal", "gateway", "route")
        revoke(lg, "gateway")
        with self.assertRaises(AxiomTrustError):
            verify(lg, "gateway", "route")  # 玺已缴回，现形

    def test_revoked_upstream_breaks_chain(self):
        lg = fresh_ledger()
        endorse(lg, "root-seal", "gateway", "route")
        endorse(lg, "gateway", "worker", "route")
        revoke(lg, "gateway")
        with self.assertRaises(AxiomTrustError):
            verify(lg, "worker", "route")  # 上游缴玺，整链失信


class TestAudit(unittest.TestCase):
    def test_audit_clean(self):
        lg = fresh_ledger()
        endorse(lg, "root-seal", "gateway", "route")
        endorse(lg, "gateway", "worker", "route")
        report = audit(lg)
        self.assertEqual(report["issues"], [])

    def test_audit_reports_revoked_chain(self):
        lg = fresh_ledger()
        endorse(lg, "root-seal", "gateway", "route")
        revoke(lg, "gateway")
        report = audit(lg)
        self.assertEqual(len(report["issues"]), 1)  # 失守处逐条现形
        self.assertIn("验玺失守", report["issues"][0])


if __name__ == "__main__":
    unittest.main()
