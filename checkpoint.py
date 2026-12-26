"""A small, local handoff for one task. Only fingerprints files chosen by the user."""
import argparse
import hashlib
import json
import os
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path


def fingerprint(name):
    path = Path(name)
    if path.is_absolute() or '..' in path.parts or not path.parts:
        raise ValueError('Choose a relative path inside this workspace.')
    if any(part.startswith('.') for part in path.parts) or path.suffix.lower() in {
        '.pem', '.key', '.pfx', '.db', '.sqlite', '.bin', '.kdbx'
    }:
        raise ValueError('Choose a non-sensitive project file.')
    resolved = path.resolve()
    if not resolved.is_relative_to(Path.cwd()) or not resolved.is_file():
        raise ValueError('Missing file or outside workspace.')
    with resolved.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def note(value):
    text = ' '.join(value.split())
    if not 1 <= len(text) <= 180:
        raise ValueError('Each note needs 1 to 180 characters.')
    if re.search(r'@|(?:\d[ ()+.-]*){9,}|https?://|bearer\s|sk-[\w-]{8,}|password\s*[:=]',text,re.I):
        raise ValueError('Remove contact details, URLs and secrets from notes.')
    return text


def changes(files):
    for name, digest in files.items():
        try:
            current = fingerprint(name)
        except (OSError, ValueError):
            yield 'UNAVAILABLE', name
        else:
            if digest != current:
                yield 'CHANGED', name


def save(args, target):
    old = None
    if target.exists():
        old = json.loads(target.read_text(encoding='utf-8'))
        if not args.file:
            args.file = list(old['files'])
    if len(args.file)>8:
        raise ValueError('Track up to eight relevant files per task.')
    data = {'saved': datetime.now(timezone.utc).isoformat(timespec='seconds'),
            'goal':note(args.goal), 'verified':note(args.done), 'next':note(args.next),
            'pending':note(args.pending) if args.pending else '',
            'files':{name:fingerprint(name) for name in args.file}}
    if old is not None:
        if old['pending'] and not args.resolved and old['pending'] != data['pending']:
            raise ValueError('Check the external receipt before clearing a pending action with --resolved.')
        if not args.reviewed and any(data['files'].get(k) != v for k,v in old['files'].items()):
            raise ValueError('Tracked inputs changed or were dropped. Review them and rerun the relevant checks before saving with --reviewed.')
    target.parent.mkdir(exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=target.parent, mode='w', encoding='utf-8', delete=False) as tmp:
        json.dump(data,tmp,ensure_ascii=False,indent=2)
    os.replace(tmp.name,target)


def resume(target):
    data = json.loads(target.read_text(encoding='utf-8'))
    print('Saved UTC',data['saved'])
    print('Goal —',data['goal'])
    changed = list(changes(data['files']))
    print('Prior result needs review —' if changed else 'Last verified —', data['verified'])
    if data['pending']:
        print('HOLD — check receipt before repeating:',data['pending'])
    for status, name in changed:
        print(status,name)
    print('Files unchanged',len(data['files'])-len(changed),'of',len(data['files']))
    print('Next after review —',data['next'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('task',help='Local task name, e.g. report')
    parser.add_argument('--goal')
    parser.add_argument('--done')
    parser.add_argument('--next')
    parser.add_argument('--pending',help='External action with an uncertain result')
    parser.add_argument('--resolved',action='store_true')
    parser.add_argument('--reviewed', action='store_true', help='Acknowledge reviewed file changes')
    parser.add_argument('--file',action='append',default=[])
    args = parser.parse_args()
    if not re.fullmatch('[a-z0-9][a-z0-9-]{0,39}',args.task):
        parser.error('Use a short lowercase task name.')
    target = Path('.resume-light') / (args.task+'.json')
    if target.parent.is_symlink() or target.is_symlink() or not target.resolve().is_relative_to(Path.cwd()):
        parser.error('Choose a local checkpoint directory.')
    try:
        if any([args.goal,args.done,args.next,args.pending,args.resolved,args.reviewed,args.file]):
            if not all([args.goal,args.done,args.next]):
                parser.error('Saving needs --goal, --done and --next.')
            save(args,target)
        resume(target)
    except (ValueError, OSError, KeyError) as exc:
        parser.error(str(exc))


if __name__=='__main__':
    main()
