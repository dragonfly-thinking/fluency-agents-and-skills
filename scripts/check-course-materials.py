"""Compare the course's learner-facing copies with this checkout of the starter kit."""
import argparse
import json
from pathlib import Path
from zipfile import BadZipFile, ZipFile

ROOT = Path(__file__).resolve().parents[1]
EXERCISES = Path("course-notes/exercises")
SKILLS = Path(".claude/skills")
PRACTICE = Path("practice/agents-course")
ADVISER_SKILLS = ("fact-check", "critical-review", "proofread")


def compare(course):
    files = course / "files"
    pages = json.loads((course / "course.json").read_text())["pages"]
    blocks = {(p["id"], b["id"]): b.get("data", {}) for p in pages for b in p["blocks"]}
    errors = []

    def check(condition, label):
        if not condition:
            errors.append(label)

    def loose(filename, source):
        check((files / filename).read_bytes() == source, filename)

    def zip_method(method, archive_name):
        folder = ROOT / method
        expected = {p.relative_to(folder).as_posix(): p.read_bytes()
                    for p in folder.rglob("*") if p.is_file()}
        with ZipFile(files / archive_name) as archive:
            members = [i for i in archive.infolist() if not i.is_dir()]
            check(sorted(i.filename for i in members) == sorted(expected), archive_name)
            for member in members:
                check(archive.read(member) == expected.get(member.filename),
                      f"{archive_name}/{member.filename}")

    adviser = EXERCISES / "briefing-adviser"
    copies = {name: adviser / name for name in (
        "briefing-adviser.txt", "meeting-free-proposal.txt",
        "meeting-free-responses.txt", "workshop-budget.txt")}
    copies.update({
        "handover-skill.md": EXERCISES / "handover/SKILL.md",
        "critical-review-practice-method.txt": EXERCISES / "critical-review-practice/SKILL.md",
        "critical-review-practice-checklist.txt": EXERCISES / "critical-review-practice/checklist.md",
    })
    for filename, source in copies.items():
        loose(filename, (ROOT / source).read_bytes())

    records = [(ROOT / copies[name]).read_text().rstrip("\n")
               for name in ("meeting-free-proposal.txt", "meeting-free-responses.txt")]
    check(blocks["delegation", "read-here"]["text"] == records, "Subagents' trial records")
    workshop = (ROOT / copies["workshop-budget.txt"]).read_text().rstrip("\n")
    title, separator, records_text = workshop.partition("\n\n")
    check(bool(title and separator) and "\n\n".join(blocks["delegation", "budget-sources"]["text"]) == records_text,
          "Subagents' workshop records")

    methods = {f"{name}-skill.zip": SKILLS / name for name in ADVISER_SKILLS}
    methods.update({"critical-review-practice.zip": EXERCISES / "critical-review-practice",
                    "handover-skill.zip": EXERCISES / "handover"})
    for archive_name, method in methods.items():
        zip_method(method, archive_name)

    with ZipFile(files / "agents-practice-pack.zip") as archive:
        for name in [*copies, *methods, "READ-ME.md"]:
            member = f"agents-practice-pack/{name}"
            check(archive.read(member) == (files / name).read_bytes(), member)
        # The pack carries the practice skills and the Briefing Adviser worker in place, where Claude Code finds them.
        in_place = {".claude/agents/briefing-adviser.md": adviser / "briefing-adviser.md"}
        for skill in ("critical-review-practice", "handover"):
            for source in (ROOT / EXERCISES / skill).rglob("*"):
                if source.is_file():
                    relative = source.relative_to(ROOT / EXERCISES).as_posix()
                    in_place[f".claude/skills/{relative}"] = source.relative_to(ROOT)
        for name, source in in_place.items():
            member = f"agents-practice-pack/{name}"
            check(archive.read(member) == (ROOT / source).read_bytes(), member)

        # The kit carries the same pack unpacked, for learners who add the practice files through their agent.
        practice = ROOT / PRACTICE
        unpacked = {p.relative_to(practice).as_posix(): p.read_bytes()
                    for p in practice.rglob("*") if p.is_file()}
        packed = {i.filename.split("/", 1)[1]: archive.read(i)
                  for i in archive.infolist() if not i.is_dir()}
        check(sorted(unpacked) == sorted(packed), f"{PRACTICE} file list")
        for name, content in packed.items():
            check(unpacked.get(name) == content, f"{PRACTICE}/{name}")

    with ZipFile(files / "agent-starter-kit.zip") as archive:
        for directory in [EXERCISES, *(SKILLS / name for name in ADVISER_SKILLS)]:
            for source in (ROOT / directory).rglob("*"):
                if source.is_file():
                    member = f"fluency-agents-and-skills/{source.relative_to(ROOT).as_posix()}"
                    check(archive.read(member) == source.read_bytes(), member)

    role = (ROOT / copies["briefing-adviser.txt"]).read_text().rstrip("\n")
    check(blocks["delegation", "adviser-role"]["text"] == role, "Subagents' Adviser instructions for an ordinary chat")
    worker = (ROOT / adviser / "briefing-adviser.md").read_text()
    for skill in ADVISER_SKILLS:
        check(f"  - {skill}\n" in worker, f"Briefing Adviser worker preloads {skill}")
    for page, block, method in (("first-skill", "full-skill-files", "critical-review"),
                                ("delegation", "fact-method", "fact-check")):
        for item in blocks[page, block]["files"]:
            source = (ROOT / SKILLS / method / item["path"]).read_text()
            check(source.rstrip("\n") == item["text"].rstrip("\n"), f"{block}/{item['path']}")
    return errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("course", type=Path, help="Path to the ai-fluency-agents course folder")
    args = parser.parse_args()
    try:
        differences = compare(args.course)
    except (OSError, KeyError, BadZipFile, ValueError) as exc:
        parser.exit(1, f"Cannot verify course materials: {exc}\n")
    if differences:
        parser.exit(1, "Course copies differ from the kit:\n  " + "\n  ".join(differences) + "\n")
    print("The course instructions, worker, skill files, practice files and downloadable copies match the kit.")
