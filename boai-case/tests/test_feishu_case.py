"""Offline tests for the four Feishu case layouts and staged release."""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("casepage", ROOT / "scripts/feishu_case.py")
page = importlib.util.module_from_spec(spec)
spec.loader.exec_module(page)


class FeishuCaseTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        subprocess.run([sys.executable, str(ROOT / "scripts/build_sample.py"), "--out", str(self.base)],
                       check=True, capture_output=True)
        self.file = self.base / "case.json"
        self.case = json.loads(self.file.read_text(encoding="utf-8"))

    def test_ready_and_edit_safe(self):
        self.assertEqual(page.build(self.file), 5)
        self.assertEqual(page.build(self.file, check=True), 5)
        card = self.base / "教练卡.md"
        card.write_text("讲师自有修改", encoding="utf-8")
        with self.assertRaises(ValueError):
            page.build(self.file)
        self.assertEqual(card.read_text(encoding="utf-8"), "讲师自有修改")

    def test_templates_are_not_deliverables(self):
        for k, v in [("short","【角色】"), ("compare",[]), ("steps",[]),
                     ("full",self.case["short"]), ("answer",""), ("assets",[]),
                     ("input",self.case["output"]), ("challenge","待填写")]:
            with self.subTest(field=k), self.assertRaises(ValueError):
                page.validate(dict(self.case, **{k:v}), self.base)

    def test_missing_or_outside_resource(self):
        for rel in ("../external.txt", "missing.txt", "https://example.org/data"):
            c = copy.deepcopy(self.case)
            c["assets"][0][1] = rel
            with self.subTest(path=rel), self.assertRaises(ValueError):
                page.validate(c, self.base)

    def test_three_distinct_followups(self):
        pairs = self.case["followups"]
        self.assertEqual(len(pairs), 3)
        docs = page.render(self.case)
        for i, (question, answer) in enumerate(pairs, 1):
            for fn in ("案例讲义.md", "案例讲义.html", "教练卡.md"):
                self.assertIn(f"追问{i}", docs[fn])
                self.assertIn(question, docs[fn])
                self.assertIn(answer, docs[fn])
            self.assertNotIn(question, docs["首轮任务.md"])
        for bad in (pairs[:2], pairs + [["第4问？", "答案"]],
                    pairs[:2]+[["  "+pairs[0][0].replace("？", " ?"), "另一个答复"]],
                    pairs[:2]+[["还有哪些情况？", pairs[0][1]]],
                    pairs[:2]+[["只写陈述句", "先找记录"]]):
            with self.subTest(rows=bad), self.assertRaises(ValueError):
                page.validate(dict(self.case, followups=bad), self.base)

    def test_pk_is_optional_and_separate(self):
        name = "分级PK.md"
        with self.assertRaises(ValueError):
            page.build(self.file, check=True, pk=True)
        self.assertFalse((self.base/name).exists())
        self.assertEqual(page.build(self.file), 5)
        self.assertFalse((self.base/name).exists())
        with self.assertRaises(ValueError):
            page.build(self.file, check=True, pk=True)
        self.assertEqual(page.build(self.file, pk=True), 6)
        self.assertEqual(page.build(self.file, pk=True, check=True), 6)
        content = (self.base/name).read_text(encoding="utf-8")
        for item in ("每组至少提交3份作业", "混选", "1份代表作", "现场运行", "同伴",
                     "最佳实践奖", "最佳创新奖", "15分钟", "30分钟", "每组5分钟",
                     "Skill", "岗位专家", "多维表格", "妙搭", "WorkBuddy"):
            self.assertIn(item, content)
        scores = [int(row.split("|")[2].strip()) for row in content.splitlines()
                  if row.startswith("|") and row.split("|")[2].strip().isdigit()]
        self.assertEqual(scores, [30,25,20,15,10])
        self.assertEqual(sum(scores), 100)
        self.assertNotIn(self.case["answer"], content)
        self.assertNotIn("分级PK", (self.base/"首轮任务.md").read_text(encoding="utf-8"))
        (self.base/name).write_text("保留讲师调整", encoding="utf-8")
        with self.assertRaises(ValueError):
            page.build(self.file, pk=True)
        self.assertEqual((self.base/name).read_text(encoding="utf-8"), "保留讲师调整")

    def test_order_and_table_shapes(self):
        for layout, header in (("report","输出物"), ("dashboard","演示精简版"),
                               ("skill","参考指令"), ("flow","实操演示")):
            c = dict(self.case,kind=layout,pains=["分散","冲突"])
            if layout=="dashboard":
                c = copy.deepcopy(c)
                with self.assertRaises(ValueError):
                    page.validate(c, self.base)
                (self.base/"demo.html").write_text("<p>可读的本地看板</p>",encoding="utf-8")
                c["assets"].append(["成品","demo.html","看板"])
            page.validate(c, self.base)
            docs = page.render(c)
            body = docs["案例讲义.md"]
            self.assertIn(header, body)
            self.assertLess(body.index("适用场景"),body.index("Before 😭"))
            self.assertLess(body.index("Before 😭"),body.index("想要同款指令？"))
            self.assertLess(body.index("想要同款指令？"),body.index("小提示"))
            self.assertIn(c["answer"],docs["教练卡.md"])
            for name in ("首轮任务.md","变题待发.md","案例讲义.html"):
                self.assertNotIn(c["answer"],docs[name])

    def test_delay_receipt_and_new_material(self):
        c=copy.deepcopy(self.case)
        for label in ("后发","变题"):
            name=label+"-new.txt"
            (self.base/name).write_text("样例",encoding="utf-8")
            c["assets"].append([label,name,label+"材料"])
        page.validate(c, self.base)
        files=page.render(c)
        self.assertNotIn("-new.txt",files["首轮任务.md"])
        self.assertIn("后发-new.txt",files["案例讲义.md"])
        self.assertNotIn("变题-new.txt",files["案例讲义.md"])
        self.assertIn("变题-new.txt",files["变题待发.md"])


if __name__ == "__main__":
    unittest.main()
