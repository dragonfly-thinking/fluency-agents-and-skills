"""Compare the course's learner-facing copies with this checkout of the starter kit."""
import argparse
import json
from pathlib import Path
from zipfile import BadZipFile, ZipFile

ROOT = Path(__file__).resolve().parents[1]
SKILLS = Path(".claude/skills")
PRACTICE = Path("practice/agents-course")
HANDOVER = SKILLS / "handover"
ADVISER = Path(".claude/agents/briefing-adviser.md")
ADVISER_SKILLS = ("fact-check", "critical-review", "proofread")

# Download copies the course may offer. The practice folder does not hold them.
TEXT_COPIES = {"handover-skill.md": HANDOVER / "SKILL.md"}
ZIP_COPIES = {
    **{f"{name}-skill.zip": SKILLS / name for name in ADVISER_SKILLS},
    "handover-skill.zip": HANDOVER,
}
# Kit files the lessons need. Learners get them from the starter kit; the practice pack may also carry them.
LESSON_FILES = (HANDOVER / "SKILL.md", ADVISER)
# Course files with no source in the kit. The practice pack may also carry them.
COURSE_ONLY = ("briefing-adviser.txt", "guide-feedback.txt", "meeting-feedback.txt")


def compare(course):
    files = course / "files"
    pages = json.loads((course / "course.json").read_text())["pages"]
    blocks = {(p["id"], b["id"]): b.get("data", {}) for p in pages for b in p["blocks"]}
    practice = {p.relative_to(ROOT / PRACTICE).as_posix(): p.read_bytes()
                for p in (ROOT / PRACTICE).rglob("*") if p.is_file() and p.name != ".DS_Store"}
    errors = []

    def check(condition, label):
        if not condition:
            errors.append(label)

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

    # Loose downloads: whichever of these the course offers must match the kit.
    sources = {**practice, **{name: (ROOT / source).read_bytes() for name, source in TEXT_COPIES.items()}}
    for name, content in sources.items():
        if (files / name).is_file():
            check((files / name).read_bytes() == content, name)
    for archive_name, method in ZIP_COPIES.items():
        if (files / archive_name).is_file():
            zip_method(method, archive_name)

    records = [practice[name].decode().rstrip("\n")
               for name in ("meeting-free-proposal.txt", "meeting-free-responses.txt")]
    check(blocks["delegation", "read-here"]["text"] == records, "Subagents' trial records")
    workshop = practice["workshop-budget.txt"].decode().rstrip("\n")
    title, separator, records_text = workshop.partition("\n\n")
    check(bool(title and separator) and "\n\n".join(blocks["delegation", "budget-sources"]["text"]) == records_text,
          "Subagents' workshop records")

    with ZipFile(files / "agents-practice-pack.zip") as archive:
        packed = {i.filename.split("/", 1)[1]: archive.read(i)
                  for i in archive.infolist() if not i.is_dir()}
    # The pack carries everything in the practice folder. Anything extra must be a known download copy.
    for name, content in practice.items():
        check(packed.get(name) == content, f"agents-practice-pack/{name}")
    lesson_files = {path.as_posix(): (ROOT / path).read_bytes() for path in LESSON_FILES}
    for name in sorted(set(packed) - set(practice)):
        if name in lesson_files:
            check(packed[name] == lesson_files[name], f"agents-practice-pack/{name}")
            continue
        known = name in (*TEXT_COPIES, *ZIP_COPIES, *COURSE_ONLY) and (files / name).is_file()
        check(known and packed[name] == (files / name).read_bytes(), f"agents-practice-pack/{name} (not in {PRACTICE})")

    with ZipFile(files / "agent-starter-kit.zip") as archive:
        for name in ADVISER_SKILLS:
            for source in (ROOT / SKILLS / name).rglob("*"):
                if source.is_file():
                    member = f"fluency-agents-and-skills/{source.relative_to(ROOT).as_posix()}"
                    check(archive.read(member) == source.read_bytes(), member)
        members = set(archive.namelist())
        for name, content in lesson_files.items():
            member = f"fluency-agents-and-skills/{name}"
            if member in members:
                check(archive.read(member) == content, member)
            else:
                check(name in packed, f"{name} (in neither the starter kit nor the practice pack)")

    # The instructions for an ordinary chat live only in the course: as page text and, if offered, a download.
    if (files / "briefing-adviser.txt").is_file():
        role = (files / "briefing-adviser.txt").read_text().rstrip("\n")
        check(blocks["delegation", "adviser-role"]["text"] == role, "Subagents' Adviser instructions for an ordinary chat")
    worker = (ROOT / ADVISER).read_text()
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
