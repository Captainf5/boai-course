"""Regression checks for the coach-led workshop workflow."""
from pathlib import Path
import re
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
STEPS = "问 → 做 → 晒 → 悟 → 变 → 留"
METHOD = "一战六步教学法.md"


class WorkshopTests(unittest.TestCase):
    def test_method_and_mobile(self):
        for path in (METHOD, "SKILL.md", "WORKFLOW.md", "CHECKLIST.md",
                     "mobile/博AI课纲-手机核心规则包.md", "mobile/博AI课纲-手机加载包.md"):
            text = (ROOT / path).read_text(encoding="utf-8")
            self.assertIn(STEPS, text, path)
            self.assertIn("50%", text, path)
            self.assertIn("短视频", text, path)
            self.assertNotRegex(text, r"大展[宏鸿]图|先讲案例后实操|模块1 固定讲")
        method = (ROOT / METHOD).read_text(encoding="utf-8")
        self.assertEqual(re.findall(r"^\| (.) \|", method, re.M), STEPS.split(" → "))
        self.assertIn("一鱼多吃", method)

    def test_coach_card_time_and_reuse(self):
        example = (ROOT / "EXAMPLES.md").read_text(encoding="utf-8").split("## 7. ")[1]
        self.assertEqual(re.findall(r"^\| (.) \|", example, re.M), STEPS.split(" → "))
        times = re.findall(r"(\d+)/(\d+)", example.split("60分钟示例")[1].split("分钟。")[0])
        self.assertEqual(len(times), 6)
        teacher, learners = (sum(map(int, column)) for column in zip(*times))
        self.assertEqual(teacher + learners, 60)
        self.assertLessEqual(teacher, learners)
        self.assertIn(f"讲师{teacher}分钟，学员{learners}分钟", example)
        self.assertIn("同伴换月重跑", example)

    def test_releases(self):
        for name in ("boai-kegang", "boai-kegang-authoring"):
            with zipfile.ZipFile(ROOT / "releases" / (name + ".zip")) as package:
                for item in package.namelist():
                    self.assertNotRegex(item, "大展[宏鸿]图")
                source = package.read("boai-kegang/" + METHOD).decode("utf-8")
                self.assertIn(STEPS, source)
