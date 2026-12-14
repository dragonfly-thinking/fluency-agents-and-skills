#!/usr/bin/env python3
"""Preview or safely install the kit into the folder you choose. No network access.

Runs on Python 3.9+. Checking an existing Codex config.toml needs Python 3.11+.
"""
import argparse
import copy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile

RETIRED = ('writing-editor', 'project-planner', 'web-searcher', 'critical-friend')
RENAMED_ROLES = {'critical_friend': 'critical_reviewer'}
REGISTRY_HEADER = re.compile(r'(?m)^\[agents\.([A-Za-z0-9_]+)\][ \t]*(?:#[^\n]*)?\n')

def load_toml(text):
    # Imported here so that installs with no Codex config work before Python 3.11.
    try:
        import tomllib
    except ModuleNotFoundError:
        raise ValueError('Checking the existing Codex config needs Python 3.11 or later; no changes made') from None
    return tomllib.loads(text)

def blob(data):
    return hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()

def fingerprint(path):
    if path.is_symlink():
        return None
    if path.is_file():
        return {'': blob(path.read_bytes())}
    if not path.is_dir():
        return None
    result = {}
    for child in path.rglob('*'):
        if child.is_symlink():
            return None
        if child.is_file():
            result[child.relative_to(path).as_posix()] = blob(child.read_bytes())
    return result

def blocked_path(path, home):
    # Never follow an installed symlink or traverse outside the selected home.
    try:
        relative = path.relative_to(home)
    except ValueError:
        return True
    current = home
    for part in relative.parts:
        current = current / part
        if current.is_symlink():
            return True
    return False

def stock_fingerprint(previous, relative):
    files = previous['files']
    if relative in files:
        return {'': files[relative]}
    prefix = relative + '/'
    return {k[len(prefix):]: v for k, v in files.items() if k.startswith(prefix)} or None

def registry_definition(runtime, role):
    path = runtime / 'agents' / (role.replace('_', '-') + '.toml')
    if not path.is_file():
        return None
    definition = load_toml(path.read_text())
    return {'description': definition['description'],
            'config_file': 'agents/' + role.replace('_', '-') + '.toml'}

def known_registry(history, role, entry):
    return any(role in release['agent_registry'] and
               entry == release['agent_registry'][role] for release in history)

def known_stock(history, installed, relative, actual):
    return actual is not None and (actual == installed.get(relative) or any(
        actual == stock_fingerprint(release, relative) for release in history))

def migrate_registry(text, history, runtime, protected_roles=()):
    """Change only exact stock tables; preserve custom roles and unrelated text."""
    parsed = load_toml(text)
    expected_config = copy.deepcopy(parsed)
    current = parsed.get('agents', {})
    changes = []
    known_roles = set().union(*(release['agent_registry'] for release in history))
    for match in reversed(list(REGISTRY_HEADER.finditer(text))):
        role = match.group(1)
        if role not in known_roles:
            continue
        if role in protected_roles:
            changes.append('PRESERVED registry for customised/unknown worker ' + role)
            continue
        expected = registry_definition(runtime, role)
        if expected is not None and current.get(role) == expected:
            continue
        if not known_registry(history, role, current.get(role)):
            changes.append('PRESERVED customised registry role ' + role)
            continue
        next_table = re.search(r'(?m)^[ \t]*\[', text[match.end():])
        end = match.end() + next_table.start() if next_table else len(text)
        segment = text[match.end():end]
        last_value = 0
        offset = 0
        for line in segment.splitlines(keepends=True):
            offset += len(line)
            if line.strip() and not line.lstrip().startswith('#'):
                last_value = offset
        cut = match.end() + last_value
        target_role = RENAMED_ROLES.get(role, role)
        definition = registry_definition(runtime, target_role)
        if role in RENAMED_ROLES and target_role in current:
            # Already registered: retire the duplicate stock name only.
            replacement = ''
            changes.append('retired stock registry alias ' + role)
        elif definition is None:
            replacement = ''
            changes.append('retired stock registry role ' + role)
        else:
            replacement = '[agents.' + target_role + ']\ndescription = ' + json.dumps(definition['description']) + '\nconfig_file = ' + json.dumps(definition['config_file']) + '\n'
            changes.append(('renamed ' + role + ' to ' if role != target_role else 'updated stock registry role ') + target_role)
        expected_roles = expected_config.setdefault('agents', {})
        expected_roles.pop(role, None)
        if replacement:
            expected_roles[target_role] = definition
        text = text[:match.start()] + replacement + text[cut:]
    actual_config = load_toml(text)
    # Text editing must preserve every value outside the intended stock roles.
    # This also rejects apparent headers inside TOML multiline strings.
    for config in (expected_config, actual_config):
        if config.get('agents') == {}:
            config.pop('agents')
    if actual_config != expected_config:
        raise ValueError('Registry text is ambiguous; no files changed. Review the config manually before upgrading.')
    return text, changes

def same_place(first, second):
    # Compares real locations, so letter case and symlinks cannot hide a match.
    return first.exists() and second.exists() and first.samefile(second)

def check_folder(folder, root, user_home):
    """Return the real path of the user's folder, or refuse an unsuitable one."""
    if not folder.is_dir():
        raise ValueError('Folder not found: ' + str(folder))
    folder = folder.resolve()
    if any(same_place(folder, place) for place in (user_home, *user_home.resolve().parents)):
        raise ValueError('That is the home folder or a folder above it. Choose the folder the user works in')
    settings = [user_home / name for name in ('.claude', '.codex', '.agents', '.fluency')]
    for place in (root, *settings):
        if any(same_place(parent, place) for parent in (folder, *folder.parents)):
            raise ValueError('That is inside ' + str(place) + '. Choose the folder the user works in')
    return folder

def global_copies(user_home, runtime, sources, history):
    """Report kit skills and workers in the user's home folder. Changes nothing."""
    state = user_home / '.fluency/install-manifests' / (runtime + '.json')
    installed = json.loads(state.read_text()) if state.is_file() else {}
    log = []
    for relative, wanted in sources.items():
        path = user_home / relative
        if not path.exists():
            continue
        actual = fingerprint(path)
        unedited = actual is not None and (actual == wanted or known_stock(history, installed, relative, actual))
        log.append('GLOBAL COPY ' + ('unedited' if unedited else 'edited/unknown') + ': ~/' + relative)
    return log

def install(root, home, runtime, apply=False, user_home=None):
    """Install into home: the user's folder, or their home folder for a global install."""
    home = home.absolute()
    user_home = home if user_home is None else user_home.absolute()
    if home.is_symlink():
        raise ValueError('Selected destination must not be a symlink')
    history = [json.loads(path.read_text()) for path in sorted((root / 'scripts').glob('previous*kit.json'))]
    if not history:
        raise ValueError('No stock release manifests found')
    known_roles = set().union(*(release['agent_registry'] for release in history))
    current_worker_roles = {path.stem.replace('-', '_') for path in (root / '.codex/agents').glob('*.toml')}
    skills = '.claude/skills' if runtime == 'claude' else '.agents/skills'
    agents = '.claude/agents' if runtime == 'claude' else '.codex/agents'
    state = home / '.fluency/install-manifests' / (runtime + '.json')
    if blocked_path(state, home):
        raise ValueError('Install manifest path contains a symlink; no changes made')
    installed = json.loads(state.read_text()) if state.exists() else {}
    new_state = dict(installed)
    log, pending = [], []
    protected_roles = set()
    if runtime == 'codex':
        config = home / '.codex/config.toml'
        if blocked_path(config, home):
            protected_roles.update(known_roles | current_worker_roles)
        elif config.exists():
            config_text = config.read_text()
            current_roles = load_toml(config_text).get('agents', {})
            supported_roles = {match.group(1) for match in REGISTRY_HEADER.finditer(config_text)}
            for role in known_roles | current_worker_roles:
                if role not in current_roles:
                    continue
                expected = registry_definition(root / '.codex', role)
                if role not in supported_roles or not (
                    known_registry(history, role, current_roles[role]) or
                    (expected is not None and current_roles[role] == expected)
                ):
                    protected_roles.add(role)
            # A custom alias can keep using a kit file even after its original
            # role is retired. Preserve targets of any surviving alias.
            for alias, entry in current_roles.items():
                if not isinstance(entry, dict) or not isinstance(entry.get('config_file'), str):
                    continue
                raw = entry['config_file']
                target = user_home / raw[2:] if raw.startswith('~/') else Path(raw)
                if not target.is_absolute():
                    target = config.parent / target
                for name in (*RETIRED, *(role.replace('_', '-') for role in current_worker_roles)):
                    role = name.replace('-', '_')
                    installed_path = home / '.codex/agents' / (name + '.toml')
                    if target.resolve() == installed_path.resolve() and alias != role:
                        protected_roles.add(role)
    sources = sorted((root / skills).iterdir()) + sorted((root / agents).glob('*'))
    for source in sources:
        if source.is_dir() and not (source / 'SKILL.md').is_file():
            continue
        relative = source.relative_to(root).as_posix()
        dest = home / relative
        if relative.startswith(agents + '/') and dest.stem.replace('-', '_') in protected_roles:
            log.append('PRESERVED worker with customised registry: ' + relative)
            continue
        wanted = fingerprint(source)
        if wanted is None:
            raise ValueError('Source contains a symlink: ' + relative)
        if blocked_path(dest, home):
            log.append('PRESERVED symlink: ' + relative)
            if relative.startswith(agents + '/'):
                protected_roles.add(dest.stem.replace('-', '_'))
            continue
        if not dest.exists():
            reason = 'NEW'
        else:
            actual = fingerprint(dest)
            if actual == wanted:
                log.append('UNCHANGED ' + relative)
                new_state[relative] = wanted
                continue
            if not known_stock(history, installed, relative, actual):
                log.append('PRESERVED customised/unknown: ' + relative)
                if relative.startswith(agents + '/'):
                    protected_roles.add(dest.stem.replace('-', '_'))
                continue
            reason = 'UPDATE stock'
        pending.append(('copy', source, dest, wanted))
        log.append(reason + ' ' + relative)
        new_state[relative] = wanted
    # Do not remove the old working route when its replacement is customised.
    for old_role, new_role in RENAMED_ROLES.items():
        if new_role in protected_roles:
            protected_roles.add(old_role)
    suffix = '.md' if runtime == 'claude' else '.toml'
    for name in RETIRED:
        relative = agents + '/' + name + suffix
        dest = home / relative
        if name.replace('-', '_') in protected_roles:
            log.append('PRESERVED legacy worker with customised registry: ' + relative)
            continue
        if blocked_path(dest, home):
            log.append('PRESERVED legacy symlink: ' + relative)
            protected_roles.add(name.replace('-', '_'))
        elif dest.exists():
            if known_stock(history, installed, relative, fingerprint(dest)):
                pending.append(('retire', None, dest, None))
                log.append('ARCHIVE retired stock agent ' + relative)
                new_state.pop(relative, None)
            else:
                log.append('PRESERVED customised/unknown legacy agent: ' + relative)
                protected_roles.add(name.replace('-', '_'))
    if runtime == 'codex':
        config = home / '.codex/config.toml'
        if blocked_path(config, home):
            log.append('PRESERVED config symlink')
        elif config.exists():
            old = config.read_text()
            updated, changes = migrate_registry(old, history, root / '.codex', protected_roles)
            log.extend(changes)
            if updated != old:
                pending.append(('config', updated, config, None))
    if not same_place(home, user_home):
        named = {source.relative_to(root).as_posix(): fingerprint(source) for source in sources
                 if source.is_file() or (source / 'SKILL.md').is_file()}
        named.update({agents + '/' + name + suffix: None for name in RETIRED})
        log.extend(global_copies(user_home, runtime, named, history))
    # All planning and validation happens before writes. Nothing unrelated is
    # copied, deleted or configured. Backups drop the leading dot (claude/skills,
    # not .claude/skills) so that no app loads a backed-up skill from them.
    if apply:
        backup_root = home / '.fluency/backups' / ('kit-' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
        if blocked_path(backup_root, home):
            raise ValueError('Backup path contains a symlink; no changes made')
        for kind, source, dest, wanted in pending:
            dest.parent.mkdir(parents=True, exist_ok=True)
            backup = backup_root / dest.relative_to(home).as_posix().lstrip('.')
            if dest.exists():
                backup.parent.mkdir(parents=True, exist_ok=True)
                if kind == 'config':
                    shutil.copy2(dest, backup)
                else:
                    # Prepare replacements fully before archiving a working copy.
                    pass
            if kind == 'retire':
                dest.rename(backup)
            elif kind == 'config':
                dest.write_text(source)
            else:
                with tempfile.TemporaryDirectory(prefix='.fluency-stage-', dir=dest.parent) as staging:
                    staged = Path(staging) / dest.name
                    if source.is_dir():
                        shutil.copytree(source, staged)
                    else:
                        shutil.copy2(source, staged)
                    if fingerprint(staged) != wanted:
                        raise ValueError('Staging verification failed: ' + str(dest))
                    if dest.exists():
                        dest.rename(backup)
                    try:
                        staged.rename(dest)
                    except Exception:
                        if backup.exists():
                            backup.rename(dest)
                        raise
        state.parent.mkdir(parents=True, exist_ok=True)
        state.write_text(json.dumps(new_state, indent=2) + '\n')
        if backup_root.exists():
            log.append('Backups: ' + str(backup_root))
    return log

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--runtime', required=True, choices=['claude', 'codex'])
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument('--folder', type=Path, help='The folder the user works in. The kit is installed there')
    target.add_argument('--home', type=Path, help='The home folder, for a global install. Only when the user explicitly asks for the kit in every project')
    parser.add_argument('--apply', action='store_true', help='Apply the printed plan; otherwise preview only')
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    try:
        if args.folder is not None:
            user_home = Path.home()
            destination = check_folder(args.folder, root, user_home)
        else:
            user_home, destination = None, args.home
        log = install(root, destination, args.runtime, args.apply, user_home)
    except ValueError as error:
        raise SystemExit('Stopped. ' + str(error))
    print('Destination: ' + str(destination))
    for line in log:
        print(line)
    if any(line.startswith('GLOBAL COPY') for line in log):
        print('The kit is also installed globally. See "If the kit is already installed globally" in AGENTS.md.')
    print('Applied safe changes; review every PRESERVED item.' if args.apply else 'Preview only. Add --apply to install safe changes.')

if __name__ == '__main__':
    main()
