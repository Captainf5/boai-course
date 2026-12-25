"""Regression checks for one entry and the three teaching modules."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def cli(*parts):
    return subprocess.run([sys.executable, *map(str, parts)], cwd=ROOT, check=True,
                          capture_output=True, encoding="utf-8").stdout


class CaseModuleTests(unittest.TestCase):
    def test_one_entry(self):
        self.assertEqual(list(ROOT.rglob("SKILL.md")), [ROOT/"SKILL.md"])
        self.assertIn("name: boai-case", (ROOT/"SKILL.md").read_text(encoding="utf-8"))
        for name in ("data", "ledger"):
            self.assertTrue((ROOT/"references"/name/"guide.md").is_file())

    def test_result_decides_module(self):
        requests = [
            ("招聘漏斗转化率看板", "data"), ("逐人面试跟进台账", "ledger"),
            ("绩效面谈提纲", "general"), ("报名去重与补录", "ledger"),
            ("合同台账的月度趋势分析", "data"), ("招聘回执对账差异清单", "ledger"),
            ("基于履历的面试追问清单", "general"), ("培训评价汇总简报", "data"),
        ]
        with tempfile.TemporaryDirectory() as td:
            f = Path(td)/"案例描述.json"
            for output, module in requests:
                with self.subTest(output=output):
                    f.write_text(json.dumps(dict(case_name="招聘台账", expected_output=output,
                                                 file_types=[".xlsx"])), encoding="utf-8")
                    res = json.loads(cli("scripts/route_case.py", f))
                    self.assertEqual(res["module"], module)
                    self.assertIn("case_type", res)

    def test_four_offline_examples(self):
        with tempfile.TemporaryDirectory() as td:
            for kind, mode in (("skill", "general"), ("report", "data"),
                               ("dashboard", "data"), ("flow", "ledger")):
                with self.subTest(kind=kind):
                    dest = Path(td)/("练习 "+kind)
                    cli("scripts/build_sample.py", "--kind", kind, "--out", dest)
                    brief = dest/"case.json"
                    record = json.loads(brief.read_text(encoding="utf-8"))
                    self.assertEqual((record["kind"], record["mode"]), (kind, mode))
                    self.assertEqual(len(record["followups"]), 3)
                    self.assertTrue(all((dest/rel).is_file() for _,rel,_ in record["assets"]))
                    options = ["--pk"] if mode == "ledger" else []
                    cli("scripts/feishu_case.py", brief, *options)
                    cli("scripts/feishu_case.py", brief, *options, "--check")
                    self.assertEqual((dest/"分级PK.md").exists(), bool(options))
                    first = (dest/"首轮任务.md").read_text(encoding="utf-8")
                    for q, a in record["followups"]:
                        self.assertNotIn(q, first)
                        for name in ("案例讲义.md", "案例讲义.html", "教练卡.md"):
                            content = (dest/name).read_text(encoding="utf-8")
                            self.assertIn(q, content)
                            self.assertIn(a, content)
                    self.assertNotIn(record["answer"], first)
