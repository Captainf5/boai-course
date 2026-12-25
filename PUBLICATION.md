# GitHub发布与验证

## 2026-12-25 七件套

[当前版本与适用边界](VERSIONS.md) · [课程自动检查](https://github.com/Captainf5/boai-course/actions/workflows/validate-course-suite.yml) · [课纲打包和回归检查](https://github.com/Captainf5/boai-course/actions/workflows/validate-skill.yml)

本地核对课纲手机包与完整包、问卷和录音适配、四类教学实操、模拟数据与工作台回归样本。实际客户交付、外部授权和课堂学习效果另行核验。历史记录中的旧版本与旧名称只对应当时的提交。

## 历史记录

核对日期：2026-11-02（北京时间）。七项课程设计Skill已发布；独立数据分析与日常提示词优化不纳入本合集。

已验证的源码提交：`f39937190a8e96fd82d7835a0b87179cd1aa8f91`。

- [课程合集检查通过](https://github.com/Captainf5/boai-course/actions/runs/41337737144)：七个入口、相对链接、问卷与录音适配测试、案例基准、模拟数据断言。
- [课纲发行包检查通过](https://github.com/Captainf5/boai-course/actions/runs/41337737065)：44项回归测试、手机分包与ZIP一致性。
- [云端Word/PDF排版通过](https://github.com/Captainf5/boai-course/actions/runs/41337742875)：目录课纲实际排版并上传产物。Artifacts保留7天，下载可能需要GitHub登录；过期后重新运行，不把临时产物链接当永久下载地址。
- 仓库、七个SKILL.md入口、教学案例和作者主页共10个公开链接，以未登录HTTP请求核对均为200；GitHub连接器也已能读取仓库。

SkillHub尚未上架，不能用GitHub成功代替市场审核。完整的跨宿主实际使用、手机体验、真实客户项目与学习效果仍按每个Skill的说明分别验收。

第三方参考与许可证保留原署名；私人配置、真实答卷、录音和客户原件不在公开发行范围内。
