import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/install-kit.py'
spec = importlib.util.spec_from_file_location('install_kit', SCRIPT)
kit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kit)

class InstallTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root, self.home = self.base/'repo', self.base/'home'
        self.root.mkdir(); self.home.mkdir()
        self.previous = {'files': {}, 'agent_registry': {}}
        for runtime, skills, agents, suffix in [('claude','.claude/skills','.claude/agents','.md'),('codex','.agents/skills','.codex/agents','.toml')]:
            self.put(self.root/skills/'proofread/SKILL.md', 'new skill\n')
            for name in ['critical-friend','fact-checker','vault-librarian']:
                role=name.replace('-','_')
                value = f'name = "{role}"\ndescription = "new {name}"\n' if runtime=='codex' else f'---\nname: {name}\n---\n'
                self.put(self.root/agents/(name+suffix), value)
            self.previous['files'][skills+'/proofread/SKILL.md'] = kit.blob(b'old skill\n')
            for name in kit.RETIRED:
                self.previous['files'][agents+'/'+name+suffix] = kit.blob(('old '+name+'\n').encode())
        for name in ['critical_friend','fact_checker','vault_librarian','writing_editor','project_planner','web_searcher']:
            self.previous['agent_registry'][name] = {'description': 'old '+name, 'config_file': 'agents/'+name.replace('_','-')+'.toml'}
        self.put(self.root/'scripts/previous-kit.json', json.dumps(self.previous))

    def put(self,path,text):
        path.parent.mkdir(parents=True,exist_ok=True); path.write_text(text)

    def run_install(self,runtime='claude',apply=True):
        return kit.install(self.root,self.home,runtime,apply)

    def test_preview_writes_nothing(self):
        self.run_install(apply=False)
        self.assertEqual(list(self.home.iterdir()),[])

    def test_new_install_and_idempotence(self):
        self.run_install()
        first={p.relative_to(self.home):p.read_bytes() for p in self.home.rglob('*') if p.is_file()}
        log=self.run_install()
        second={p.relative_to(self.home):p.read_bytes() for p in self.home.rglob('*') if p.is_file()}
        self.assertEqual(first,second)
        self.assertFalse(any('UPDATE' in x for x in log))

    def test_stock_upgrade_backed_up_and_retired(self):
        skill=self.home/'.claude/skills/proofread/SKILL.md'
        self.put(skill,'old skill\n')
        for name in kit.RETIRED:self.put(self.home/'.claude/agents'/(name+'.md'),'old '+name+'\n')
        self.run_install()
        self.assertEqual(skill.read_text(),'new skill\n')
        for name in kit.RETIRED:
            self.assertFalse((self.home/'.claude/agents'/(name+'.md')).exists())
            self.assertEqual(len(list((self.home/'.fluency/backups').rglob(name+'.md'))),1)
        backups=list((self.home/'.fluency/backups').rglob('SKILL.md'))
        self.assertEqual(backups[0].read_text(),'old skill\n')

    def test_custom_skill_extra_file_and_agent_preserved(self):
        self.put(self.home/'.claude/skills/proofread/SKILL.md','old skill\n')
        self.put(self.home/'.claude/skills/proofread/my-style.txt','my voice')
        self.put(self.home/'.claude/agents/writing-editor.md','my custom worker')
        log=self.run_install()
        self.assertEqual((self.home/'.claude/skills/proofread/SKILL.md').read_text(),'old skill\n')
        self.assertEqual((self.home/'.claude/agents/writing-editor.md').read_text(),'my custom worker')
        self.assertEqual(sum('PRESERVED' in x for x in log),2)

    def test_unrelated_files_untouched(self):
        for path in ['.claude/CLAUDE.md','.claude/fluency-checklist.md','.claude/agents/my-worker.md','projects/notes.md']:
            self.put(self.home/path,'personal')
        self.run_install()
        for path in ['.claude/CLAUDE.md','.claude/fluency-checklist.md','.claude/agents/my-worker.md','projects/notes.md']:
            self.assertEqual((self.home/path).read_text(),'personal')

    def test_installed_manifest_allows_future_stock_upgrade(self):
        self.run_install()
        self.put(self.root/'.claude/skills/proofread/SKILL.md','next release\n')
        self.run_install()
        self.assertEqual((self.home/'.claude/skills/proofread/SKILL.md').read_text(),'next release\n')

    def test_customisation_after_install_is_preserved(self):
        self.run_install()
        self.put(self.home/'.claude/skills/proofread/SKILL.md','my edit\n')
        self.put(self.root/'.claude/skills/proofread/SKILL.md','next release\n')
        self.run_install()
        self.assertEqual((self.home/'.claude/skills/proofread/SKILL.md').read_text(),'my edit\n')

    def test_symlinked_unit_and_ancestor_preserved(self):
        outside=self.base/'outside';outside.mkdir()
        self.put(outside/'SKILL.md','private')
        (self.home/'.claude/skills').mkdir(parents=True)
        (self.home/'.claude/skills/proofread').symlink_to(outside,target_is_directory=True)
        log=self.run_install()
        self.assertTrue(any('symlink' in x for x in log))
        self.assertEqual((outside/'SKILL.md').read_text(),'private')
        other=self.base/'other-home';other.mkdir();(other/'.claude').symlink_to(outside,target_is_directory=True)
        kit.install(self.root,other,'claude',True)
        self.assertEqual(sorted(p.name for p in outside.iterdir()),['SKILL.md'])

    def registry(self, role):
        d=self.previous['agent_registry'][role]
        return f'[agents.{role}]\ndescription = {json.dumps(d["description"])}\nconfig_file = {json.dumps(d["config_file"])}\n'

    def test_registry_migration_preserves_unrelated_settings_and_comments(self):
        config=self.home/'.codex/config.toml'
        prefix='model = "keep-me"\n[features]\nmulti_agent = true\n'
        text=prefix+self.registry('writing_editor')+'\n# keep this comment\n'+self.registry('critical_friend')+'\n[sandbox_workspace_write]\nnetwork_access = false\n[agents.custom]\ndescription = "mine"\n'
        self.put(config,text)
        self.run_install('codex')
        import tomllib
        result=tomllib.loads(config.read_text())
        self.assertEqual(result['model'],'keep-me')
        self.assertFalse(result['sandbox_workspace_write']['network_access'])
        self.assertNotIn('writing_editor',result['agents'])
        self.assertEqual(result['agents']['critical_friend']['description'],'new critical-friend')
        self.assertEqual(result['agents']['custom']['description'],'mine')
        self.assertIn('# keep this comment',config.read_text())
        self.assertEqual(list((self.home/'.fluency/backups').rglob('config.toml'))[0].read_text(),text)
        log=self.run_install('codex')
        self.assertFalse(any('customised registry role critical_friend' in x for x in log))

    def test_customised_registry_preserved(self):
        text=self.registry('web_searcher').replace('old web_searcher','my custom description')
        self.put(self.home/'.codex/config.toml',text)
        log=self.run_install('codex')
        self.assertEqual((self.home/'.codex/config.toml').read_text(),text)
        self.assertTrue(any('PRESERVED registry' in x for x in log))

    def test_custom_legacy_worker_keeps_stock_registry(self):
        text=self.registry('writing_editor')
        self.put(self.home/'.codex/config.toml',text)
        self.put(self.home/'.codex/agents/writing-editor.toml','name = "my_editor"\n')
        log=self.run_install('codex')
        self.assertEqual((self.home/'.codex/config.toml').read_text(),text)
        self.assertTrue(any('PRESERVED registry for customised/unknown worker writing_editor' in x for x in log))

    def test_custom_retained_worker_keeps_stock_registry(self):
        text=self.registry('critical_friend')
        self.put(self.home/'.codex/config.toml',text)
        self.put(self.home/'.codex/agents/critical-friend.toml','name = "my_reviewer"\n')
        self.run_install('codex')
        self.assertEqual((self.home/'.codex/config.toml').read_text(),text)

    def test_custom_registry_keeps_stock_legacy_worker(self):
        text=self.registry('web_searcher').replace('old web_searcher','my description')
        self.put(self.home/'.codex/config.toml',text)
        path=self.home/'.codex/agents/web-searcher.toml'
        self.put(path,'old web-searcher\n')
        self.run_install('codex')
        self.assertEqual(path.read_text(),'old web-searcher\n')
        self.assertEqual((self.home/'.codex/config.toml').read_text(),text)

    def test_quoted_registry_header_preserves_worker(self):
        text=self.registry('web_searcher').replace('[agents.web_searcher]','[agents."web_searcher"]')
        self.put(self.home/'.codex/config.toml',text)
        path=self.home/'.codex/agents/web-searcher.toml'
        self.put(path,'old web-searcher\n')
        self.run_install('codex')
        self.assertEqual(path.read_text(),'old web-searcher\n')
        self.assertEqual((self.home/'.codex/config.toml').read_text(),text)

    def test_config_symlink_preserves_worker(self):
        outside=self.base/'outside.toml';outside.write_text(self.registry('web_searcher'))
        path=self.home/'.codex/agents/web-searcher.toml'
        self.put(path,'old web-searcher\n')
        (self.home/'.codex/config.toml').symlink_to(outside)
        self.run_install('codex')
        self.assertEqual(path.read_text(),'old web-searcher\n')
        self.assertEqual(outside.read_text(),self.registry('web_searcher'))

    def test_custom_alias_preserves_legacy_worker(self):
        for absolute in (False, True):
            with self.subTest(absolute=absolute):
                path=self.home/'.codex/agents/writing-editor.toml'
                target=str(path) if absolute else 'agents/writing-editor.toml'
                text=self.registry('writing_editor')+'[agents.my_editor]\ndescription = "mine"\nconfig_file = '+json.dumps(target)+'\n'
                self.put(self.home/'.codex/config.toml',text)
                self.put(path,'old writing-editor\n')
                self.run_install('codex')
                self.assertEqual(path.read_text(),'old writing-editor\n')
                self.assertEqual((self.home/'.codex/config.toml').read_text(),text)

    def test_invalid_registry_fails_before_any_install(self):
        self.put(self.home/'.codex/config.toml','not valid toml')
        with self.assertRaises(Exception):self.run_install('codex')
        self.assertFalse((self.home/'.agents').exists())

    def test_config_absent_not_created(self):
        self.run_install('codex')
        self.assertFalse((self.home/'.codex/config.toml').exists())

if __name__ == '__main__':unittest.main()
