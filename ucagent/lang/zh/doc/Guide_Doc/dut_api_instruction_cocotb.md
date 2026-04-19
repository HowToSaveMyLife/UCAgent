# cocotb API 设计指南

## 目标

API 文件 `{DUT}_api.py` 是 cocotb 测试的基础设施入口。它应当只提供稳定的高层 helper，不直接承载测试业务结论。

## 命名规范

API 函数命名格式：

```python
api_{DUT}_{operation_name}
```

示例：

```python
async def api_uart_tx_send(env, data: int) -> None:
    ...

async def api_counter_reset(env, hold_cycles: int = 2) -> CounterSample:
    ...
```

## 设计原则

1. 第一个参数固定为 `env`
2. 使用 `async def`
3. 尽量返回可观察结果，而不是只做副作用
4. 时序等待通过 cocotb trigger 完成，不使用 toffee 的 `Step`
5. 复杂事务优先封装进 helper API，而不是散落在每个测试中
6. API 的职责是支持 FG/FC/CK 验证，不是直接代表某个测试结论

## 推荐内容

- reset helper
- cycle helper
- sample helper
- 常见事务级 helper
- 参数检查与超时保护

## 不应出现的内容

- 与某个单独测试点强绑定的断言
- 只为一个测试场景存在的临时代码
- toffee/pytest fixture 风格生命周期代码
