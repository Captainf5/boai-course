# 课程合集与历史仓库

## 2026-12-25 迁移

旧版的 boai-showcase、boai-zengxiao-data-case 与本地 boai-ledger-case 已合入 [boai-case](boai-case/README.md)。备份旧版后仅启用新入口。旧的授课文件继续保留。旧流程中的调用名称改为 boai-case，注明学员产物和验收动作即可。

新增 [boai-workbench-coach](boai-workbench-coach/README.md)。提示词由独立的 [bobo-prompt-master](https://github.com/Captainf5/Agent-Skill/tree/main/bobo-prompt-master) 提供。旧周报示例的文件地址保留，内容已使用说、问、定。

现有自动检查仍使用 boai-showcase/scripts 下的两个旧命令。它们直接调用 boai-case 内的校验和基准脚本。旧目录没有 SKILL.md，无需安装。

## 历史记录

本仓库集中发行七项博AI课程设计Skill。原`bopai_kegang`保留历史，不删除、不改名；后续课程合集入口使用本仓库。

- 课纲：采用1.8.1维护源并发布1.8.2链接修复，保留Word排版、手机包与完整资源。
- PPT：2.1.0入口保留Codex与WorkBuddy两套实现，用相对路径路由。
- 案例与数据案例：核对共享安装源后保留发行所需资源，去除本机共享维护提示。
- 通用工作周报PCR案例：`examples/weekly-report-pcr.md`，全部教学模拟，不包含内部录音。

本次为清理本机导航与运行记录后的公开快照；本机旧Git历史和未提交工作保留原处，不作为公开发行内容上传。安装更新前保留自己的配置和业务文件，不用公开包覆盖个人凭据或客户项目。
