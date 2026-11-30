# -*- coding: utf-8 -*-
"""axiomtrust_cli · 信玺命令行：self 自检 + demo 演示。

用法：
    python3 axiomtrust_cli.py self   # 六项断言自检
    python3 axiomtrust_cli.py demo   # 铸玺钤印验玺演示
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import axiomtrust
from axiomtrust import AxiomTrustError, anchor, audit, endorse, revoke, verify


def run_self():
    """六项断言：全绿输出 PASS 汇总，任一失守当场现形。"""
    results = []

    # 断言1：铸玺幂等——同玺同指纹重铸放行，账本不膨胀
    lg = axiomtrust._new_ledger()
    anchor(lg, "seal", "d1")
    anchor(lg, "seal", "d1")
    assert len(lg["anchors"]) == 1, "铸玺幂等失守"
    results.append("铸玺幂等 ok")

    # 断言2：玺不可私铸——同玺异指纹拒绝
    try:
        anchor(lg, "seal", "d2")
        raise AssertionError("私铸未被拒绝")
    except AxiomTrustError:
        results.append("玺不可私铸 ok")

    # 断言3：无源之信拒绝
    try:
        endorse(lg, "ghost", "worker", "route")
        raise AssertionError("无源之信未被拒绝")
    except AxiomTrustError:
        results.append("无源之信 ok")

    # 断言4：多级链验玺通过且路径完整
    endorse(lg, "seal", "gateway", "route")
    endorse(lg, "gateway", "worker", "route")
    path = verify(lg, "worker", "route")
    assert path == ["seal", "gateway", "worker"], f"验玺路径失守: {path}"
    results.append("多级链验玺 ok")

    # 断言5：缴玺断链——上游缴玺，下游验玺现形
    revoke(lg, "gateway")
    try:
        verify(lg, "worker", "route")
        raise AssertionError("缴玺后验玺未被拦下")
    except AxiomTrustError:
        results.append("缴玺断链 ok")

    # 断言6：巡玺——健康账本零失守
    lg2 = axiomtrust._new_ledger()
    anchor(lg2, "s", "d")
    endorse(lg2, "s", "a", "x")
    endorse(lg2, "a", "b", "x")
    report = audit(lg2)
    assert report["issues"] == [], f"巡玺失守: {report['issues']}"
    results.append("巡玺全绿 ok")

    for r in results:
        print(f"  [PASS] {r}")
    print("self: 6/6 断言全绿")


def run_demo():
    print("== 信玺 · 公理信任根演示 ==\n")
    lg = axiomtrust._new_ledger()
    anchor(lg, "宗源玺", "sha256:axiom-root")
    print("铸玺：宗源玺（公理级，指纹不可改写）")
    endorse(lg, "宗源玺", "网关", "路由")
    endorse(lg, "网关", "执行器", "路由")
    print("钤印：宗源玺 → 网关 → 执行器（范围=路由）")
    path = verify(lg, "执行器", "路由")
    print("验玺：", " ← ".join(path), "…… 保合无失")
    print("验玺越界（审计范围）：")
    try:
        verify(lg, "执行器", "审计")
    except AxiomTrustError as e:
        print("  现形 →", e)
    revoke(lg, "网关")
    print("缴玺：网关")
    try:
        verify(lg, "执行器", "路由")
    except AxiomTrustError as e:
        print("下游验玺：现形 →", e)
    report = audit(lg)
    print("巡玺报告：", report["issues"])


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "self"
    if mode == "self":
        run_self()
    elif mode == "demo":
        run_demo()
    else:
        print(__doc__)
        sys.exit(1)
