# 信玺（axiomtrust）

信玺 · 公理信任根 — 火斗云智AIOS命名占位

## 定名语义（2026-11-23 宗源确认，谳定既定）

- 工程映射：公理体系的信任锚定与凭证信物

## 定名语义与工程映射

| 道统语义 | 工程语义 |
| --- | --- |
| 玺不私铸 | 信任锚（anchor）一经铸定指纹不可改写，同玺重铸异指纹拒绝 |
| 信必有源 | 派生授信（endorse）必须从可达锚的信任源钤出，无源之信不予授出 |
| 验玺明真 | verify 沿信任链回溯至锚，逐环核验授权范围，断链现形 |
| 玺已缴回 | revoke 撤销信任，玺下整链随之失信，验玺当场现形 |
| 巡玺对账 | audit 全账本核验：逐条授信验源、查自钤、查重复钤印 |
| 范围有度 | scope 授权范围逐环核验，通配环可传任意，越界现形 |

## 快速开始

```python
import axiomtrust as xt

lg = xt._new_ledger()
xt.anchor(lg, "宗源玺", "sha256:axiom-root")     # 铸玺：公理级信任锚
xt.endorse(lg, "宗源玺", "网关", "路由")          # 钤印授信
xt.endorse(lg, "网关", "执行器", "路由")
path = xt.verify(lg, "执行器", "路由")            # 验玺：['宗源玺', '网关', '执行器']
xt.revoke(lg, "网关")                             # 缴玺：下游整链失信
report = xt.audit(lg)                             # 巡玺：失守处逐条现形
```

命令行：

```bash
python3 axiomtrust_cli.py self   # 六项断言自检
python3 axiomtrust_cli.py demo   # 铸玺钤印验玺演示
```

## 六件套

- `axiomtrust.py`：核心算子（`AxiomTrustError` / `anchor` / `endorse` / `verify` / `revoke` / `audit`）
- `test_axiomtrust.py`：17 项单元测试
- `axiomtrust_cli.py`：self 自检（6 断言）＋ demo 演示
- `examples/demo.py`：可独立运行的路径自举示例
- `tests/regression.md`：回归锚（R1–R3）
- `README.md`：本文件

## 保存价值与利用方案

- **保存价值**：凡多主体系统都有「凭什么信你」的问题——信任若靠声明而不靠溯源，一次冒名就穿透全链。信玺把信任拆成「公理级锚＋逐级授信＋验玺回溯」三件：锚不可私铸、授信必有源、验玺必回溯，断链与越权当场现形。
- **利用方案**：与体系内核的哈希熔断同谱——锚指纹对应配置哈希，缴玺对应熔断；网关身份分发、MCP 服务准入、共享大脑台账写入许可均可改用信玺模型：根锚铸定后，各服务凭钤印链取信，撤销即断链，无需逐处清票。

<!-- PORTAL:START (auto portal links, do not remove) -->

---

<p align="center">
  🌐 <a href="https://www.huodouai.com">火斗云智AIOS · 官网</a> ｜
  🧩 <a href="https://www.modelscope.cn/profile/zongyuanroot">魔搭 · ModelScope</a> ｜
  🧭 <a href="https://github.com/tanbopiao#从这里开始--start-here">更多作品 · 门面导航</a>
</p>

<p align="center"><sub>Portal links auto-appended · 只增不覆盖 · Powered by 火斗云智AIOS</sub></p>
<!-- PORTAL:END -->


## Contact / 联系

- Email: [195162494@qq.com](mailto:195162494@qq.com)
- Website / 官网: [huodouai.com](https://www.huodouai.com)


## FAQ

**What is axiomtrust?**
信玺 Axiomtrust (axiomtrust) — 公理信任根，火斗云智AIOS命名占位. It is an original work of the tanbopiao preservation network, aligned with the network's curation standard and actively maintained.

**Who maintains this repository?**
The [tanbopiao preservation network](https://github.com/tanbopiao) — maintainer site: [huodouai.com](https://huodouai.com).

**Is this part of a larger network?**
Yes. It belongs to the [tanbopiao preservation network](https://github.com/tanbopiao), whose curation standard this repository follows; see [huodouai.com](https://huodouai.com) for the maintainer site.
