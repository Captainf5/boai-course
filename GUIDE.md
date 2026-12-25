# 博AI课程研发套件安装与使用

按需要安装一项或多项。只制作一场实操练习时，先装 boai-case。要把作品做成可试用的页面，再加 boai-workbench-coach。

| Skill | 版本 | 用途 | 交付与验收 |
|---|---|---|---|
| [boai-course-value](boai-course-value/SKILL.md) | 1.1.0 | 课程价值观 | 用三少三多、一战六步核对学员任务、练习时间和验收依据 |
| [boai-questionnaire](boai-questionnaire/SKILL.md) | 1.4.1 | 课前调研 | 创建课前问卷，提炼学员需求，形成分析报告 |
| [boai-kegang](boai-kegang/SKILL.md) | 1.9.1 | 课纲定制 | 沿用成熟母版，定制课程方案，生成Word、PDF或手机写稿包 |
| [boai-case](boai-case/SKILL.md) | 1.0.0 | 案例研发 | 按学员作品选择通用业务、数据分析或台账流程，准备师生材料、三次追问与分级PK |
| [boai-ppt](boai-ppt/SKILL.md) | 2.3.0 | 教学PPT | 用博派红第二版母版与六页示例制作课件，区分观点页和操作页，保护指定截图与原稿 |
| [boai-workbench-coach](boai-workbench-coach/SKILL.md) | 7.1.0 | 工作台创建教练 | 把重复任务做成工作台，按样本验收原型、自动处理和异常回退 |
| [boai-recording-review](boai-recording-review/SKILL.md) | 1.1.1 | 录音复盘 | 按录音或逐字稿复盘教学，提炼案例，交给案例研发继续加工 |

## 安装

将 [课程仓库](https://github.com/Captainf5/boai-course) 中选定的完整目录交给支持 Skill 的工具，保留 SKILL.md、子目录和所有随附文件。一次只启用一个同名入口。迁移前先核对已有修改，备份旧版。课纲安装和手机写稿见[课纲指南](boai-kegang/README.md)。

可直接复制这段话给有安装能力的助手。

> 从 https://github.com/Captainf5/boai-course 安装 boai-case 完整目录。保留模板、参考资料、脚本和测试，先检查本机已有版本与依赖。安装后用模拟材料验证一次，列出未测试的功能。

## 课堂上怎样配合

1. 用 boai-questionnaire 识别高频工作。用 boai-kegang 按确认的时长和内容顺序做课纲。
2. 用 boai-case 根据验收目标出题。同一份招聘表，做转化率看板走数据分析，处理重复催评走台账流程，写面谈提纲走通用业务。只发首轮题和材料，等首稿出来再连续追问三次，依次核对依据、改变条件、验证复用。
3. 用 boai-ppt 把通用方法与企业案例分开。需要可交互的工作台时用 boai-workbench-coach 做出一份能运行的作品，换一条记录验证结果。
4. [结课分级PK](boai-case/templates/分级PK.md)每组至少交3份，初高阶可以混选，选1份代表作上台运行。初阶可交 Skill 或岗位专家，高阶可交自动化流程、妙搭应用或定制工作台。
5. 用 boai-recording-review 找到学员卡住的具体环节，用 boai-course-value 对照实际作品与目标，再确定下次要改什么。

## 试用与依赖

[案例离线演练](boai-case/README.md)使用 Python 3.10 或更新版本，工作簿练习需 openpyxl。[工作台示例](boai-workbench-coach/README.md)可用浏览器打开，自动处理练习另需 Python。课纲按目录说明安装排版依赖。教学 PPT 保留两套实现，问卷分析所用归藏 PPT 单独安装。

课程材料先脱敏。实际访问飞书、获取录音、发送邮件等动作需要相应工具和授权。不同客户端的登录和执行权限各自管理。

[版本清单](VERSIONS.md) · [迁移方法](MIGRATION.md) · [验证记录](PUBLICATION.md) · [说、问、定周报练习](examples/weekly-report-pcr.md)
