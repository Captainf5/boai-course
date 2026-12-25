#!/usr/bin/env python3
from pathlib import Path
import sys
REQUIRED=[
    "templates/分级PK.md","templates/案例课备课模板.md","examples/飞书人事第一天.md",
    "references/岗位选题.md","references/模块化案例.md",
    "SKILL.md","README.md","references/飞书案例标准.md","references/案例数据契约.md",
    "scripts/feishu_case.py","scripts/build_sample.py","templates/case_page.html","templates/CHALLENGE_CARD.md","templates/PROMPT_PAIR.md","references/INPUTS_CONFLICTS.md",
    "references/REUSE.md","references/INTAKE.md","references/ANALYSIS.md",
    "templates/INTAKE_TEMPLATE.md","templates/CASE_BRIEF_TEMPLATE.md",
    "templates/DATA_CASE_TEMPLATE.md","templates/NONDATA_CASE_TEMPLATE.md",
    "scripts/route_case.py","scripts/case_maturity.py","scripts/profile_tabular.py",
    "scripts/scaffold_case.py","scripts/build_client_request.py","scripts/run_benchmarks.py",
    "benchmarks/golden_cases.json","benchmarks/QUALITATIVE_CHECKLIST.md",
    "schemas/case_brief.schema.json",
    "references/data/design-principles.md",
    "references/data/guide.md",
    "references/data/pitfalls.md",
    "references/data/teaching-package.md",
    "references/ledger/guide.md",
    "references/ledger/ledger-patterns.md",
    "references/研发与带教.md",
    "scripts/data/build_dashboard_sample.py",
    "scripts/data/build_sample.py",
    "scripts/data/gen_dataset_template.py",
    "scripts/ledger/build_html.py",
    "scripts/ledger/build_sample.py",
    "scripts/ledger/build_xlsx.py",
    "scripts/ledger/gen_ledger_data.py",
    "scripts/ledger/template.html",
    "tests/test_modules.py",
]
root=Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).resolve().parents[1])
if list(root.rglob("SKILL.md")) != [root/"SKILL.md"]:
    raise SystemExit("只允许根目录存在一个 SKILL.md")
missing=[x for x in REQUIRED if not (root/x).exists()]
if missing:
    print("MISSING:")
    print("\n".join(missing))
    raise SystemExit(1)
print(f"PASS: package complete ({len(REQUIRED)} required files)")
