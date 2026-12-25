#!/usr/bin/env python3
import argparse, re
from pathlib import Path

DIRS = [
    "00_场景与Brief",
    "01_原始资料",
    "02_学员版",
    "03_教练版",
    "04_Prompt",
    "05_Skill_Workflow",
    "06_HTML_自动化",
    "07_PPT",
    "08_测试结果",
]

def safe(s):
    return re.sub(r'[\\/:*?"<>|]+', '_', s).strip()

def main():
    p = argparse.ArgumentParser()
    p.add_argument("name")
    p.add_argument("--type", choices=["data", "nondata", "mixed", "general", "ledger"], default="mixed")
    p.add_argument("--out", default=".")
    args = p.parse_args()
    root = Path(args.out) / safe(args.name)
    root.mkdir(parents=True, exist_ok=True)
    for d in DIRS:
        (root / d).mkdir(exist_ok=True)
    brief = root / "00_场景与Brief" / "README.md"
    def add(target, content):
        if not target.exists():
            with target.open("x", encoding="utf-8") as stream:
                stream.write(content)
    add(brief, f"# {args.name}\n\n- 案例类型：{args.type}\n- 一句话业务问题：\n- 标的物：\n- 对标物：\n- 最终业务产物：\n")
    template = Path(__file__).resolve().parents[1] / "templates" / "CHALLENGE_CARD.md"
    add(root / "03_教练版" / "案例开发卡.md", template.read_text(encoding="utf-8"))
    add(root / "02_学员版" / "任务卡.md",
        f"# {args.name}\n\n## 首轮任务\n\n## 材料与边界\n\n## 交付与验收\n\n## 我的初判与依据\n")
    add(root / "03_教练版" / "变题待发.md",
        "# 第二轮材料\n\n先留首稿。只写新增条件、待替换材料与复测任务，参考结果放教练卡。\n")
    prompts = template.with_name("PROMPT_PAIR.md")
    add(root / "04_Prompt" / "双版提示词.md", prompts.read_text(encoding="utf-8"))
    add(root / "08_测试结果" / "课堂复测.md",
        f"# {args.name}｜课堂复测\n\n"
        "仅登记实测。原做法与新做法使用相同输入和验收口径，等待与排障另列。\n\n"
        "| 轮次 | 输入版本 | 用时 | 正确项／应检项 | 漏项与返工 | 证据及复核人 |\n"
        "| --- | --- | --- | --- | --- | --- |\n"
        "| 原做法 | | | | | |\n| 新做法 | | | | | |\n| 换人换材料 | | | | | |\n\n"
        "换岗迁移。新任务、保留规则、替换字段、停止条件与新验收。\n"
        "讲师主导、学员主动操作、等待排障分别计时，不重计。未测写待测。\n")
    print(root.resolve())
    print("仅创建备课底稿。完整案例请编写 case.json，生成实物后执行 feishu_case.py 和 --check。")

if __name__ == "__main__": main()
