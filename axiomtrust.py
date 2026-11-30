# -*- coding: utf-8 -*-
"""axiomtrust · 信玺 —— 公理信任根（trust anchor & endorsement chain）

「信玺者，印信也。玺不私铸，信必有源。」——火斗云体系定名语义

信任如玺印：公理级的根信任（玺）一经铸定，指纹不可改写；派生信任（钤印）
必从可信之源逐级授出；凡声称可信者，验其玺、溯其源——无源之信、玺已私铸、
玺已缴回，一律当场现形，绝不静默放行。

定名语义（2026-11-23 宗源确认，谳定既定）：
- 铸玺 anchor：登记公理级信任锚，同玺重铸异指纹即拒绝；
- 钤印 endorse：从可达锚的信任源派生信任，无源之信不予授出；
- 验玺 verify：沿信任链回溯至锚，逐环核验授权范围，断链现形；
- 缴玺 revoke：撤销信任，玺下整链随之失信；
- 巡玺 audit：全账本核验，逐主体验源。
"""

__version__ = "0.1.0"

WILDCARD = "*"


class AxiomTrustError(Exception):
    """信玺之误：玺不可私铸、无源之信、验玺断链、玺已缴回，皆由此报。"""


def _new_ledger():
    return {"anchors": {}, "endorsements": [], "revoked": set()}


def _find_endorsement(ledger, parent, child, scope):
    for e in ledger["endorsements"]:
        if e["parent"] == parent and e["child"] == child and e["scope"] == scope:
            return e
    return None


def anchor(ledger, seal_id, digest):
    """铸玺：登记公理级信任锚。

    同玺重铸不同指纹拒绝（玺不可私铸）；同玺同指纹幂等放行。
    """
    if not seal_id or not digest:
        raise AxiomTrustError("铸玺须有玺名与指纹")
    known = ledger["anchors"].get(seal_id)
    if known is not None:
        if known["digest"] != digest:
            raise AxiomTrustError(f"玺不可私铸：{seal_id} 已铸，指纹不符")
        return ledger
    ledger["anchors"][seal_id] = {"digest": digest}
    return ledger


def _reaches_anchor(ledger, subject, seen=None):
    """subject 是否沿授信链可达任一未被缴之玺。"""
    if seen is None:
        seen = set()
    if subject in seen:
        return False
    seen.add(subject)
    if subject in ledger["anchors"] and subject not in ledger["revoked"]:
        return True
    for e in ledger["endorsements"]:
        if e["child"] == subject and _reaches_anchor(ledger, e["parent"], seen):
            return True
    return False


def endorse(ledger, parent, child, scope):
    """钤印授信：parent 向 child 授予 scope 范围的信任。

    parent 必须是锚或可达锚的受信主体——无源之信不予授出；
    自钤（parent==child）拒绝。
    """
    if parent == child:
        raise AxiomTrustError("自钤拒绝：信任源与受信者不得为同一主体")
    if parent not in ledger["anchors"] and not _reaches_anchor(ledger, parent):
        raise AxiomTrustError(f"无源之信：{parent} 不可达任何信任锚，不予授出")
    if parent in ledger["revoked"]:
        raise AxiomTrustError(f"玺已缴回：{parent} 已失信，不得再钤印")
    if _find_endorsement(ledger, parent, child, scope) is not None:
        raise AxiomTrustError("重复钤印：同一授信已存在")
    ledger["endorsements"].append({"parent": parent, "child": child, "scope": scope})
    return ledger


def _scope_covers(granted, wanted):
    return granted == WILDCARD or granted == wanted


def verify(ledger, subject, scope):
    """验玺：subject 持 scope 之信是否可信。

    沿授信链回溯至任一未被缴之玺，逐环核验授权范围：
    通配环可传任意范围，具体环须范围相符。
    链断、无信、玺已缴，一律现形。
    通过返回回溯路径（锚 → … → subject）。
    """
    if subject in ledger["revoked"]:
        raise AxiomTrustError(f"玺已缴回：{subject} 已失信")
    if subject in ledger["anchors"]:
        return [subject]
    # BFS 反向回溯，记录路径
    from collections import deque
    queue = deque([(subject, [subject])])
    while queue:
        node, path = queue.popleft()
        for e in ledger["endorsements"]:
            if e["child"] != node or not _scope_covers(e["scope"], scope):
                continue
            if e["parent"] in ledger["revoked"]:
                raise AxiomTrustError(f"玺已缴回：链上 {e['parent']} 已失信，授信作废")
            new_path = [e["parent"]] + path
            if e["parent"] in ledger["anchors"]:
                return new_path
            queue.append((e["parent"], new_path))
    raise AxiomTrustError(f"验玺现形：{subject} 之 {scope} 不可达任何信任锚（无信或断链）")


def revoke(ledger, seal_id):
    """缴玺：撤销锚或受信主体，其下整链随之失信。"""
    if seal_id not in ledger["anchors"] and not _reaches_anchor(ledger, seal_id):
        raise AxiomTrustError(f"缴玺无据：{seal_id} 既非锚也不在册")
    ledger["revoked"].add(seal_id)
    return ledger


def audit(ledger):
    """巡玺：全账本核验。

    逐条授信验源（child 可达锚）、查自钤、查重复钤印；
    返回核验报告 dict，失守处逐条现形。
    """
    report = {"anchors": len(ledger["anchors"]), "endorsements": len(ledger["endorsements"]),
              "revoked": len(ledger["revoked"]), "issues": []}
    seen = set()
    for e in ledger["endorsements"]:
        key = (e["parent"], e["child"], e["scope"])
        if e["parent"] == e["child"]:
            report["issues"].append(f"自钤：{e['parent']} → {e['child']}")
        if key in seen:
            report["issues"].append(f"重复钤印：{e['parent']} → {e['child']} ({e['scope']})")
        seen.add(key)
        try:
            verify(ledger, e["child"], e["scope"])
        except AxiomTrustError as exc:
            report["issues"].append(f"验玺失守：{e['child']} ({e['scope']}) → {exc}")
    return report
