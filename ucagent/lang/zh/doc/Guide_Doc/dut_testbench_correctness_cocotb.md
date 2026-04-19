# cocotb 测试平台架构正确性测试指南

## 目标

在大规模 DUT 功能验证之前，先验证 testbench 基础设施本身是否可用。

## 推荐验证对象

- `make_env()` 是否能稳定构造环境
- clock helper 是否能启动时钟
- reset helper 是否能完成一次稳定复位
- sample helper 是否能返回可用观测结果
- 高层 helper API 的基本输入输出契约是否合理

## 推荐测试文件

- `test_{DUT}.py` 中的一组基础设施契约测试

## 注意

- 本阶段测试目标是 testbench 基础设施，不是完整 DUT 功能覆盖
- 如果 testbench 基础设施不稳定，不要提前进入全面测试阶段
- 推荐在 `tests/` 目录使用 `make` 验证基础设施是否能跑通，必要时再用 `make SIM=verilator` 交叉验证
- 如果跑不通，先判断是否为测试或 testbench 问题，只有确认是测试问题才修改测试
