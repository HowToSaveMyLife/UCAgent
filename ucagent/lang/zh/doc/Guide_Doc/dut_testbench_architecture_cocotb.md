# cocotb 测试平台架构指南

## 目标

本指南用于指导如何在 `{DUT}_api.py` 中搭建可复用的 cocotb 测试平台基础设施。该文件只负责基础设施和高层 helper API，不负责具体业务断言。

## 推荐结构

- `Sample`：封装一次采样结果
- `Driver`：负责驱动输入端口
- `Monitor`：负责采样输出和可观测接口状态
- `Scoreboard`：负责期望值与观测值比较
- `Env`：负责上下文、时钟、复位、周期推进与基础设施组织
- `make_env()`：统一的环境构造入口
- `api_{DUT}_*`：高层 helper API

## 设计要求

1. `Env` 中不要堆业务测试断言
2. helper API 应稳定、可复用、职责单一
3. 测试文件中的断言应围绕 FG/FC/CK 展开
4. 对时序 DUT，使用 `Clock`、`RisingEdge`、`FallingEdge`、`Timer`
5. 对组合 DUT，也应提供统一的 `settle` 或 `sample` helper

## 不推荐做法

- 在每个 `test_*.py` 中重复实现 reset/clock 初始化
- 在 API 中硬编码具体测试场景的断言
- 让 `Driver` 同时承担采样和比较职责
- 依赖 `conftest.py` 隐式注入关键上下文
