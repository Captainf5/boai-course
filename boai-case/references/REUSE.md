# 13. 资产化判断

每个案例结束，必须判断：

## Prompt
是否会重复发生？

## Skill
输入、步骤、规则、输出能否固定？

## Workflow
多个步骤是否能串联？

## Automation
是否值得定时/触发运行？

## HTML工作台
结果是否需要筛选、查看、跟踪、多人复用？

## API
是否需要从内部系统自动取数？

若涉及内部API但没有正式文档：
> 必须提醒索取API文档、鉴权、样例响应、权限和限流，不得猜。

---

# 14. Scripts使用规则

Scripts只负责确定性任务，不替代业务判断。

推荐调用：
- `scripts/route_case.py`：案例初步分流
- `scripts/profile_tabular.py`：CSV/XLSX基础数据体检
- `scripts/case_maturity.py`：成熟度评分/Gate
- `scripts/scaffold_case.py`：创建标准案例目录
- `scripts/run_benchmarks.py`：回归测试

若脚本结论与业务语境冲突，以业务语境为准，并说明原因。

---
