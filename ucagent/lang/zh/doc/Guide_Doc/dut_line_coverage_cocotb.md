# cocotb 代码行覆盖率指南

## 目标

本指南用于说明在 cocotb 验证流程中如何收集、分析和解释代码行覆盖率。

## 原则

1. 代码行覆盖率服务于验证质量分析，不应与功能覆盖率混为一谈
2. 若当前仿真器未接入自动覆盖率导出，也应在分析文档中明确说明现状
3. ignore 项必须逐一说明原因，不能只给出文件名

## 推荐流程

1. 确认所用仿真器是否支持覆盖率导出
2. 在 `Makefile` 中补充覆盖率选项
3. 运行回归并收集覆盖率结果
4. 在 `{DUT}_line_coverage_analysis.md` 中分析：
   - 总体覆盖率
   - 未覆盖代码的重要性
   - 是否属于合理 ignore
   - 后续补测计划

## ignore 分析格式

```markdown
<LINE_IGNORE>pattern</LINE_IGNORE>：ignore 原因说明
```

## 注意

- 不能再使用 toffee 的 `SetCoverage` / `set_line_coverage`
- cocotb 流程下的代码行覆盖率依赖具体 simulator 或编译链能力
- 如果当前流程未启用自动覆盖率，请明确写“未启用”以及原因

