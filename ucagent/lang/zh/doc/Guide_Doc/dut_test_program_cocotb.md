# cocotb 测试编程指南

## 核心概念

- `Clock`：生成时钟
- `RisingEdge` / `FallingEdge`：等待边沿
- `Timer`：等待一段仿真时间
- `cocotb.start_soon(...)`：启动并发协程

## 推荐模式

### 时钟驱动

```python
env = make_env(dut)
env.start_clock()
await env.wait_cycle(1)
```

### 组合逻辑稳定等待

```python
await env.settle(1)
sample = env.sample()
```

### 并发场景

```python
cocotb.start_soon(background_monitor(env))
await stimulus(env)
```

## 不推荐模式

- 使用 toffee 的 `Step`、`StepRis`、`StepFal`
- 用阻塞式 sleep 代替 cocotb trigger
- 在测试中直接散落大量重复的时序控制代码

