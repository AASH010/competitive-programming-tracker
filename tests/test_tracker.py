import json, shutil, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import forms, main, organize, report


def sub(cid, index, name, verdict="OK", kind="PRACTICE", t=1):
    return {"creationTimeSeconds": t, "relativeTimeSeconds": 600, "verdict": verdict,
            "author": {"participantType": kind},
            "problem": {"contestId": cid, "index": index, "name": name, "rating": 800, "tags": ["math"]}}


class FakeApi:
    subs = [sub(4, "A", "Watermelon", "WRONG_ANSWER", t=1), sub(4, "A", "Watermelon", t=2),
            sub(9, "B", "Demo", kind="CONTESTANT", t=3)]

    def get(self, method, **_):
        return {"user.info": [{"handle": "tester", "rating": 900, "maxRating": 900}],
                "user.status": self.subs, "user.rating": [],
                "contest.list": [{"id": 9, "name": "Round (Div. 3)"}],
                "problemset.problems": {"problems": []}}[method]


class TrackerTests(unittest.TestCase):
    def test_blank_is_not_no(self):
        answers = forms.parse("Did I use AI? Yes / No\nAI Usage Level (0-10):")
        self.assertIsNone(forms.yes_no(answers["Did I use AI"]))
        self.assertIsNone(forms.ai_level(answers))

    def test_identification(self):
        self.assertEqual(organize.parse_filename("B. Three Piles-div3"), ("B", "threepiles"))
        self.assertEqual(organize.parse_filename("eslam A Laptops"), ("A", "laptops"))
        same = {k: {"name": "X", "index": "A"} for k in ("1A", "2A")}
        self.assertIsNone(organize.identify("A. X", same, {})[0])

    def test_estimate(self):
        self.assertIsNone(report.estimate(None, 0, [])["value"])
        self.assertEqual(report.estimate(900, 6, [])["value"], 900)
        self.assertEqual(report.rank(884), "Newbie")

    def test_pipeline_preserves_answers(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT / "templates", root / "templates")
            (root / "inbox").mkdir()
            (root / "data").mkdir()
            (root / "inbox/A. Watermelon.py").write_text("print(1)\n")
            (root / "config.json").write_text('{"handle": "tester"}')
            (root / "README.md").write_text("<!--CF:START-->\n<!--CF:END-->\n")
            main.run(root, FakeApi())
            review = root / "training/800/4A/review.md"
            self.assertTrue((review.parent / "solution.py").exists())
            self.assertTrue((root / "contests/Div. 3/9/B").is_dir())
            review.write_text(review.read_text().replace("Did I use AI? Yes / No", "Did I use AI? No"))
            edited = review.read_text()
            main.run(root, FakeApi())
            self.assertEqual(review.read_text(), edited)
            self.assertEqual(len(list(review.parent.glob("solution*.py"))), 1)
            problems = json.loads((root / "data/problems.json").read_text())
            self.assertEqual(problems["4A"]["failed"], ["WRONG_ANSWER"])
            self.assertIn("Independent: 1", (root / "DIAGNOSIS.md").read_text())


if __name__ == "__main__":
    unittest.main()
