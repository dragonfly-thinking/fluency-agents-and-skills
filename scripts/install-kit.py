#!/usr/bin/env python3
"""Preview or safely install the kit. Requires Python 3.11+. No network access."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile
import tomllib

RETIRED = ('writing-editor', 'project-planner', 'web-searcher')
REGISTRY_HEADER = re.compile(r'(?m)^\[agents\.([A-Za-z0-9_]+)\][ \t]*(?:#[^\n]*)?\n')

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

def migrate_registry(text, previous, runtime, protected_roles=()):
    """Change only exact known stock agent tables, preserving all unrelated text."""
    parsed = tomllib.loads(text)
    current = parsed.get('agents', {})
    changes = []
    matches = list(REGISTRY_HEADER.finditer(text))
    for match in reversed(matches):
        role = match.group(1)
        if role not in previous['agent_registry']:
            continue
        if role in protected_roles:
            changes.append('PRESERVED registry for customised/unknown worker ' + role)
            continue
        current_definition = runtime / 'agents' / (role.replace('_', '-') + '.toml')
        if current_definition.exists():
            new_definition = tomllib.loads(current_definition.read_text())
            expected = {'description': new_definition['description'], 'config_file': 'agents/' + role.replace('_', '-') + '.toml'}
            if current.get(role) == expected:
                continue
        if current.get(role) != previous['agent_registry'][role]:
            changes.append('PRESERVED customised registry role ' + role)
            continue
        # Stop at any next table, not just another agent table. Preserve comments
        # and blank lines following the last key/value line.
        next_table = re.search(r'(?m)^\[', text[match.end():])
        end = match.end() + next_table.start() if next_table else len(text)
        segment = text[match.end():end]
        last_value = 0
        offset = 0
        for line in segment.splitlines(keepends=True):
            offset += len(line)
            if line.strip() and not line.lstrip().startswith('#'):
                last_value = offset
        cut = match.end() + last_value
        if role.replace('_', '-') in RETIRED:
            replacement = ''
            changes.append('retired stock registry role ' + role)
        else:
            definition = tomllib.loads((runtime / 'agents' / (role.replace('_', '-') + '.toml')).read_text())
            replacement = '[agents.' + role + ']\ndescription = ' + json.dumps(definition['description']) + '\nconfig_file = "agents/' + role.replace('_', '-') + '.toml"\n'
            changes.append('updated stock registry role ' + role)
        text = text[:match.start()] + replacement + text[cut:]
    tomllib.loads(text)  # Never write an invalid TOML result.
    return text, changes

def install(root, home, runtime, apply=False):
    home = home.absolute()
    if home.is_symlink():
        raise ValueError('Selected home must not be a symlink')
    previous = json.loads((root / 'scripts/previous-kit.json').read_text())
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
            protected_roles.update(previous['agent_registry'])
        elif config.exists():
            config_text = config.read_text()
            current_roles = tomllib.loads(config_text).get('agents', {})
            supported_roles = {match.group(1) for match in REGISTRY_HEADER.finditer(config_text)}
            for role, original in previous['agent_registry'].items():
                if role not in current_roles:
                    continue
                if role not in supported_roles:
                    protected_roles.add(role)
                    continue
                if current_roles[role] == original:
                    continue
                definition_path = root / '.codex/agents' / (role.replace('_', '-') + '.toml')
                expected = None
                if definition_path.exists():
                    definition = tomllib.loads(definition_path.read_text())
                    expected = {'description': definition['description'], 'config_file': 'agents/' + role.replace('_', '-') + '.toml'}
                if current_roles[role] != expected:
                    protected_roles.add(role)
            # A custom alias can keep using a kit file even after its original
            # role is retired. Preserve targets of any surviving alias.
            for alias, entry in current_roles.items():
                if not isinstance(entry, dict) or not isinstance(entry.get('config_file'), str):
                    continue
                raw = entry['config_file']
                target = home / raw[2:] if raw.startswith('~/') else Path(raw)
                if not target.is_absolute():
                    target = config.parent / target
                for name in (*RETIRED, 'critical-friend', 'fact-checker', 'vault-librarian'):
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
            if actual is None or actual not in (installed.get(relative), stock_fingerprint(previous, relative)):
                log.append('PRESERVED customised/unknown: ' + relative)
                if relative.startswith(agents + '/'):
                    protected_roles.add(dest.stem.replace('-', '_'))
                continue
            reason = 'UPDATE stock'
        pending.append(('copy', source, dest, wanted))
        log.append(reason + ' ' + relative)
        new_state[relative] = wanted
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
            if fingerprint(dest) == stock_fingerprint(previous, relative):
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
            updated, changes = migrate_registry(old, previous, root / '.codex', protected_roles)
            log.extend(changes)
            if updated != old:
                pending.append(('config', updated, config, None))
    # All planning and validation happens before writes. Backups are outside
    # discovery folders. Nothing unrelated is copied, deleted or configured.
    if apply:
        backup_root = home / '.fluency/backups' / ('kit-' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
        if blocked_path(backup_root, home):
            raise ValueError('Backup path contains a symlink; no changes made')
        for kind, source, dest, wanted in pending:
            dest.parent.mkdir(parents=True, exist_ok=True)
            backup = backup_root / dest.relative_to(home)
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
    parser.add_argument('--home', type=Path, default=Path.home(), help='Target user home (also useful for isolated tests)')
    parser.add_argument('--apply', action='store_true', help='Apply the printed plan; otherwise preview only')
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    for line in install(root, args.home, args.runtime, args.apply):
        print(line)
    print('Applied safe changes; review every PRESERVED item.' if args.apply else 'Preview only. Add --apply to install safe changes.')

if __name__ == '__main__':
    main()
