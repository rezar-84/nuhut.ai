"""NUHT-085: launch_check.py fails on an incomplete marketing record, and the installer
offers the skill only to a project that is marketed or measured."""

import datetime
import os
import re
import subprocess
import sys
import tempfile
import unittest

import _paths

sys.path.insert(0, _paths.ROOT)
import install  # noqa: E402

SCRIPT = os.path.join(_paths.ROOT, "optional", "skills", "sdlc-marketing-setup", "launch_check.py")
TEMPLATE = os.path.join(_paths.ROOT, "template", "docs", "templates", "marketing-setup.md")
DAY = datetime.timedelta(days=1)


def filled(**change):
    """The real template, completed for an invented garden studio."""
    today = datetime.date.today()
    v = {"ads": "yes", "reason": "", "date": (today - 2 * DAY).isoformat(),
         "method": "real device", "excluded": "no", "systems": "First-party system | Standard system",
         "rows": ["Phone tap | 6 | 6 | 6", "Form sent | 4 | 4 | 4"], "cap": "700",
         "campaigns": ["EGS \\| SRCH \\| Garden-Design | 20 | %s | %s | 200"
                       % (today + DAY, today + 30 * DAY)]}
    v.update(change)
    with open(TEMPLATE, encoding="utf-8") as handle:
        text = handle.read()

    def put(old, new):
        nonlocal text
        assert text.count(old) == 1, "template changed: %r" % old
        text = text.replace(old, new)

    put("| Runs ads | _(yes or no)_ |", "| Runs ads | %s |" % v["ads"])
    put("_(leave blank when there are two)_", v["reason"])
    put("| Date | |", "| Date | %s |" % v["date"])
    put("_(`real device`; an intercepted or simulated request does not count)_", v["method"])
    put("| Device | |", "| Device | Test phone |")
    put("_(must be no)_", v["excluded"])
    columns = v["systems"].count("|") + 3
    put("| Action | Sent | First-party system | Standard system |\n| --- | --- | --- | --- |\n| | | | |",
        "\n".join(["| Action | Sent | %s |" % v["systems"], "|" + " --- |" * columns]
                  + ["| %s |" % row for row in v["rows"]]))
    put("| Monthly cap | |", "| Monthly cap | %s |" % v["cap"])
    put("| | | | _(date, or `none`)_ | |", "\n".join("| %s |" % row for row in v["campaigns"]))
    return text.replace("- [ ]", "- [x]")


class LaunchCheck(unittest.TestCase):
    def run_check(self, text):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "marketing-setup.md")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(text)
            p = subprocess.run([sys.executable, SCRIPT, path], stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, universal_newlines=True)
        return p.returncode, p.stdout

    def passes(self, text):
        code, out = self.run_check(text)
        self.assertEqual(code, 0, out)

    def fails(self, text, message):
        """Exactly one problem, and the expected one."""
        code, out = self.run_check(text)
        self.assertEqual(code, 1, out)
        self.assertEqual(out.count("FAIL  "), 1, out)
        self.assertIn(message, out)

    def days(self, n):
        return (datetime.date.today() + n * DAY).isoformat()

    def test_complete_record_passes(self):
        self.passes(filled())

    def test_blank_template_fails(self):
        with open(TEMPLATE, encoding="utf-8") as handle:
            code, out = self.run_check(handle.read())
        self.assertEqual(code, 1)
        self.assertIn("no test is on record", out)

    def test_missing_file_is_not_a_pass(self):
        p = subprocess.run([sys.executable, SCRIPT, "/nonexistent/marketing-setup.md"],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(p.returncode, 2)

    def test_arrival_test_age(self):
        self.passes(filled(date=self.days(-7)))
        self.fails(filled(date=self.days(-8)), "8 days old")
        self.fails(filled(date=self.days(1)), "in the future")
        self.fails(filled(date=""), "no test is on record")
        self.fails(filled(date="19/12/2026"), "not a YYYY-MM-DD date")

    def test_only_a_real_device_counts(self):
        self.fails(filled(method="intercepted"), "must be 'real device'")
        self.fails(filled(method="not a real device"), "must be 'real device'")
        self.fails(filled(excluded="yes"), "Excluded as internal traffic")

    def test_every_event_must_arrive_in_every_system(self):
        self.fails(filled(rows=["Phone tap | 6 | 6 | 3", "Form sent | 4 | 4 | 4"]),
                   "Standard system received 3 of 6")
        self.fails(filled(rows=["Phone tap | 6 | 6 | missing", "Form sent | 4 | 4 | 4"]),
                   "no number for Standard system")
        self.fails(filled(rows=["Phone tap | 5 | 5 | 10", "Form sent | 5 | 5 | 5"]), "counted twice")
        self.fails(filled(rows=["Phone tap | 5 | 5 | 5", "Form sent | 4 | 4 | 4"]), "9 events sent")

    def test_one_system_needs_a_reason_when_ads_run(self):
        one = {"systems": "First-party system", "rows": ["Phone tap | 10 | 10"]}
        self.fails(filled(**one), "one analytics system")
        self.passes(filled(reason="privacy decision", **one))

    def test_budgets(self):
        self.passes(filled(cap="608"))          # 20 a day x 30.4
        self.fails(filled(cap="607.99"), "over the cap")
        self.fails(filled(cap="1.500"), "plain number")

    def test_stop_limit_must_be_reachable(self):
        row = "Garden | 20 | %s | %s | 200"
        self.passes(filled(campaigns=[row % (self.days(1), self.days(10))]))   # 10 days
        self.fails(filled(campaigns=[row % (self.days(1), self.days(9))]), "takes 10 days to reach")
        self.passes(filled(campaigns=[row % (self.days(1), "none")]))
        self.fails(filled(campaigns=["Garden | 20 | %s | none | " % self.days(1)]), "stop limit")

    def test_checklists(self):
        text = filled()
        for item in ("The four consent cases", "Every campaign was created paused"):
            self.fails(text.replace("- [x] " + item, "- [ ] " + item), "not ticked: " + item)
        dropped = re.sub(r"- \[x\] Every campaign was created paused.*\n", "", text)
        self.fails(dropped, "9 of 10")

    def test_a_site_without_ads_skips_only_the_ads_parts(self):
        text = filled(ads="no", cap="", campaigns=[" | | | | "]).replace(
            "- [x] Every campaign", "- [ ] Every campaign")
        self.passes(text)
        self.fails(text.replace("- [x] The four consent", "- [ ] The four consent"), "not ticked")
        self.fails(filled(ads=""), "must be yes or no")

    def test_item_counts_match_the_template(self):
        with open(TEMPLATE, encoding="utf-8") as handle:
            template = handle.read()
        with open(SCRIPT, encoding="utf-8") as handle:
            script = handle.read()
        for title, name in (("Ready to launch", "READY_ITEMS"), ("Ready for ads", "ADS_ITEMS")):
            body = template.split("## %s\n" % title)[1].split("\n## ")[0]
            self.assertIn("%s = %d\n" % (name, body.count("- [ ]")), script)


class InstallerFact(unittest.TestCase):
    def skills(self, types):
        w = install.Wizard.__new__(install.Wizard)
        w.a, w.explicit, w.det = {"multilingual": False}, set(), install.Detected()
        w.o = type("O", (), {"want_skills": True})()
        install.after_types(w, types)
        return w.chosen_skills()

    def test_public_site_with_a_goal_gets_the_skill(self):
        self.assertIn("sdlc-marketing-setup", self.skills([2]))
        self.assertIn("sdlc-marketing-setup", self.skills([1, 11]))

    def test_other_projects_do_not(self):
        for types in ([1], [3], [4], [6], [8], [11], [12]):
            self.assertNotIn("sdlc-marketing-setup", self.skills(types), str(types))


if __name__ == "__main__":
    unittest.main()
