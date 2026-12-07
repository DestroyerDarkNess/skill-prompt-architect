"""Local skill inventory and evidence-anchored advisory graph (no inference or execution)."""
import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import stat
import sys

from consistency import array, obj, read_json, require, token

DEFAULT = Path.home() / '.agents/memory/skill-prompt-architect/intelligence.sqlite3'
SCOPES = ('global', 'project', 'host')
RELATIONS = ('overlap', 'conflict', 'complementary', 'equivalent', 'depends_on')
NAME = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*\Z')
SHA = re.compile(r'[0-9a-f]{64}\Z')
MAX_FILE = 1024 * 1024
MAX_SKILLS = 2048


def digest(data):
    return hashlib.sha256(data).hexdigest()


def dump(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':'))


def fingerprint(value):
    return digest(dump(value).encode('utf-8'))


def parse(raw):
    text = raw.decode('utf-8-sig')
    lines = text.splitlines()
    require(lines and lines[0] == '---', 'missing frontmatter')
    require('---' in lines[1:], 'unterminated frontmatter')
    end = lines.index('---', 1)
    names = [m.group(1).strip(' \t\'"') for line in lines[1:end] if (m := re.fullmatch(r'name:\s*(.+)', line))]
    require(len(names) == 1 and len(names[0]) <= 64 and NAME.fullmatch(names[0]), 'unsupported or invalid skill name')
    require(any(line.strip() for line in lines[end+1:]), 'empty instructions')
    # Fingerprint the whole entry file, not its claimed version or folder name.
    return names[0], lines


def read_skill(path):
    require(stat.S_ISREG(path.stat().st_mode), 'not a regular file')
    with path.open('rb') as stream:
        raw = stream.read(MAX_FILE + 1)
    require(len(raw) <= MAX_FILE, 'skill exceeds size limit')
    name, lines = parse(raw)
    return name, digest(raw), lines


def scan(roots, follow=False):
    """Scan explicitly supplied directories, one level only. Paths are transient."""
    require(0 < len(roots) <= 64, 'provide 1–64 explicit scoped roots')
    entries, paths, issues = {}, {}, []
    observed = 0
    for spec in roots:
        scope, sep, value = spec.partition('=')
        require(sep and scope in SCOPES and value, 'root format: global|project|host=PATH')
        root = Path(value).expanduser()
        if not root.is_dir():
            issues.append({'path': str(root), 'reason': 'missing or unreadable root'})
            continue
        try:
            direct = root / 'SKILL.md'
            candidates = [direct] if direct.exists() or direct.is_symlink() else [p / 'SKILL.md' for p in sorted(root.iterdir()) if p.is_dir() or p.is_symlink()]
            for path in candidates:
                if not path.exists() and not path.is_symlink():
                    if path.parent.is_symlink() and not path.parent.exists():
                        issues.append({'path': str(path.parent), 'reason': 'broken directory link'})
                    continue
                observed += 1
                require(observed <= MAX_SKILLS, 'inventory exceeds scan limit')
                if not follow and (path.is_symlink() or (path.parent != root and path.parent.is_symlink())):
                    issues.append({'path': str(path), 'reason': 'symlink skipped; authorize following explicitly'})
                    continue
                try:
                    name, sha, _ = read_skill(path)
                    ident = fingerprint([scope, name, sha])
                    entries[ident] = {'id': ident, 'scope': scope, 'name': name, 'sha256': sha}
                    paths.setdefault(ident, []).append(str(path.absolute()))
                except (OSError, ValueError) as exc:
                    issues.append({'path': str(path), 'reason': type(exc).__name__ + ': invalid or unreadable skill'})
        except OSError:
            issues.append({'path': str(root), 'reason': 'directory enumeration failed'})
    skills = sorted(entries.values(), key=lambda s: (s['name'], s['scope'], s['sha256']))
    groups = {}
    for row in skills:
        groups.setdefault(row['name'], []).append(row['id'])
    return {'complete': not issues, 'skills': skills, 'paths': paths, 'issues': issues,
            'duplicate_names': {k: v for k, v in groups.items() if len(v) > 1},
            'fingerprint': fingerprint(skills), 'note': 'Filesystem candidates only; verify actual host availability separately.'}


@contextmanager
def connect(path, create=False, write=False):
    path = Path(path)
    if not path.exists() and not create:
        yield None
        return
    if create:
        path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        fd = os.open(path, os.O_CREAT | os.O_RDWR, 0o600)
        os.close(fd)
    db = sqlite3.connect(path.resolve().as_uri() + ('?mode=rw' if create or write else '?mode=ro'), uri=True, timeout=5)
    db.row_factory = sqlite3.Row
    try:
        if write or create:
            db.execute('BEGIN IMMEDIATE')
        version = db.execute('PRAGMA user_version').fetchone()[0]
        if version == 0 and create:
            for sql in (
                'CREATE TABLE settings (id INTEGER PRIMARY KEY CHECK(id=1), enabled INTEGER NOT NULL CHECK(enabled IN (0,1)))',
                'INSERT INTO settings VALUES (1,0)',
                'CREATE TABLE inventories (alias TEXT PRIMARY KEY, data TEXT NOT NULL)',
                'CREATE TABLE profiles (inventory TEXT, skill TEXT, context TEXT, data TEXT NOT NULL, PRIMARY KEY(inventory,skill,context))',
                'CREATE TABLE edges (inventory TEXT, edge TEXT, a TEXT, b TEXT, context TEXT, data TEXT NOT NULL, PRIMARY KEY(inventory,edge))',
                'PRAGMA user_version=1',
            ):
                db.execute(sql)
            version = 1
        require(version == 1, 'unsupported intelligence schema; preserve database')
        yield db
        if write or create:
            db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def enabled(db):
    return db is not None and bool(db.execute('SELECT enabled FROM settings WHERE id=1').fetchone()[0])


def active(db):
    require(enabled(db), 'skill intelligence is off; enable explicitly')


def saved(db, alias):
    row = db.execute('SELECT data FROM inventories WHERE alias=?', (token(alias),)).fetchone()
    return json.loads(row[0]) if row else None


def changes(old, new):
    previous = {x['id']: x for x in (old or {}).get('skills', [])}
    current = {x['id']: x for x in new['skills']}
    removed = set(previous) - set(current)
    added = set(current) - set(previous)
    changed = sorted({(previous[i]['scope'], previous[i]['name']) for i in removed} & {(current[i]['scope'], current[i]['name']) for i in added})
    return {'added': sorted(added), 'removed': sorted(removed), 'changed_names': [{'scope': a, 'name': b} for a, b in changed], 'unchanged': len(set(previous) & set(current))}


def sync(db, alias, live):
    active(db)
    require(live['complete'], 'incomplete scan; cached inventory left unchanged')
    old = saved(db, alias)
    delta = changes(old, live)
    # Retire stale incident edges and profiles, even if an older revision later reappears.
    for ident in delta['removed']:
        db.execute('DELETE FROM profiles WHERE inventory=? AND skill=?', (alias, ident))
        db.execute('DELETE FROM edges WHERE inventory=? AND (a=? OR b=?)', (alias, ident, ident))
    data = {k: live[k] for k in ('skills', 'duplicate_names', 'fingerprint')}
    db.execute('INSERT OR REPLACE INTO inventories VALUES (?,?)', (alias, dump(data)))
    return dict(delta, inventory=alias, fingerprint=live['fingerprint'])


def fresh(db, alias, live):
    active(db)
    require(live['complete'], 'incomplete scan; cannot reuse cached annotations')
    old = saved(db, alias)
    require(old is not None and old['fingerprint'] == live['fingerprint'], 'inventory missing or changed; sync explicitly before reuse')
    return {x['id']: x for x in old['skills']}


def context(value):
    obj(value, ('domain', 'stack'))
    return {'domain': token(value['domain']).lower(), 'stack': sorted(set(token(x).lower() for x in array(value['stack'], 32)))}


def anchor(live, ident, value):
    obj(value, ('start', 'end', 'sha256'))
    start, end = value['start'], value['end']
    require(type(start) is int and type(end) is int and 1 <= start <= end <= start + 99, 'invalid evidence line range (1–100 lines)')
    require(isinstance(value['sha256'], str) and SHA.fullmatch(value['sha256']), 'invalid evidence hash')
    require(ident in live['paths'], 'skill not in fresh scan')
    _, sha, lines = read_skill(Path(live['paths'][ident][0]))
    require(any(x['id'] == ident and x['sha256'] == sha for x in live['skills']), 'skill changed during evidence check')
    require(end <= len(lines), 'line range exceeds file')
    excerpt = '\n'.join(lines[start-1:end]).encode('utf-8')
    require(digest(excerpt) == value['sha256'], 'evidence hash mismatch')
    return dict(value)


def add_profile(db, alias, live, value):
    ids = fresh(db, alias, live)
    obj(value, ('skill', 'context', 'capabilities'))
    ident = value['skill']
    require(isinstance(ident, str) and ident in ids, 'unknown skill ID')
    ctx = context(value['context'])
    caps = []
    for item in array(value['capabilities'], 64):
        obj(item, ('tag', 'evidence'))
        caps.append({'tag': token(item['tag']).lower(), 'evidence': anchor(live, ident, item['evidence'])})
    require(caps and len({x['tag'] for x in caps}) == len(caps), 'capabilities must be nonempty and unique')
    data = {'skill': ident, 'context': ctx, 'capabilities': caps, 'status': 'agent_attested'}
    db.execute('INSERT OR REPLACE INTO profiles VALUES (?,?,?,?)', (alias, ident, dump(ctx), dump(data)))
    return data


def add_edge(db, alias, live, value):
    ids = fresh(db, alias, live)
    obj(value, ('a', 'b', 'kind', 'context', 'tag', 'evidence_a', 'evidence_b'))
    a, b, kind = value['a'], value['b'], value['kind']
    require(isinstance(a, str) and isinstance(b, str) and a in ids and b in ids and a != b, 'edge needs two distinct current skill IDs')
    require(kind in RELATIONS, 'unknown relation kind')
    ctx, tag = context(value['context']), token(value['tag']).lower()
    ea, eb = anchor(live, a, value['evidence_a']), anchor(live, b, value['evidence_b'])
    if kind != 'depends_on' and a > b:
        a, b, ea, eb = b, a, eb, ea
    eid = fingerprint([a, b, kind, ctx, tag])
    data = {'id': eid, 'a': a, 'b': b, 'kind': kind, 'context': ctx, 'tag': tag, 'evidence_a': ea, 'evidence_b': eb, 'status': 'agent_attested'}
    db.execute('INSERT OR REPLACE INTO edges VALUES (?,?,?,?,?,?)', (alias, eid, a, b, dump(ctx), dump(data)))
    return data


def graph(db, alias, live, ctx):
    fresh(db, alias, live)
    # Exact context only. No implicit cross-stack transfer of conflicts or equivalence.
    profiles = [json.loads(r[0]) for r in db.execute('SELECT data FROM profiles WHERE inventory=? AND context=? ORDER BY skill', (alias, dump(ctx)))]
    edges = [json.loads(r[0]) for r in db.execute('SELECT data FROM edges WHERE inventory=? AND context=? ORDER BY edge', (alias, dump(ctx)))]
    return {'inventory': alias, 'fingerprint': live['fingerprint'], 'skills': live['skills'], 'duplicate_names': live['duplicate_names'],
            'profiles': profiles, 'edges': edges, 'note': 'Anchored agent assessments, not verified semantic truth or host activation. Reinspect instructions and apply the selected workflow independently.'}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--db', type=Path, default=DEFAULT)
    sub = p.add_subparsers(dest='command', required=True)
    for cmd in ('status', 'enable', 'disable', 'export'):
        sub.add_parser(cmd)
    sub.add_parser('reset').add_argument('--confirm', action='store_true')
    sub.add_parser('forget-inventory').add_argument('inventory')
    for cmd in ('scan', 'sync', 'graph', 'profile', 'relate', 'anchor'):
        s = sub.add_parser(cmd)
        s.add_argument('--root', action='append', required=True)
        s.add_argument('--follow-symlinks', action='store_true')
        if cmd not in ('scan', 'anchor'):
            s.add_argument('--inventory', required=True)
        if cmd in ('profile', 'relate'):
            s.add_argument('json')
        if cmd == 'graph':
            s.add_argument('--domain', required=True)
            s.add_argument('--stack', nargs='*', default=[])
        if cmd == 'anchor':
            s.add_argument('skill'); s.add_argument('start', type=int); s.add_argument('end', type=int)
    args = p.parse_args(argv)
    cmd = args.command
    try:
        if cmd in ('scan', 'sync', 'graph', 'profile', 'relate', 'anchor'):
            live = scan(args.root, args.follow_symlinks)
            if cmd == 'scan':
                print(dump(live)); return 0 if live['complete'] else 3
            if cmd == 'anchor':
                require(live['complete'] and args.skill in live['paths'], 'complete scan and current skill required')
                _, _, lines = read_skill(Path(live['paths'][args.skill][0]))
                require(1 <= args.start <= args.end <= min(len(lines), args.start + 99), 'invalid evidence line range')
                value = {'start': args.start, 'end': args.end, 'sha256': digest('\n'.join(lines[args.start-1:args.end]).encode('utf-8'))}
                print(dump(anchor(live, args.skill, value))); return 0
        with connect(args.db, create=cmd == 'enable', write=cmd not in ('status', 'export', 'graph')) as db:
            if cmd in ('enable', 'disable'):
                if db is not None:
                    db.execute('UPDATE settings SET enabled=? WHERE id=1', (int(cmd == 'enable'),))
                result = {'enabled': cmd == 'enable'}
            elif cmd == 'status':
                result = {'enabled': enabled(db), 'initialized': db is not None, 'inventories': db.execute('SELECT COUNT(*) FROM inventories').fetchone()[0] if db else 0}
            elif cmd == 'export':
                result = {'enabled': enabled(db), 'inventories': [], 'profiles': [], 'edges': []}
                if db:
                    for table in ('inventories', 'profiles', 'edges'):
                        result[table] = [{('alias' if table == 'inventories' else 'inventory'): r[0], 'data': json.loads(r[1])} for r in db.execute('SELECT '+('alias' if table == 'inventories' else 'inventory')+',data FROM '+table)]
            elif cmd in ('reset', 'forget-inventory'):
                if cmd == 'reset':
                    require(args.confirm, 'reset requires --confirm')
                if db is not None:
                    for table in ('profiles', 'edges', 'inventories'):
                        if cmd == 'reset':
                            db.execute('DELETE FROM '+table)
                        else:
                            db.execute('DELETE FROM '+table+' WHERE '+('alias' if table == 'inventories' else 'inventory')+'=?', (token(args.inventory),))
                    if cmd == 'reset':
                        db.execute('UPDATE settings SET enabled=0 WHERE id=1')
                result = {'operation': cmd, 'done': True}
            elif cmd == 'sync':
                result = sync(db, token(args.inventory), live)
            elif cmd == 'profile':
                result = add_profile(db, token(args.inventory), live, read_json(args.json))
            elif cmd == 'relate':
                result = add_edge(db, token(args.inventory), live, read_json(args.json))
            else:
                result = graph(db, token(args.inventory), live, context({'domain': args.domain, 'stack': args.stack}))
        print(dump(result)); return 0
    except (ValueError, TypeError, KeyError, OSError, sqlite3.Error) as exc:
        print(dump({'error': str(exc)}), file=sys.stderr); return 2


if __name__ == '__main__':
    sys.exit(main())
