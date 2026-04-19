# UCAgent Cocotb 集成指南

使用 UCAgent 进行基于 cocotb 的 RTL 验证的完整指南。

## 概述

UCAgent 支持原生 **cocotb** 集成，用于 RTL 验证，实现 AI 驱动的自动化测试生成和执行。

### 支持的仿真器

- Verilator（开源推荐）
- Icarus Verilog
- ModelSim
- VCS
- Questa

---

## 快速开始

### 前置条件

```bash
# 确保安装 cocotb
pip install cocotb cocotb-test

# 验证 UCAgent 安装
ucagent --version
```

### 安装配置 qwen

请参考 [https://qwenlm.github.io/qwen-code-docs/en/](https://qwenlm.github.io/qwen-code-docs/en/) 安装qwen-code-cli，然后按以下示例配置MCP Server。

`~/.qwen/settings.json` 示例：

```json
{
    "mcpServers": {
	    "unitytest": {
            "httpUrl": "http://localhost:5000/mcp",
            "timeout": 300000
        }
    }
}
```

由于测试用例多了后运行时间较长，建议 `timeout` 值设置大一些，例如 300 秒。

其他Code Agent 请参考对应文档，例如 [claude code](https://claude.com/product/claude-code), [opencode](https://opencode.ai/), [copilot-cli](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/use-copilot-cli), [kilo-cli](https://kilo.ai/cli), [iflow](https://platform.iflow.cn/cli/quickstart) 等。

### 开始验证

以 example 中的 Adder 为例。

```bash
# 默认后端为 langchain，需要配置：OPENAI_API_BASE 等环境变量
# backend can be: langchian, claude, opencode, copilot, kilo, qwen, iflow, etc.
make mcp_cocotb_Adder ARGS="--loop --backend=qwen"
```

已经支持的后端请参考 [ucagent/setting.yaml](/ucagent/setting.yaml) 中的`backend`部分。
