# cocotb 测试用例编写指南

## 基本要求

1. 所有测试统一放在一个文件：`test_{DUT}.py`
2. 测试函数使用 `@cocotb.test()`
3. 每个测试都通过 `make_env(dut)` 获取环境
4. 测试优先调用 `{DUT}_api.py` 中的 helper
5. 每个测试应显式记录 FG/FC/CK 覆盖
6. 测试验证统一在 `tests/` 目录通过 `make` 或 `make SIM=verilator` 完成

## 示例

```python
import cocotb
from {DUT}_api import *


@cocotb.test()
async def test_reset_basic(dut):
    env = make_env(dut)
    sample = await api_{DUT}_reset(env)
    env.coverage.sample(
        fg="FG-API",
        fc="FC-RESET-API",
        ck="CK-API-RESET-BASIC",
        info={"tc": "test_reset_basic"},
    )
    assert sample is not None
```

## 编写原则

- 一个测试函数应有清晰职责
- 边界条件、错误条件、高风险路径应单独覆盖
- 断言信息应可直接帮助定位问题
- 不要在测试里重复定义 driver/monitor/scoreboard
- FG/FC/CK 名称应与规格文档保持一致
- 即使所有测试都放在一个文件中，也要通过多个 `@cocotb.test()` 函数保持职责清晰

## 运行与问题归因

推荐在 `tests/` 目录执行：

```bash
make
make SIM=verilator
```

当测试跑不通时，处理顺序应为：

1. 先判断是否为工具链/环境问题
2. 再判断是否为测试平台或测试实现问题
3. 再判断是否为 DUT bug

只有在确认问题来自测试时，才修改测试代码。

## Bug 与文档一致性

如果测试触发了 DUT bug：

1. 保留失败或最小化复现实例
2. 在 `{DUT}_bug_analysis.md` 中记录触发方式
3. 在 `{DUT}_test_summary.md` 中说明剩余风险和未完成点
