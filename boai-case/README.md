# 博AI案例研发

使用 `$boai-case` 加上一句话和现有材料即可开始。让学员交什么，决定要用通用业务、数据分析还是台账流程。一次练习可以把上一环的产物交给下一环，教学要求和评分只写一次。

## 直接使用

- “根据这批面谈材料设计一场挑战。保留原文，给我出题原话、三次连续追问和验收证据。”
- “用这份培训记录做可切换班组的看板，生成学员练习、教练答案及一个能本地打开的成品。”
- “把面试回执做成台账练习，要求重复导入不新增，已回复先停催，有入库凭证才办结。”
- “只做结课分级PK，按岗位换例子，保留每组至少3份和两档评分。”

[教学入口](SKILL.md) · [通用业务](references/研发与带教.md) · [数据分析](references/data/guide.md) · [台账流程](references/ledger/guide.md) · [分级PK](templates/分级PK.md)

## 安装与配置

将完整的 boai-case 目录放到宿主的技能目录，或将技能入口联接到这一个目录。每端只保留一处入口，切勿分别安装包内模块。若已安装，直接调用即可。无需账号或API密钥。

## 兼容性与依赖

本地脚本使用 Python 3.10 及以上版本。工作簿演练需要 openpyxl。示例为教学模拟，命令从包根目录运行，输出选新的工作目录。下列相对路径仅用于示范，实际教学资料请保存在课程工作区。

## 一次完整演练

```text
python scripts/build_sample.py --kind report --out ../demo-report
python scripts/feishu_case.py ../demo-report/case.json
python scripts/feishu_case.py ../demo-report/case.json --check
```

| 演练类型 | 主题 | 重点验收 |
|---|---|---|
| skill | 绩效面谈 | 证据冲突、换人复用 |
| report | 人效简报 | 两种算法复算、缺项暂停 |
| dashboard | 培训看板 | 记录去重、人员匹配、班组合格率 |
| flow | 招聘跟进 | 回复、办结、防重和停止条件 |

把第一条命令的 report 换成所需类型，每组命令统一换为新目录。示例程序只演示这四个固定主题。开发新题需先按[飞书案例标准](references/飞书案例标准.md)和[案例数据契约](references/案例数据契约.md)编制本题真实可用的素材与 case.json，再执行后两条命令。原有含3组追问的案例数据可沿用。更早的底稿请在副本里将首稿后连续追问调整为3次，分开核对证据、处理变化、换料复用。

首轮只发任务和学员材料。首次展示作品后再发讲义与指令。变题和教练卡单独保留。需要分级PK时，只在整课最后一题的生成与检查命令末尾分别加 `--pk`。普通案例交付讲义两种格式、首轮任务、变题和教练卡。PK额外生成一份比赛卡。

## 辅助工具

以下命令按需要使用。route_case 分别返回材料类型 case_type 和建议使用的专业模块 module。材料同为数据表，分析指标、处理台账和写面谈提纲可选不同模块。未明确时以业务验收动作为准。

```text
python scripts/route_case.py examples/demo_brief.json
python scripts/case_maturity.py examples/demo_brief.json
python scripts/profile_tabular.py data.csv
python scripts/build_client_request.py examples/demo_brief.json
python scripts/scaffold_case.py "练习名称" --type mixed --out ../cases
```

需要资料时使用[资料收集表](templates/INTAKE_TEMPLATE.md)，只要挑战时用[案例开发卡](templates/CHALLENGE_CARD.md)。空目录和脚本不是课堂成品。

扩展实训时将脚本复制到全新备课目录。数据模拟骨架是 scripts/data/gen_dataset_template.py。三岗位台账将 scripts/ledger 里的 template.html、gen_ledger_data.py、build_xlsx.py、build_html.py 一起复制，依次运行三个 Python 文件。它们会在脚本所在目录写入示例记录和成品，只在练习副本操作。

## 数据与权限边界

客户资料和授权保持原样。只处理获准的材料，教学模拟明确标识。实操生成草稿，不代替业务人员做录用、审批、绩效定级或对外发送。仅在样例中检验文件、公式和可复用性，课堂表现、真实工具权限与外部自动化另行验证。

## 本地验证

```text
python scripts/validate_package.py
python scripts/run_benchmarks.py
python -m unittest discover -s tests
```
