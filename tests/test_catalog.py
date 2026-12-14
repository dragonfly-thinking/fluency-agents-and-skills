"""Keep the published catalogue, runtime identifiers and mirrored methods aligned."""
from pathlib import Path
import re
import importlib.util
import tempfile
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORKERS = {'critical-reviewer': ['critical-review'], 'fact-checker': ['fact-check'],
           'vault-librarian': ['find-notes'],
           'briefing-adviser': ['fact-check', 'critical-review', 'proofread']}

class CatalogTests(unittest.TestCase):
    def test_skill_names_match_directories_and_readme(self):
        readme = (ROOT / 'README.md').read_text()
        table = readme.split('## The skills\n', 1)[1].split('### Updating', 1)[0]
        documented = set(re.findall(r'^\| \*\*([a-z-]+)\*\*', table, re.M))
        claude = {p.parent.name for p in (ROOT / '.claude/skills').glob('*/SKILL.md')}
        codex = {p.parent.name for p in (ROOT / '.agents/skills').glob('*/SKILL.md')}
        self.assertEqual(claude, documented)
        self.assertEqual(codex, claude - {'skill-creator'})
        for runtime in ('.claude', '.agents'):
            for p in (ROOT / runtime / 'skills').glob('*/SKILL.md'):
                with self.subTest(path=p):
                    frontmatter = p.read_text().split('---', 2)[1]
                    name = re.search(r'^name:\s*([a-z0-9-]+)\s*$', frontmatter, re.M)
                    self.assertIsNotNone(name)
                    self.assertEqual(name.group(1), p.parent.name)
                    self.assertRegex(frontmatter, r'(?m)^description:\s*\S')

    def test_every_shared_skill_resource_matches_across_runtimes(self):
        for folder in (ROOT / '.agents/skills').iterdir():
            if not folder.is_dir(): continue
            other = ROOT / '.claude/skills' / folder.name
            left = {p.relative_to(folder):p.read_bytes() for p in folder.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
            right = {p.relative_to(other):p.read_bytes() for p in other.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
            self.assertEqual(set(left), set(right), folder.name)
            for path in left:
                self.assertEqual(left[path], right[path], str(folder / path))

    def test_bundled_validator_accepts_real_skills_and_checks_folded_text(self):
        path = ROOT / '.claude/skills/skill-creator/scripts/quick_validate.py'
        spec = importlib.util.spec_from_file_location('quick_validate', path)
        validator = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(validator)
        for runtime in ('.claude', '.agents'):
            for skill in (ROOT / runtime / 'skills').glob('*/SKILL.md'):
                valid, message = validator.validate_skill(skill.parent)
                self.assertTrue(valid, str(skill) + ': ' + message)
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for text in ('  bad <description>',''):
                (folder / 'SKILL.md').write_text('---\nname: test\ndescription: >-\n' + text + '\n---\n')
                self.assertFalse(validator.validate_skill(folder)[0])

    def test_worker_files_registry_and_methods_agree(self):
        self.assertEqual({p.stem for p in (ROOT / '.claude/agents').glob('*.md')}, set(WORKERS))
        self.assertEqual({p.stem for p in (ROOT / '.codex/agents').glob('*.toml')}, set(WORKERS))
        registry = tomllib.loads((ROOT / '.codex/config.toml').read_text())['agents']
        self.assertEqual(set(registry), {name.replace('-', '_') for name in WORKERS})
        for name, methods in WORKERS.items():
            claude = (ROOT / '.claude/agents' / (name + '.md')).read_text()
            self.assertIn('name: ' + name + '\n', claude)
            for method in methods:
                self.assertIn('  - ' + method + '\n', claude)
            codex = tomllib.loads((ROOT / '.codex/agents' / (name + '.toml')).read_text())
            role = name.replace('-', '_')
            self.assertEqual(codex['name'], role)
            self.assertEqual(registry[role]['config_file'], 'agents/' + name + '.toml')
            self.assertEqual(registry[role]['description'], codex['description'])
            self.assertEqual(codex['description'], re.search(r'^description: "(.*)"$', claude, re.M).group(1))
            for method in methods:
                self.assertIn('.agents/skills/' + method + '/', codex['developer_instructions'])
                self.assertTrue((ROOT / '.agents/skills' / method / 'SKILL.md').is_file())

if __name__ == '__main__': unittest.main()
