# cocotb 功能覆盖率定义指南

## 目标

在 cocotb 流程中，功能覆盖率需要脱离 toffee，自行维护稳定的 FG/FC/CK 记录接口。

## 推荐结构

```python
COVERAGE_SPEC = {
    "FG-API": {
        "FC-RESET-API": ("CK-API-RESET-BASIC", "CK-API-RESET-DURING-COUNT"),
    },
}
```

并提供一个统一的覆盖率类，例如：

```python
class DutCoverageModel:
    def sample(self, *, fg: str, fc: str, ck: str, hit: bool = True, info=None):
        ...
```

## 设计要求

1. `COVERAGE_SPEC` 中的 FG/FC/CK 名称必须与 `{DUT}_functions_and_checks.md` 完全一致
2. 测试文件不能自行定义另一套覆盖率接口
3. 覆盖率类至少应支持：
   - `sample(...)`
   - `sample_ck(...)`
   - `unresolved_cks()`
   - `as_dict()`
4. 采样信息建议保留 `tc`、输入摘要、观测摘要等调试字段

## 推荐做法

- 在每个测试中显式调用 `env.coverage.sample(...)`
- 一次采样只针对一个具体 CK
- 让 `info` 记录足够的调试信息

## 不推荐做法

- 依赖隐式回调自动采样而没有明确调用点
- 把覆盖率逻辑分散在多个文件
- 保留任何 `toffee.funcov` 依赖
