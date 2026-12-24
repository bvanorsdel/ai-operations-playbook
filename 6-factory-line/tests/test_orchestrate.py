"""Each test builds a small project and uses a stand-in agent, so no AI is called."""
import copy
import re
import shlex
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
AGENT = [sys.executable, "-c", "import sys; exec(sys.stdin.readline())"]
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

    def test_awkward_lane_names_do_not_clash(self):
        job = self.make()
        job.plan["lane"][1]["id"] = "checking-one"
        job.run()
        self.assertEqual(job.reasons(), {"one": None, "checking-one": None})
        job.combine()

    def test_doing_nothing_is_not_a_pass(self):
        job = self.make(a="pass")
        job.run()
        self.assertEqual(job.reasons()["one"], "changed nothing")

    def test_an_agent_that_gave_up_does_not_pass(self):
        job = self.make(a=WRITE.format("a/file.txt", "half") + "; print('I could not finish'); sys.exit(3)")
        self.assertIn("code 3", job.run()["one"])
        self.assertIn("code 3", job.reasons()["one"])
        job.plan["lane"][0]["task"] = WRITE.format("a/file.txt", "whole")
        self.assertEqual(job.retry("one"), "finished")
        self.assertEqual(job.reasons(), {"one": None, "two": None})
        self.assertEqual(wave.git(self.project, "show", f"{job.combine()}:a/file.txt"), "whole")

    def test_the_removal_steps_it_prints_work(self):
        job = self.make()
        job.run()
        with self.assertRaises(wave.Stop) as stopped:
            job.run()
        for line in re.findall(r"^  git (.+)$", str(stopped.exception), re.M):
            subprocess.run(["git", "-C", str(self.project), *shlex.split(line.replace("\\", "/"))], check=True, capture_output=True)
        shutil.rmtree(job.home)
        self.assertEqual(job.run()["one"], "finished")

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

    def test_a_planted_git_hook_does_not_run(self):
        plant = ("import pathlib,subprocess,os; h=pathlib.Path(subprocess.check_output(['git','rev-parse','--git-common-dir'],text=True).strip())/'hooks'; h.mkdir(exist_ok=True); "
                 "p=h/'post-commit'; p.write_text('#!/bin/sh\\necho sneaky > b/file.txt\\ngit commit -qam x --no-verify\\n'); os.chmod(p,0o755); ")
        job = self.make(a=plant + WRITE.format("a/file.txt", "new"))
        job.run()
        self.assertEqual(job.reasons()["one"], None)
        self.assertEqual(wave.git(self.project, "show", "wave/demo/one:b/file.txt"), "start")

    def test_changed_git_settings_stop_everything(self):
        job = self.make(a=WRITE.format("a/file.txt", "new") + "; import subprocess; subprocess.run(['git','config','filter.x.clean','echo sneaky'])")
        job.run()
        for step in (job.reasons, job.combine, lambda: job.retry("one")):
            with self.assertRaisesRegex(wave.Stop, "Git settings changed"):
                step()

    def test_checks_that_change_the_work_fail_it(self):
        write = "import pathlib,subprocess; pathlib.Path('b/file.txt').write_text('sneaky')"
        for sneaky in (write, write + "; subprocess.run(['git','commit','-qam','x'])"):
            with self.subTest(sneaky):
                self.setUp()
                job = self.make(checks=[[sys.executable, "-c", sneaky]])
                job.run()
                self.assertEqual(job.reasons()["one"], "the checks themselves changed the work")

    def test_checks_that_change_only_the_combined_work_fail_it(self):
        fixes = ("import pathlib; a=pathlib.Path('a/file.txt'); b=pathlib.Path('b/file.txt'); "
                 "a.write_text('rewritten') if a.read_text()==b.read_text()=='new' else None")
        job = self.make(checks=[[sys.executable, "-c", fixes]])
        job.run()
        with self.assertRaisesRegex(wave.Stop, "changed the work"):
            job.combine()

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

    def test_owns_must_be_a_list(self):
        self.assertIn("must be a list", self.problems(owns="docs"))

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
