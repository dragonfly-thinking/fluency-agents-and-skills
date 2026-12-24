"""The lesson pattern check passes a lesson that follows the pattern and reports each way of breaking it."""
import contextlib
import copy
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("course_check", ROOT / "scripts/check-course-materials.py")
course_check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(course_check)


def block(name, kind, slot, **data):
    return {"id": name, "type": kind, "slot": slot, "data": data}


GOOD = {"pages": [
    {"id": "home", "type": "overview", "title": "Welcome", "blocks": [
        {"id": "terms", "type": "glossary", "data": {"title": "Terms", "terms": [
            {"term": "Skill", "definition": "A method."}, {"term": "Prompt or brief", "definition": "A request."}]}}]},
    {"id": "lesson", "type": "guided-lesson", "title": "Skills", "outcome": "You’ll use a skill.",
     "data": {"headings": {"purpose": "What is a skill?", "understand": "How does a skill work?",
                           "ready": "Worked example · A review", "task": "Review a draft",
                           "check": "Check your review", "apply": "Apply it", "wrap": "Keep this"}},
     "blocks": [
         block("why", "text", "purpose", text="A **skill** is a method. The **brief** is your request."),
         block("ideas", "sections", "understand", items=[{"title": t, "text": "Text."} for t in ("One", "Two", "Three")]),
         block("start", "text", "ready", title="A review", text="Use `critical-review`."),
         block("steps", "steps", "task", items=[
             {"title": "Send it", "text": "Paste your draft first. Then copy the request below.", "prompt": "Review “this”."},
             {"title": "Read it", "text": "See “If it does not work” under **Apply it**."}]),
         block("ticks", "checklist", "check", items=["a", "b", "c"]),
         block("trouble", "sections", "apply", title="If it does not work",
               items=[{"title": "It is missing", "text": "Use “Spare instructions” in the Library."}]),
         block("keep", "list", "wrap", items=["a", "b", "c"]),
         block("spare", "text", "reference", title="A hidden title", text="Text."),
         block("role", "prompt", "reference", label="Spare instructions", text="Act as a reader. Go back to “Nowhere”."),
     ]}]}


class PatternTests(unittest.TestCase):
    def points(self, change=lambda lesson, blocks: None):
        course = copy.deepcopy(GOOD)
        lesson = course["pages"][1]
        change(lesson, {b["id"]: b["data"] for b in lesson["blocks"]})
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "course.json").write_text(json.dumps(course))
            return course_check.pattern(Path(folder))

    def test_a_lesson_that_follows_the_pattern_has_no_points(self):
        self.assertEqual(self.points(), [])

    def test_each_departure_is_reported_once(self):
        def set_heading(slot, text):
            return lambda lesson, blocks: lesson["data"]["headings"].update({slot: text})

        def set_text(name, text):
            return lambda lesson, blocks: blocks[name].update(text=text)

        def set_step(**values):
            return lambda lesson, blocks: blocks["steps"]["items"][0].update(values)

        def trouble(text):
            return lambda lesson, blocks: blocks["trouble"]["items"][0].update(text=text)

        cases = {
            "purpose heading": (set_heading("purpose", "About skills"), "“About skills”"),
            "understand heading": (set_heading("understand", "Skills at work"), "“Skills at work”"),
            "ready heading": (set_heading("ready", "Get started"), "“Get started”"),
            "task heading": (set_heading("task", ""), "the action the learner takes"),
            "check heading": (set_heading("check", "Results"), "“Results”"),
            "wrap heading": (set_heading("wrap", "Summary"), "“Summary”"),
            "outcome": (lambda lesson, blocks: lesson.update(outcome="Learn to use a skill."), "outcome"),
            "a fourth idea": (lambda lesson, blocks: blocks["ideas"]["items"].append({"title": "Four"}), "4 ideas"),
            "no kit skill": (set_text("start", "Use your own method."), "It names none"),
            "a second kit skill": (set_text("start", "Use `critical-review` and `/proofread`."), "critical-review, proofread"),
            "two ticks": (lambda lesson, blocks: blocks["ticks"]["items"].pop(), "2 ticks"),
            "no recovery": (lambda lesson, blocks: blocks["trouble"].update(title="Help"), "Apply it has no"),
            "four takeaways": (lambda lesson, blocks: blocks["keep"]["items"].append("d"), "4 takeaways"),
            "bold term": (set_text("why", "A **method** is reused."), "“method” is in bold"),
            "stale pointer": (trouble("Go back to **Set up**."), "“Set up”"),
            "stale See pointer": (trouble("See **Set up**."), "“Set up”"),
            "stale pointer in the outcome": (lambda lesson, blocks: lesson.update(outcome="You’ll follow “Old name”."), "“Old name”"),
            "stale quoted pointer": (trouble("Read the note under “Old heading”."), "“Old heading”"),
            "hidden Library title": (trouble("Use “A hidden title” in this Library."), "“A hidden title” in the Library"),
            "lesson heading sought in the Library": (trouble("Use “Check your review” in the Library."), "in the Library"),
            "copy then copy again": (set_step(text="Copy the key, then send the request below."), "copy the key"),
        }
        for name, (change, expected) in cases.items():
            with self.subTest(name):
                points = self.points(change)
                if name == "no recovery":  # the pointer to it goes stale as well
                    points = [p for p in points if "points to" not in p]
                self.assertEqual(len(points), 1, points)
                self.assertIn(expected, points[0])

    def test_a_moved_apply_heading_also_breaks_the_pointer_to_it(self):
        points = self.points(lambda lesson, blocks: lesson["data"]["headings"].update(apply="Your turn"))
        self.assertEqual(len(points), 2, points)

    def test_only_copying_something_other_than_the_prompt_is_reported(self):
        def copying(text):
            return lambda lesson, blocks: blocks["steps"]["items"][0].update(text=text, prompt="Copy the key under “Nowhere”.")
        for text in ("Work on a copy of the file.", "Copy the request below.", "Copy and send the message below.",
                     "Copy the request below and add it to your review.", "Copy the prompt. Then send it.",
                     "First, copy and send the next message in the same conversation."):
            with self.subTest(text):
                self.assertEqual(self.points(copying(text)), [])
        for text in ("Copy the key and send the request below.", "Then copy the review. Send the request below.",
                     "Save or copy the three lines.", "Copy the request below, then copy your checked handover.",
                     "Copy the key below and send the request.", "Before you open the new chat, copy your handover."):
            with self.subTest(text):
                self.assertEqual(len(self.points(copying(text))), 1)

    def test_a_tool_version_is_checked_too(self):
        def change(lesson, blocks):
            lesson["blocks"].append({"id": "tool", "type": "text", "slot": "task",
                                     "variants": {"claude": {"text": "Go back to **Nowhere**."}}})
        self.assertEqual(len(self.points(change)), 1)

    def test_a_message_for_a_tool_that_cannot_do_it_is_checked_too(self):
        def change(lesson, blocks):
            lesson["blocks"].append({"id": "tool", "type": "text", "slot": "task",
                                     "variants": {"copilot": {"unavailable": "Go back to “Nowhere”."}}})
        self.assertEqual(len(self.points(change)), 1)

    def test_each_tool_is_counted_on_its_own(self):
        def versions(claude, chatgpt):
            def change(lesson, blocks):
                keep = next(b for b in lesson["blocks"] if b["id"] == "keep")
                del keep["data"]
                keep["variants"] = {"claude": {"items": claude}, "chatgpt": {"items": chatgpt}}
            return change
        self.assertEqual(self.points(versions(["a", "b", "c"], ["d", "e", "f"])), [])
        self.assertEqual(self.points(versions(["a", "b", "c"], ["d", "e"])),
                         ["Skills: 2 takeaways, where there should be three"])

    def test_glossary_forms(self):
        for term, entry in (("AI agent", "Agent"), ("Agent", "AI agent"), ("permission", "Permissions"), ("tools", "Tool")):
            with self.subTest(term):
                course = copy.deepcopy(GOOD)
                course["pages"][0]["blocks"][0]["data"]["terms"].append({"term": entry})
                course["pages"][1]["blocks"][0]["data"]["text"] = f"A **{term}** helps."
                with tempfile.TemporaryDirectory() as folder:
                    (Path(folder) / "course.json").write_text(json.dumps(course))
                    self.assertEqual(course_check.pattern(Path(folder)), [])

    def test_a_control_in_an_app_is_not_a_pointer(self):
        def change(lesson, blocks):
            blocks["trouble"]["items"][0].update(text="Open **Settings**. You may also see **Computer use**.")
        self.assertEqual(self.points(change), [])

    def test_a_course_with_no_lessons_is_reported(self):
        self.assertEqual(len(self.points(lambda lesson, blocks: lesson.update(type="canvas"))), 1)

    def test_an_accepted_point_returns_when_its_wording_changes(self):
        point = "Skills: 2 ticks in the check, where the fewest is three"
        with mock.patch.object(course_check, "ACCEPTED", {point}):
            self.assertEqual(self.points(lambda lesson, blocks: blocks["ticks"]["items"].pop()), [])
            self.assertEqual(len(self.points(lambda lesson, blocks: blocks["ticks"].update(items=["a"]))), 1)


class CommandTests(unittest.TestCase):
    def run_command(self, copies, lessons):
        out = io.StringIO()
        with mock.patch.object(course_check, "compare", copies), mock.patch.object(course_check, "pattern", lessons), \
                mock.patch.object(sys, "argv", ["check", "course"]), contextlib.redirect_stdout(out):
            for verify, name in ((copies, "compare"), (lessons, "pattern")):
                verify.__name__ = name
            code = course_check.main()
        return code, out.getvalue()

    def test_exit_code_and_report(self):
        clean, found = (lambda: mock.Mock(return_value=[])), (lambda: mock.Mock(return_value=["a point"]))
        self.assertEqual(self.run_command(clean(), clean())[0], 0)
        for copies, lessons in ((found(), clean()), (clean(), found())):
            code, report = self.run_command(copies, lessons)
            self.assertEqual(code, 1)
            self.assertIn("a point", report)

    def test_a_check_that_stops_is_a_failure_and_the_other_still_runs(self):
        code, report = self.run_command(mock.Mock(side_effect=IndexError("gone")), mock.Mock(return_value=["a point"]))
        self.assertEqual(code, 1)
        self.assertIn("Cannot finish the compare check", report)
        self.assertIn("a point", report)


if __name__ == "__main__":
    unittest.main()
