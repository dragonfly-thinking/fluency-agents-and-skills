import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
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
            for name in ['critical-reviewer','fact-checker','vault-librarian']:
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
        self.assertEqual(result['agents']['critical_reviewer']['description'],'new critical-reviewer')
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

    def test_rename_archives_stock_worker_and_repoints_registry(self):
        old=self.home/'.codex/agents/critical-friend.toml'
        self.put(old,'old critical-friend\n')
        self.put(self.home/'.codex/config.toml',self.registry('critical_friend'))
        self.run_install('codex')
        import tomllib
        roles=tomllib.loads((self.home/'.codex/config.toml').read_text())['agents']
        self.assertNotIn('critical_friend',roles)
        self.assertEqual(roles['critical_reviewer']['config_file'],'agents/critical-reviewer.toml')
        self.assertFalse(old.exists())
        self.assertTrue((self.home/'.codex/agents/critical-reviewer.toml').is_file())
        self.assertEqual(len(list((self.home/'.fluency/backups').rglob('critical-friend.toml'))),1)

    def test_second_release_stock_is_recognised_without_install_manifest(self):
        release={'files':dict(self.previous['files']), 'agent_registry':dict(self.previous['agent_registry'])}
        path='.codex/agents/critical-friend.toml'
        release['files'][path]=kit.blob(b'second release worker\n')
        release['files']['.agents/skills/proofread/SKILL.md']=kit.blob(b'second release skill\n')
        release['agent_registry']['critical_friend']={'description':'second release reviewer','config_file':'agents/critical-friend.toml'}
        self.put(self.root/'scripts/previous-skills-first-kit.json',json.dumps(release))
        self.put(self.home/path,'second release worker\n')
        self.put(self.home/'.agents/skills/proofread/SKILL.md','second release skill\n')
        self.put(self.home/'.codex/config.toml',self.registry('critical_friend').replace('old critical_friend','second release reviewer'))
        self.run_install('codex')
        self.assertFalse((self.home/path).exists())
        self.assertEqual((self.home/'.agents/skills/proofread/SKILL.md').read_text(),'new skill\n')
        self.assertIn('[agents.critical_reviewer]',(self.home/'.codex/config.toml').read_text())

    def test_manifest_stock_renamed_worker_can_retire(self):
        relative='.claude/agents/critical-friend.md'
        data='stock installed by previous installer\n'
        self.put(self.home/relative,data)
        self.put(self.home/'.fluency/install-manifests/claude.json',json.dumps({relative:{'':kit.blob(data.encode())}}))
        self.run_install()
        self.assertFalse((self.home/relative).exists())
        self.assertTrue((self.home/'.claude/agents/critical-reviewer.md').is_file())

    def test_custom_new_reviewer_preserves_old_working_route(self):
        for custom_registry in (False,True):
            with self.subTest(custom_registry=custom_registry):
                text=self.registry('critical_friend')
                if custom_registry:
                    text+='[agents.critical_reviewer]\ndescription = "personal"\nconfig_file = "agents/personal.toml"\n'
                else:
                    self.put(self.home/'.codex/agents/critical-reviewer.toml','name = "personal"\n')
                self.put(self.home/'.codex/config.toml',text)
                old=self.home/'.codex/agents/critical-friend.toml'
                self.put(old,'old critical-friend\n')
                self.run_install('codex')
                self.assertEqual(old.read_text(),'old critical-friend\n')
                self.assertEqual((self.home/'.codex/config.toml').read_text(),text)

    def test_existing_new_stock_registry_is_not_duplicated(self):
        definition=kit.registry_definition(self.root/'.codex','critical_reviewer')
        text=self.registry('critical_friend')+'[agents.critical_reviewer]\ndescription = '+json.dumps(definition['description'])+'\nconfig_file = '+json.dumps(definition['config_file'])+'\n'
        self.put(self.home/'.codex/config.toml',text)
        self.put(self.home/'.codex/agents/critical-friend.toml','old critical-friend\n')
        self.run_install('codex')
        import tomllib
        result=tomllib.loads((self.home/'.codex/config.toml').read_text())['agents']
        self.assertEqual(list(result),['critical_reviewer'])

    def test_custom_alias_preserves_renamed_worker(self):
        text=self.registry('critical_friend')+'[agents.my_reviewer]\ndescription = "mine"\nconfig_file = "agents/critical-friend.toml"\n'
        self.put(self.home/'.codex/config.toml',text)
        path=self.home/'.codex/agents/critical-friend.toml'
        self.put(path,'old critical-friend\n')
        self.run_install('codex')
        self.assertEqual(path.read_text(),'old critical-friend\n')
        self.assertEqual((self.home/'.codex/config.toml').read_text(),text)

    def test_indented_unrelated_table_survives_retirement_and_rename(self):
        import tomllib
        for role in ('writing_editor','critical_friend'):
            with self.subTest(role=role):
                text=self.registry(role)+'\n  [custom_settings]\nkeep_me = 42\n'
                self.put(self.home/'.codex/config.toml',text)
                self.run_install('codex')
                after=(self.home/'.codex/config.toml').read_text()
                self.assertEqual(tomllib.loads(after)['custom_settings'],{'keep_me':42})
                self.assertIn('  [custom_settings]\nkeep_me = 42\n',after)

    def test_headers_inside_multiline_strings_cannot_change_unrelated_values(self):
        for quote in (chr(34)*3, chr(39)*3):
            with self.subTest(quote=quote):
                text='note = '+quote+'\n[agents.writing_editor]\nthis is a personal example\n[keep_this_marker]\n'+quote+'\n'+self.registry('writing_editor')
                config=self.home/'.codex/config.toml'
                self.put(config,text)
                worker=self.home/'.codex/agents/writing-editor.toml'
                self.put(worker,'old writing-editor\n')
                with self.assertRaisesRegex(ValueError,'no files changed'):
                    self.run_install('codex')
                self.assertEqual(config.read_text(),text)
                self.assertEqual(worker.read_text(),'old writing-editor\n')
                self.assertFalse((self.home/'.agents').exists())
                self.assertFalse((self.home/'.fluency').exists())

    def test_invalid_registry_fails_before_any_install(self):
        self.put(self.home/'.codex/config.toml','not valid toml')
        with self.assertRaises(Exception):self.run_install('codex')
        self.assertFalse((self.home/'.agents').exists())

    def test_config_absent_not_created(self):
        self.run_install('codex')
        self.assertFalse((self.home/'.codex/config.toml').exists())

class FolderInstallTests(unittest.TestCase):
    """Run the real command with a temporary home folder and a temporary user folder."""
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.base=Path(self.temp.name).resolve()
        self.user_home,self.folder=self.base/'home',self.base/'home/Documents/AI-Workspace'
        self.folder.mkdir(parents=True)
        self.repo=SCRIPT.parents[1]

    def put(self,path,text):
        path.parent.mkdir(parents=True,exist_ok=True); path.write_text(text)

    def run_command(self,*args,runtime='claude',script=SCRIPT):
        env={**os.environ,'HOME':str(self.user_home),'USERPROFILE':str(self.user_home)}
        return subprocess.run([sys.executable,str(script),'--runtime',runtime,*map(str,args)],env=env,capture_output=True,text=True)

    def files(self,folder):
        return sorted(p.relative_to(folder).as_posix() for p in folder.rglob('*') if p.is_file())

    def test_a_destination_is_required(self):
        result=self.run_command('--apply')
        self.assertNotEqual(result.returncode,0)
        self.assertIn('--folder',result.stderr)
        self.assertEqual(self.files(self.user_home),[])

    def test_unsuitable_folders_are_refused(self):
        kit_copy=self.user_home/'fluency-agents-and-skills'
        shutil.copytree(self.repo/'scripts',kit_copy/'scripts')
        (kit_copy/'course-notes').mkdir()
        (self.user_home/'.claude/skills').mkdir(parents=True)
        (self.base/'link-to-home').symlink_to(self.user_home,target_is_directory=True)
        before=self.files(self.base)
        for folder in (self.user_home,self.base,self.base/'link-to-home',self.user_home/'.claude',self.user_home/'.claude/skills',
                       kit_copy,kit_copy/'course-notes',self.user_home/'not-there'):
            with self.subTest(folder=folder):
                result=self.run_command('--folder',folder,'--apply',script=kit_copy/'scripts/install-kit.py')
                self.assertNotEqual(result.returncode,0)
                self.assertIn('Stopped.',result.stderr)
                self.assertEqual(self.files(self.base),before)

    def test_everything_lands_in_the_folder(self):
        for runtime,skills,agents in (('claude','.claude/skills','.claude/agents'),('codex','.agents/skills','.codex/agents')):
            with self.subTest(runtime=runtime):
                result=self.run_command('--folder',self.folder,'--apply',runtime=runtime)
                self.assertEqual(result.returncode,0,result.stderr)
                for kind in (skills,agents):
                    expected=[p for p in self.files(self.repo/kind) if '__pycache__' not in p]
                    self.assertEqual([p for p in self.files(self.folder/kind) if '__pycache__' not in p],expected)
        outside=[p for p in self.files(self.user_home) if not p.startswith('Documents/AI-Workspace/')]
        self.assertEqual(outside,[])

    def test_global_copies_are_reported_and_left_alone(self):
        shutil.copytree(self.repo/'.claude/skills/proofread',self.user_home/'.claude/skills/proofread')
        self.put(self.user_home/'.claude/skills/slides/SKILL.md','my slides')
        self.put(self.user_home/'.claude/skills/my-own/SKILL.md','not from the kit')
        self.put(self.user_home/'.claude/agents/web-searcher.md','my searcher')
        before={p:(self.user_home/p).read_bytes() for p in self.files(self.user_home)}
        result=self.run_command('--folder',self.folder,'--apply')
        reported=[line for line in result.stdout.splitlines() if line.startswith('GLOBAL COPY')]
        self.assertEqual(sorted(reported),[
            'GLOBAL COPY edited/unknown: ~/.claude/agents/web-searcher.md',
            'GLOBAL COPY edited/unknown: ~/.claude/skills/slides',
            'GLOBAL COPY unedited: ~/.claude/skills/proofread'])
        self.assertEqual({p:(self.user_home/p).read_bytes() for p in before},before)
        self.assertTrue((self.folder/'.claude/skills/slides/SKILL.md').is_file())

    def test_edited_skill_in_the_folder_is_preserved(self):
        self.run_command('--folder',self.folder,'--apply')
        skill=self.folder/'.claude/skills/proofread/SKILL.md'
        skill.write_text('my edit')
        result=self.run_command('--folder',self.folder,'--apply')
        self.assertEqual(skill.read_text(),'my edit')
        self.assertIn('PRESERVED customised/unknown: .claude/skills/proofread',result.stdout)

    def test_backups_in_the_folder_cannot_load_as_skills(self):
        self.run_command('--folder',self.folder,'--apply')
        skill=self.folder/'.claude/skills/proofread'
        skill.joinpath('SKILL.md').write_text('an earlier release')
        state=self.folder/'.fluency/install-manifests/claude.json'
        installed=json.loads(state.read_text());installed['.claude/skills/proofread']=kit.fingerprint(skill)
        state.write_text(json.dumps(installed))
        self.run_command('--folder',self.folder,'--apply')
        backups=[p for p in self.files(self.folder/'.fluency/backups') if p.endswith('/claude/skills/proofread/SKILL.md')]
        self.assertEqual(len(backups),1)
        self.assertFalse(any('/.claude/' in p for p in self.files(self.folder/'.fluency/backups')))

    def test_global_install_only_when_asked_for(self):
        result=self.run_command('--home',self.user_home,'--apply')
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertTrue((self.user_home/'.claude/skills/proofread/SKILL.md').is_file())
        self.assertNotIn('GLOBAL COPY',result.stdout)

if __name__ == '__main__':unittest.main()
