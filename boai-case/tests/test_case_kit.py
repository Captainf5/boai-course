"""Check teaching deliverables without touching existing case folders."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class CaseKitTests(unittest.TestCase):
    def test_files_are_separate_and_repeatable(self):
        with tempfile.TemporaryDirectory() as workspace:
            for kind in ("data", "nondata", "mixed"):
                with self.subTest(kind=kind):
                    cmd = [sys.executable, str(ROOT / "scripts/scaffold_case.py"),
                           kind, "--type", kind, "--out", workspace]
                    subprocess.run(cmd, capture_output=True, check=True)
                    root = Path(workspace) / kind
                    def read(rel):
                        return (root / rel).read_text(encoding="utf-8")
                    student = root / "02_学员版"
                    self.assertEqual([p.name for p in student.iterdir()], ["任务卡.md"])
                    for hidden in ("参考结果", "完整提示词", "变题待发", "双版提示词", "复测记录"):
                        self.assertNotIn(hidden, read("02_学员版/任务卡.md"))
                    coach = read("03_教练版/案例开发卡.md")
                    for required in ("连续追问", "跨场景迁移", "多、定、同、重", "人", "⑧"):
                        self.assertIn(required, coach)
                    self.assertTrue((root / "03_教练版/变题待发.md").exists())
                    prompts = read("04_Prompt/双版提示词.md")
                    for required in ("课堂精简版", "课后完整版", "人", "两版一致性", "教学模拟"):
                        self.assertIn(required, prompts)
                    evidence = read("08_测试结果/课堂复测.md")
                    for required in ("正确项／应检项", "换人换材料", "复核人", "待测"):
                        self.assertIn(required, evidence)
                    files = [f for f in root.rglob("*") if f.is_file()]
                    for f in files:
                        with f.open("a", encoding="utf-8") as out:
                            out.write("保留原有填写内容\n")
                    before = {f: f.read_bytes() for f in files}
                    subprocess.run(cmd, capture_output=True, check=True)
                    self.assertEqual(before, {f:f.read_bytes() for f in root.rglob("*") if f.is_file()})


if __name__ == "__main__":
    unittest.main()
