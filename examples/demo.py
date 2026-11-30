# -*- coding: utf-8 -*-
"""信玺示例：铸玺 → 钤印 → 验玺 → 越界现形 → 缴玺断链。

直接运行：python3 examples/demo.py
"""

import os
import sys

# 路径自举：使本文件可从任意工作目录直接运行
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import axiomtrust
from axiomtrust import AxiomTrustError, anchor, audit, endorse, revoke, verify


def main():
    print("== 信玺 · 公理信任根演示 ==\n")

    # 1. 铸玺：公理级信任锚
    lg = axiomtrust._new_ledger()
    anchor(lg, "宗源玺", "sha256:axiom-root")
    print("铸玺：宗源玺（公理级，指纹不可改写）")

    # 2. 私铸现形
    try:
        anchor(lg, "宗源玺", "sha256:forged")
    except AxiomTrustError as e:
        print("私铸现形 →", e)

    # 3. 钤印授信
    endorse(lg, "宗源玺", "网关", "路由")
    endorse(lg, "网关", "执行器", "路由")
    print("钤印：宗源玺 → 网关 → 执行器（范围=路由）")

    # 4. 验玺
    path = verify(lg, "执行器", "路由")
    print("验玺：", " ← ".join(path), "…… 保合无失")

    # 5. 越界现形
    try:
        verify(lg, "执行器", "审计")
    except AxiomTrustError as e:
        print("越界验玺现形 →", e)

    # 6. 缴玺断链
    revoke(lg, "网关")
    try:
        verify(lg, "执行器", "路由")
    except AxiomTrustError as e:
        print("缴玺后验玺现形 →", e)

    # 7. 巡玺
    report = audit(lg)
    print("巡玺报告：", report["issues"])


if __name__ == "__main__":
    main()
