"""Opt-in local technical lessons. Confirmation is an attestation, not independent verification."""
import argparse
from contextlib import contextmanager
import datetime as dt
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
from urllib.parse import urlsplit
import uuid

from consistency import array, date, obj, read_json, require, token

DEFAULT = Path.home() / '.agents/memory/skill-prompt-architect/knowledge.sqlite3'
SCHEMA = 1
SHA = re.compile(r'[0-9a-f]{64}\Z')
SENSITIVE = re.compile(r'(?i)(?:-----BEGIN [^-]+KEY-----|\b(?:api[_ -]?key|password|secret|token)\s*[:=]\s*\S+|\b(?:bearer|basic)\s+[A-Za-z0-9+/_.=-]{12,}|\b(?:sk-[A-Za-z0-9_-]{12,}|gh[pousr]_[A-Za-z0-9]{20,})|(?<![A-Za-z0-9])[A-Za-z]:[\\/]|/(?:home|Users|mnt|var|tmp)/)')


def today():
    return dt.datetime.now(dt.timezone.utc).date()


def dump(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


def short_text(value):
    require(isinstance(value, str) and 1 <= len(value.strip()) <= 500 and len(value) <= 500, 'expected short paraphrase (1–500 characters)')
    require(not any(ord(c) < 32 or ord(c) == 127 for c in value), 'control characters are not allowed')
    require(not SENSITIVE.search(value), 'possible secret or private path; paraphrase before saving')
    return value.strip()


def scope(domain, stack, project=None):
    tags = [token(x).lower() for x in array(stack, 16)]
    return {'domain': token(domain).lower(), 'stack': sorted(set(tags)), 'project': token(project) if project is not None else None}


def evidence(value, current):
    obj(value, ('kind', 'reference', 'observed_on', 'ttl_days'))
    kind, ref = value['kind'], value['reference']
    require(kind in ('official_documentation', 'observed_test', 'observed_contract'), 'unsupported evidence kind')
    require(isinstance(ref, str) and 1 <= len(ref) <= 512 and not any(ord(c) < 33 or ord(c) > 126 for c in ref), 'invalid evidence reference')
    if kind == 'official_documentation':
        parsed = urlsplit(ref)
        require(parsed.scheme == 'https' and parsed.hostname and '.' in parsed.hostname and not parsed.username and not parsed.password and not parsed.query and not parsed.fragment and parsed.port in (None, 443), 'use public HTTPS documentation URL without credentials, query or fragment')
        require(not SENSITIVE.search(ref), 'possible sensitive reference')
    else:
        require(SHA.fullmatch(ref), 'observed evidence must reference a SHA-256 digest of the private evidence artifact')
    observed = date(value['observed_on'])
    ttl = value['ttl_days']
    require(type(ttl) is int and 1 <= ttl <= 365, 'ttl_days must be 1–365')
    require(observed <= current, 'evidence date cannot be in the future')
    expires = observed + dt.timedelta(days=ttl)
    require(current <= expires, 'evidence already expired; recheck it before confirmation')
    return dict(value, expires_on=expires.isoformat())


@contextmanager
def connect(path, *, create=False, write=False):
    path = Path(path)
    if not path.exists() and not create:
        yield None
        return
    if create:
        path.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
        fd = os.open(path, os.O_CREAT | os.O_RDWR, 0o600)
        os.close(fd)
    db = sqlite3.connect(path.resolve().as_uri() + ('?mode=rw' if write or create else '?mode=ro'), uri=True, timeout=5)
    db.row_factory = sqlite3.Row
    try:
        if write or create:
            db.execute('BEGIN IMMEDIATE')
        version = db.execute('PRAGMA user_version').fetchone()[0]
        if version == 0 and create:
            db.execute('CREATE TABLE settings (id INTEGER PRIMARY KEY CHECK(id=1), enabled INTEGER NOT NULL CHECK(enabled IN (0,1)))')
            db.execute('INSERT INTO settings VALUES (1,0)')
            db.execute('CREATE TABLE lessons (id TEXT PRIMARY KEY, context TEXT NOT NULL, problem TEXT NOT NULL, recommendation TEXT NOT NULL, status TEXT NOT NULL, evidence TEXT, created TEXT NOT NULL)')
            db.execute('PRAGMA user_version=1')
            version = SCHEMA
        require(version == SCHEMA, 'unsupported technical knowledge schema; preserve the database')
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
    require(enabled(db), 'technical knowledge memory is off; enable explicitly first')


def add(db, value, current):
    active(db)
    obj(value, ('domain', 'stack', 'problem', 'recommendation'), ('project',))
    ctx = scope(value['domain'], value['stack'], value.get('project'))
    problem, recommendation = short_text(value['problem']), short_text(value['recommendation'])
    require(not db.execute('SELECT 1 FROM lessons WHERE context=? AND problem=? AND recommendation=? AND status != ?', (dump(ctx), problem, recommendation, 'revoked')).fetchone(), 'duplicate lesson; confirm or revalidate existing record')
    ident = uuid.uuid4().hex
    db.execute('INSERT INTO lessons VALUES (?,?,?,?,?,?,?)', (ident, dump(ctx), problem, recommendation, 'candidate', None, current.isoformat()))
    return {'id': ident, 'status': 'candidate'}


def confirm(db, ident, value, current):
    active(db)
    record = db.execute('SELECT status,evidence FROM lessons WHERE id=?', (token(ident),)).fetchone()
    require(record is not None and record['status'] != 'revoked', 'unknown or revoked lesson')
    proof = evidence(value, current)
    if record['evidence']:
        prior = json.loads(record['evidence'])
        require(date(proof['observed_on']) >= date(prior['observed_on']), 'cannot replace newer evidence with older evidence')
        require(proof['observed_on'] != prior['observed_on'] or proof['expires_on'] <= prior['expires_on'], 'extension requires a new observation date')
    db.execute('UPDATE lessons SET status=?,evidence=? WHERE id=?', ('confirmed', dump(proof), ident))
    return {'id': ident, 'status': 'confirmed', 'expires_on': proof['expires_on'], 'note': 'User-authorized evidence attestation; CLI did not verify the source.'}


def records(db, current):
    if db is None:
        return []
    result = []
    for row in db.execute('SELECT * FROM lessons ORDER BY created DESC,id'):
        item = dict(row)
        item['context'] = json.loads(item['context'])
        item['evidence'] = json.loads(item['evidence']) if item['evidence'] else None
        if item['status'] == 'confirmed' and current > date(item['evidence']['expires_on']):
            item['status'] = 'stale'
        result.append(item)
    return result


def retrieve(db, ctx, current, limit=8):
    require(type(limit) is int and 1 <= limit <= 32, 'limit must be 1–32')
    if not enabled(db):
        return {'enabled': False, 'lessons': []}
    result = []
    for row in records(db, current):
        saved = row['context']
        if row['status'] != 'confirmed' or saved['domain'] != ctx['domain'] or not set(saved['stack']) <= set(ctx['stack']):
            continue
        if saved['project'] is not None and saved['project'] != ctx['project']:
            continue
        result.append(row)
    result.sort(key=lambda r: (r['context']['project'] is not None, len(r['context']['stack']), r['evidence']['observed_on'], r['id']), reverse=True)
    return {'enabled': True, 'lessons': result[:limit], 'note': 'Advisory evidence attestations only; recheck material claims and conflicts.'}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--db', type=Path, default=DEFAULT)
    sub = p.add_subparsers(dest='command', required=True)
    for name in ('status', 'enable', 'disable', 'export'):
        sub.add_parser(name)
    add_p = sub.add_parser('add'); add_p.add_argument('json')
    confirm_p = sub.add_parser('confirm'); confirm_p.add_argument('id'); confirm_p.add_argument('json'); confirm_p.add_argument('--confirm', action='store_true')
    ctx = sub.add_parser('context'); ctx.add_argument('--domain', required=True); ctx.add_argument('--stack', nargs='*', default=[]); ctx.add_argument('--project'); ctx.add_argument('--limit', type=int, default=8)
    for name in ('revoke', 'forget'):
        sub.add_parser(name).add_argument('id')
    sub.add_parser('forget-project').add_argument('project')
    sub.add_parser('reset').add_argument('--confirm', action='store_true')
    args = p.parse_args(argv)
    cmd = args.command
    current = today()
    try:
        with connect(args.db, create=cmd == 'enable', write=cmd not in ('status', 'context', 'export')) as db:
            if cmd in ('enable', 'disable'):
                if db is not None:
                    db.execute('UPDATE settings SET enabled=? WHERE id=1', (int(cmd == 'enable'),))
                result = {'enabled': cmd == 'enable'}
            elif cmd == 'status':
                counts = {k: 0 for k in ('candidate', 'confirmed', 'stale', 'revoked')}
                for row in records(db, current):
                    counts[row['status']] += 1
                result = {'enabled': enabled(db), 'initialized': db is not None, 'counts': counts}
            elif cmd == 'export':
                result = {'schema': SCHEMA, 'enabled': enabled(db), 'lessons': records(db, current)}
            elif cmd == 'context':
                result = retrieve(db, scope(args.domain, args.stack, args.project), current, args.limit)
            elif cmd == 'add':
                result = add(db, read_json(args.json), current)
            elif cmd == 'confirm':
                require(args.confirm, 'explicit confirmation required')
                result = confirm(db, args.id, read_json(args.json), current)
            elif cmd in ('forget', 'revoke'):
                require(db is not None, 'no knowledge database initialized')
                ident = token(args.id)
                sql = 'DELETE FROM lessons WHERE id=?' if cmd == 'forget' else "UPDATE lessons SET status='revoked' WHERE id=?"
                changed = db.execute(sql, (ident,)).rowcount
                result = {'affected': changed}
            elif cmd == 'forget-project':
                require(db is not None, 'no knowledge database initialized')
                project = token(args.project)
                ids = [r['id'] for r in records(db, current) if r['context']['project'] == project]
                db.executemany('DELETE FROM lessons WHERE id=?', [(i,) for i in ids])
                result = {'affected': len(ids)}
            elif cmd == 'reset':
                require(args.confirm, 'reset requires explicit confirmation')
                if db is not None:
                    db.execute('DELETE FROM lessons')
                    db.execute('UPDATE settings SET enabled=0 WHERE id=1')
                result = {'enabled': False, 'status': 'reset', 'note': 'Logical deletion only; external backups and exports are not removed.'}
        print(dump(result))
        return 0
    except (ValueError, TypeError, KeyError, OSError, sqlite3.Error, OverflowError) as exc:
        print(dump({'error': str(exc)}), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
