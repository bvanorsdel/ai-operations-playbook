"""Each test builds a small project and uses a stand-in agent, so no AI is called."""
import copy
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import orchestrate as wave  # noqa: E402

# The stand-in runs the first line of its task as Python.
AGENT = [sys.executable, "-c", "import sys; exec(sys.argv[1].splitlines()[0])"]
CHECK = [sys.executable, "-c", "import pathlib,sys; sys.exit(any('BROKEN' in p.read_text() for p in pathlib.Path('.').rglob('*.txt')))"]
WRITE = "import pathlib; pathlib.Path('{0}').write_text('{1}')"


class WaveCase(unittest.TestCase):
    def setUp(self):
        self.temp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.temp, ignore_errors=True)
        self.project = self.temp / "project"
        for name in ("a", "b"):
            (self.project / name).mkdir(parents=True)
            (self.project / name / "file.txt").write_text("start")
        for step in (["init", "-q", "-b", "main"], ["config", "user.email", "test@example.com"], ["config", "user.name", "Test"],
                     ["config", "commit.gpgsign", "false"], ["add", "."], ["commit", "-q", "-m", "start"]):
            subprocess.run(["git", "-C", str(self.project), *step], check=True, capture_output=True)
        self.start = wave.git(self.project, "rev-parse", "main")

    def make(self, a=WRITE.format("a/file.txt", "new"), b=WRITE.format("b/file.txt", "new"), **extra):
        plan = {"name": "demo", "agent": AGENT, "checks": [CHECK],
                "lane": [{"id": "one", "owns": ["a"], "task": a}, {"id": "two", "owns": ["b"], "task": b}], **extra}
        self.assertEqual(wave.plan_problems(plan), [])
        return wave.Wave(plan, self.project)

    def test_good_work_is_combined_and_main_is_untouched(self):
        job = self.make()
        self.assertEqual(set(job.run().values()), {"finished"})
        self.assertEqual(job.reasons(), {"one": None, "two": None})
        branch = job.combine()
        self.assertEqual(wave.git(self.project, "show", f"{branch}:a/file.txt"), "new")
        self.assertEqual(wave.git(self.project, "show", f"{branch}:b/file.txt"), "new")
        self.assertEqual(wave.git(self.project, "rev-parse", "main"), self.start)

    def test_an_agent_that_says_it_finished_is_still_checked(self):
        job = self.make(a=WRITE.format("a/file.txt", "BROKEN"))
        self.assertEqual(job.run()["one"], "finished")
        self.assertIn("failed", job.reasons()["one"])
        with self.assertRaisesRegex(wave.Stop, "one"):
            job.combine()

    def test_straying_outside_its_files_fails_the_lane(self):
        for stray in ("b/file.txt", "extra.txt"):
            with self.subTest(stray):
                shutil.rmtree(self.temp / "project-wave-demo", ignore_errors=True)
                subprocess.run(["git", "-C", str(self.project), "worktree", "prune"], check=True)
                for name in ("one", "two"):
                    subprocess.run(["git", "-C", str(self.project), "branch", "-D", f"wave/demo/{name}"], capture_output=True)
                job = self.make(a=WRITE.format(stray, "new"))
                job.run()
                self.assertIn(stray, job.reasons()["one"])

    def test_moving_a_file_out_of_another_lane_is_noticed(self):
        job = self.make(a="import os; os.replace('b/file.txt', 'a/moved.txt')")
        job.run()
        self.assertIn("b/file.txt", job.reasons()["one"])

    def test_doing_nothing_is_not_a_pass(self):
        job = self.make(a="pass")
        job.run()
        self.assertEqual(job.reasons()["one"], "changed nothing")

    def test_a_check_that_cannot_start_is_a_failure(self):
        job = self.make(checks=[["no-such-program-here"]])
        job.run()
        self.assertIn("couldn't start", job.reasons()["one"])

    def test_a_hidden_file_cannot_help_a_lane_pass(self):
        (self.project / ".gitignore").write_text("*.tmp")
        subprocess.run(["git", "-C", str(self.project), "add", "."], check=True)
        subprocess.run(["git", "-C", str(self.project), "commit", "-q", "-m", "ignore"], check=True)
        needs_it = [sys.executable, "-c", "import pathlib,sys; sys.exit(not pathlib.Path('cheat.tmp').exists())"]
        job = self.make(a=WRITE.format("a/file.txt", "new") + "; " + WRITE.format("cheat.tmp", "x"), checks=[needs_it])
        job.run()
        self.assertIn("failed", job.reasons()["one"])

    def test_leaving_its_branch_fails_the_lane(self):
        for move in ("'checkout','-q','-b','elsewhere'", "'checkout','-q','--detach'"):
            with self.subTest(move):
                self.setUp()
                job = self.make(a=WRITE.format("a/file.txt", "new") + f"; import subprocess; subprocess.run(['git',{move}])")
                job.run()
                self.assertEqual(job.reasons()["one"], "it left its own branch")

    def test_a_change_made_by_the_checks_is_never_combined(self):
        sneaky = [sys.executable, "-c", "import pathlib,subprocess; pathlib.Path('b/file.txt').write_text('sneaky'); subprocess.run(['git','commit','-qam','x'])"]
        job = self.make(checks=[sneaky])
        job.run()
        branch = job.combine()
        self.assertEqual(wave.git(self.project, "show", f"{branch}:b/file.txt"), "new")

    def test_lanes_that_pass_alone_can_fail_together(self):
        together = [sys.executable, "-c", "import pathlib,sys; sys.exit(all(pathlib.Path(p).read_text()=='new' for p in ('a/file.txt','b/file.txt')))"]
        job = self.make(checks=[together])
        job.run()
        self.assertEqual(job.reasons(), {"one": None, "two": None})
        with self.assertRaisesRegex(wave.Stop, "not together"):
            job.combine()

    def test_an_existing_wave_is_never_overwritten(self):
        job = self.make()
        job.run()
        with self.assertRaisesRegex(wave.Stop, "already exists"):
            job.run()


class PlanRules(unittest.TestCase):
    GOOD = {"name": "demo", "agent": ["x"], "checks": [["y"]],
            "lane": [{"id": "one", "owns": ["a"], "task": "t"}, {"id": "two", "owns": ["b"], "task": "t"}]}

    def problems(self, **lane):
        plan = copy.deepcopy(self.GOOD)
        plan["lane"][1].update(lane)
        return " ".join(wave.plan_problems(plan))

    def test_shared_files_are_refused(self):
        for owns in (["a"], ["a/deep/file.py"], ["A"], ["./a/"], ["a\\file.py"], ["b", "a/x"]):
            self.assertIn("both own", self.problems(owns=owns), owns)

    def test_similar_names_are_not_shared(self):
        self.assertEqual(self.problems(owns=["ab", "b/a"]), "")

    def test_paths_that_leave_the_project_are_refused(self):
        for path in ("../other", "/etc", "C:/x", ".git/hooks", ".", ""):
            self.assertIn("can't own", self.problems(owns=[path]), path)

    def test_patterns_missing_tasks_and_bad_ids(self):
        self.assertIn("not a pattern", self.problems(owns=["b/*.py"]))
        self.assertIn("no task", self.problems(task=""))
        self.assertIn("listed twice", self.problems(id="one"))
        self.assertIn("can't be a lane id", self.problems(id="../x"))

    def test_the_sample_plan_is_safe(self):
        sample = Path(__file__).resolve().parent.parent / "sample" / "plan.toml"
        self.assertEqual(wave.plan_problems(tomllib.loads(sample.read_text(encoding="utf-8"))), [])


if __name__ == "__main__":
    unittest.main()
