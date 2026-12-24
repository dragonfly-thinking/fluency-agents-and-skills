"""Compare the course's learner-facing copies with this checkout of the starter kit, and check its lessons against the lesson pattern."""
import argparse
import json
import re
from pathlib import Path
from zipfile import ZipFile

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

# Lesson pattern. These points are in the course already and stay as they are. Each entry is the exact message, so
# changing the wording it quotes raises the point again. Delete an entry to have the point raised.
ACCEPTED = {
    "Skills · Make a skill: the heading “Make a skill of your own” should be: What is [X]?",
    "Skills · Make a skill: the worked example should name one kit skill. It names none",
    "Connections: the worked example should name one kit skill. It names none",
    "Visuals · From an article to a website: the heading “What do you want your reader to notice?” should be: What is [X]?",
    "Visuals · From an article to a website: the heading “Choose your own material” should be: Worked example · [name]",
    "Visuals · From an article to a website: the worked example should name one kit skill. "
    "It names here-now, pdf-create, visual-explainer",
    "Subagents: the worked example should name one kit skill. It names critical-review, fact-check, proofread",
    "Routines: the worked example should name one kit skill. It names none",
    # The learner pastes the handover before copying the prompt.
    "Context: “Pick up the unfinished job in a fresh chat” asks the learner to copy your checked handover from this "
    "conversation, and has a prompt to copy as well. Check that one does not replace the other",
    # A menu in Claude, not a place in the course.
    "Browser and computer use: points to “Your plugins”, which is not a name shown in the course",
}


def block_data(block):
    """A block's own data and each tool's version of it."""
    versions = [block.get("data"), *(block.get("variants") or {}).values()]
    return [v for v in versions if isinstance(v, dict) and "unavailable" not in v]


def data_for(block, tool):
    """The one version of a block that a learner using this tool sees."""
    data = (block.get("variants") or {}).get(tool, block.get("data"))
    return data if isinstance(data, dict) and "unavailable" not in data else None


def texts(value, key=None):
    """Every string in a block with the key it sits under."""
    if isinstance(value, str):
        yield key, value
    elif isinstance(value, list):
        for item in value:
            yield from texts(item, key)
    elif isinstance(value, dict):
        for name, item in value.items():
            yield from texts(item, name)


def plain(text):
    text = re.sub(r"[*`“”\"]", "", text).replace("’", "'")
    return re.sub(r"\s+", " ", text).strip().rstrip(".?!:,").lower()


def term_key(term):
    """The same key for “AI agent” and “Agent”, and for “Permission” and “Permissions”."""
    return plain(term).removeprefix("ai ").removesuffix("s")


def shown_names(pages):
    """The headings, titles and labels a learner can see: on the lesson pages, and in the Library."""
    lessons, library = set(), set()
    for page in pages:
        names = {page.get("title"), page.get("shortTitle")}
        lessons |= names | set((page.get("data") or {}).get("headings", {}).values())
        library |= names
        for block in page["blocks"]:
            in_library = block.get("slot") == "reference" or block["type"] == "glossary"
            for data in block_data(block):
                found = {text for key, text in texts(data) if key in ("title", "label", "term")}
                if in_library:
                    # The Library leaves out a block's own title, so only the names inside the block count.
                    inside = {k: v for k, v in data.items() if k != "title"}
                    found = {text for key, text in texts(inside) if key in ("title", "label", "term")}
                    library |= found
                else:
                    lessons |= found
    return {plain(n) for n in lessons if n}, {plain(n) for n in library if n}


QUOTED = r"(?:“([^”]+)”|\*\*([^*]+)\*\*)"
POINTER = re.compile(
    r"\b(?:(under|use|see|open|follow)|(go back to|step \d+ (?:of|in)|choose next for))\s+" + QUOTED, re.I)
LIBRARY_POINTER = re.compile(QUOTED + r"\s+in (?:this|the) library", re.I)
# "Copy" as an instruction: at the start of a sentence or clause, or after a word such as "and" or "to". "A copy" is not
# one. The rest of the sentence is only looked at, so a second "copy" in it is found too.
COPY = re.compile(r"(?:^|[.!?:;,]\s+|\b(?:and|or|then|to|can|you|first|next|now)\s+)copy\b(?=([^.!?]*))", re.I)
# What is copied ends where the next action starts: "Copy the key, then send the request below" copies the key.
NEXT_ACTION = re.compile(r",|;|\bthen\b|(?<=\w)\s+and\s+", re.I)
COPIES_PROMPT = re.compile(r"^\s*(?:(?:the|this)\s+(?:next\s+)?(?:request|message|prompt|text)\b|below\b)", re.I)


def pattern(course):
    """Points where a lesson departs from the lesson pattern, or that a person needs to look at."""
    pages = json.loads((course / "course.json").read_text())["pages"]
    kit_skills = {p.parent.name for p in (ROOT / SKILLS).glob("*/SKILL.md")}
    glossary = {term_key(part) for page in pages for block in page["blocks"] if block["type"] == "glossary"
                for data in block_data(block) for entry in data["terms"] for part in entry["term"].split(" or ")}
    in_lessons, in_library = shown_names(pages)
    points = []
    lessons = [page for page in pages if page["type"] == "guided-lesson"]
    if not lessons:
        points.append("The course has no guided lessons to check")

    for page in lessons:
        name = page["title"]

        def check(condition, message):
            if not condition:
                points.append(f"{name}: {message}")

        headings = (page.get("data") or {}).get("headings", {})
        for slot, form, wanted in (("purpose", r"What (?:is|are) .+\?", "What is [X]?"),
                                   ("understand", r".+\?", "a question, such as How does [X] work?"),
                                   ("ready", r"Worked examples? · .+", "Worked example · [name]"),
                                   ("task", r".+", "the action the learner takes"),
                                   ("check", r"(?:Check|Compare) .+", "Check your [result]"),
                                   ("apply", r"Apply it", "Apply it"),
                                   ("wrap", r"Keep this", "Keep this")):
            heading = headings.get(slot, "")
            check(re.fullmatch(form, heading), f"the heading “{heading}” should be: {wanted}")

        check(re.match(r"You[’']ll ", page.get("outcome", "")), "the outcome should begin “You’ll”")

        # Count what one learner sees: each tool's version on its own.
        for tool in sorted({t for block in page["blocks"] for t in block.get("variants") or {}}) or [None]:
            seen = [(block, data_for(block, tool)) for block in page["blocks"]]

            def in_slots(*slots):
                return [(block, data) for block, data in seen if data and block.get("slot") in slots]

            ideas = [item["title"] for block, data in in_slots("understand") if block["type"] == "sections"
                     for item in data["items"]]
            ideas += [data["title"] for block, data in in_slots("understand") if block["type"] == "text" and data.get("title")]
            check(len(ideas) <= 3, f"{len(ideas)} ideas, where the most is three")

            example = [text for _, data in in_slots("ready", "task") for _, text in texts(data)]
            used = sorted(skill for skill in kit_skills
                          if any(re.search(rf"[`/]{re.escape(skill)}(?![\w-])", text) for text in example))
            check(len(used) == 1, "the worked example should name one kit skill. It names " + (", ".join(used) or "none"))

            ticks = sum(len(data["items"]) for block, data in in_slots("check") if block["type"] == "checklist")
            check(ticks >= 3, f"{ticks} ticks in the check, where the fewest is three")
            check(any(plain(data.get("title", "")) == "if it does not work" for _, data in in_slots("apply")),
                  "Apply it has no “If it does not work”")
            kept = sum(len(data["items"]) for block, data in in_slots("wrap") if block["type"] == "list")
            check(kept == 3, f"{kept} takeaways, where there should be three")

            bold = {term for _, data in in_slots("purpose", "understand") for _, text in texts(data)
                    for term in re.findall(r"\*\*([^*]+)\*\*", text)}
            for term in sorted(bold, key=str.lower):
                check(term_key(term) in glossary, f"“{term}” is in bold and not in the glossary")

    for page in pages:
        visible = [text for part in ("outcome", "teaser", "needs") for _, text in texts(page.get(part))]
        for block in page["blocks"]:
            for key, text in texts([block.get("data"), block.get("variants")]):
                if key != "prompt" and not (block["type"] == "prompt" and key == "text"):  # those are words for the agent
                    visible.append(text)
        for text in visible:
            to_library = [m[1] or m[2] for m in LIBRARY_POINTER.finditer(text)]
            for target in to_library:
                if plain(target) not in in_library:
                    points.append(f"{page['title']}: points to “{target}” in the Library, which does not show that name")
            for m in POINTER.finditer(text):
                target = m[3] or m[4]
                # Bold after "use", "open" or "you may see" marks a control in an app, not a place in the course.
                if m[4] and m[1] and m[1] != "See" and m[1].lower() not in ("under", "follow"):
                    continue
                if target not in to_library and plain(target) not in in_lessons | in_library:
                    points.append(f"{page['title']}: points to “{target}”, which is not a name shown in the course")
        for block in page["blocks"]:
            for data in block_data(block):
                for step in data.get("items", [data]):
                    if not (isinstance(step, dict) and step.get("prompt")):
                        continue
                    for m in COPY.finditer(step.get("text") or ""):
                        joined = re.sub(r"^\s*,?\s*and\s+\w+\s+", " ", m[1])  # "Copy and send the message below"
                        copied = NEXT_ACTION.split(joined)[0]
                        if not COPIES_PROMPT.search(copied):
                            points.append(f"{page['title']}: “{step.get('title')}” asks the learner to copy{copied.rstrip()}, "
                                          "and has a prompt to copy as well. Check that one does not replace the other")
    return [point for point in dict.fromkeys(points) if point not in ACCEPTED]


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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("course", type=Path, help="Path to the ai-fluency-agents course folder")
    args = parser.parse_args()
    failed = False
    for verify, heading, passed in (
            (compare, "Course copies differ from the kit:",
             "The course instructions, worker, skill files, practice files and downloadable copies match the kit."),
            (pattern, "Points to settle in the lessons:", "The lessons follow the lesson pattern.")):
        try:
            found = verify(args.course)
        except Exception as exc:  # whatever stops a check, report it and still run the other
            found, heading = [f"{type(exc).__name__}: {exc}"], f"Cannot finish the {verify.__name__} check. Fix this first:"
        if found:
            failed = True
            print(heading + "\n  " + "\n  ".join(found))
        else:
            print(passed)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
