#!/usr/bin/env python3
"""Local, opt-in adaptive memory. Python 3.9+, standard library only."""
import argparse
import datetime as dt
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
import uuid
from contextlib import contextmanager

SCHEMA = 1
DEFAULT = Path.home() / '.agents' / 'memory' / 'skill-prompt-architect' / 'memory.sqlite3'
PREFERENCES = {
    'architecture': {'modular', 'layered', 'hexagonal', 'simple', 'contextual'},
    'quality': {'standard', 'high'}, 'testing': {'minimal', 'standard', 'comprehensive'},
    'selection_mode': {'Light', 'Full'},
    'selection_profile': {'Minimal', 'Balanced', 'Comprehensive'},
    'specificity': {'concise', 'standard', 'high'},
    'planning': {'plan-first', 'execute-now', 'contextual'},
    'tooling': {'modern', 'existing', 'contextual'},
    'dependencies': {'minimal', 'standard', 'contextual'},
    'typing': {'strict', 'standard', 'contextual'},
    'async_io': {'prefer', 'contextual'},
    'project_configuration': {'pyproject.toml', 'requirements.txt', 'contextual'},
    'response_language': {'es', 'en', 'contextual'},
}
TECHNIQUES = {'zero-shot','few-shot','cot','meta-prompting','self-consistency','generate-knowledge','prompt-chaining','tot','rag','art','ape','active-prompt','directional-stimulus','pal','react','reflexion','multimodal-cot','graph-prompting'}
LESSONS = {'architecture-omitted','modularity-omitted','language-omitted','framework-omitted','security-omitted','requirements-vague','overengineering','missing-tests','verification-failed','skill-conflict','excellent-quality','good-modularity','clear-contract','other'}
CHECKS = {'tests','lint','typecheck','build','smoke','manual-review','acceptance'}
PROFILES = {'Minimal','Balanced','Comprehensive'}
MODES = {'off','memory','strategy','proposal'}
SELECTION_MODES = {'Light', 'Full'}
LIGHT_WORKFLOW = 'light-v2.1' 
TOKEN = re.compile(r'[a-zA-Z0-9][a-zA-Z0-9_.+-]{0,63}\Z')

class Invalid(ValueError): pass

def require(ok, msg):
    if not ok: raise Invalid(msg)

def token(value):
    require(isinstance(value,str) and TOKEN.fullmatch(value), 'expected short non-sensitive identifier (no paths or free text)')
    return value

def tokens(values):
    require(isinstance(values,list) and len(values)<=64, 'expected bounded list')
    return sorted(set(token(v) for v in values))

def now(): return dt.datetime.now(dt.timezone.utc).isoformat()

def dump(value): return json.dumps(value, ensure_ascii=False, sort_keys=True)

def scope(domain, stack, project=None):
    require(isinstance(stack,list) and len(stack)<=16, 'invalid stack')
    return {'domain':token(domain).lower(), 'stack':tokens([token(s).lower() for s in stack]), 'project':token(project) if project else None}

def mode(db): return db.execute("SELECT value FROM settings WHERE key='mode'").fetchone()[0]

@contextmanager
def connect(path, *, create=False, write=False):
    path=Path(path)
    if not path.exists() and not create:
        yield None; return
    if create:
        path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        fd=os.open(path, os.O_CREAT|os.O_RDWR, 0o600); os.close(fd)
    uri=path.resolve().as_uri()+('?mode=rw' if write or create else '?mode=ro')
    db=sqlite3.connect(uri, uri=True, timeout=5)
    db.row_factory=sqlite3.Row
    try:
        db.execute('PRAGMA foreign_keys=ON')
        version=db.execute('PRAGMA user_version').fetchone()[0]
        if create and version==0:
            db.executescript('''BEGIN IMMEDIATE;
            CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY,value TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS preferences(scope TEXT NOT NULL,key TEXT NOT NULL,value TEXT NOT NULL,updated TEXT NOT NULL,PRIMARY KEY(scope,key));
            CREATE TABLE IF NOT EXISTS runs(id TEXT PRIMARY KEY,context TEXT NOT NULL,profile TEXT NOT NULL,skills TEXT NOT NULL,techniques TEXT NOT NULL,created TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS feedback(run_id TEXT PRIMARY KEY REFERENCES runs(id) ON DELETE CASCADE,rating TEXT NOT NULL,evidence TEXT NOT NULL,checks TEXT NOT NULL,lessons TEXT NOT NULL,created TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS proposals(id TEXT PRIMARY KEY,run_id TEXT REFERENCES runs(id) ON DELETE CASCADE,kind TEXT NOT NULL,status TEXT NOT NULL,created TEXT NOT NULL);
            INSERT OR IGNORE INTO settings VALUES('mode','off');
            PRAGMA user_version=1; COMMIT;''')
            version=db.execute('PRAGMA user_version').fetchone()[0]
        require(version==SCHEMA, 'unsupported memory schema; preserve database and use compatible version')
        if write or create: db.execute('BEGIN IMMEDIATE')
        yield db
        if write or create: db.commit()
    except Exception:
        db.rollback(); raise
    finally: db.close()

def active(db, levels=None):
    require(db is not None and mode(db)!='off', 'memory is disabled; enable explicitly first')
    if levels: require(mode(db) in levels, 'operation not allowed at current evolution level')

def pref_scope(domain=None, language=None, project=None):
    require(sum(x is not None for x in (domain,language,project))<=1,'choose one preference scope')
    if domain: return 'domain:'+token(domain).lower()
    if language: return 'language:'+token(language).lower()
    if project: return 'project:'+token(project)
    return 'global'

def preferences(db, ctx):
    scopes=['global','domain:'+ctx['domain']]+['language:'+x for x in ctx['stack']]
    if ctx['project']: scopes.append('project:'+ctx['project'])
    found={}
    for s in scopes:
        for row in db.execute('SELECT key,value FROM preferences WHERE scope=? ORDER BY key',(s,)):
            # Multiple language scopes with different values are surfaced, not silently chosen.
            prior=found.get(row['key']); value=row['value']
            if prior and s.startswith('language:') and prior['scope'].startswith('language:') and prior['value']!=value:
                found[row['key']]={'value':None,'scope':s,'conflict':True}; continue
            if prior and prior.get('conflict') and s.startswith('language:'): continue
            found[row['key']]={'value':value,'scope':s}
    return found

def matching(db, ctx, selection_mode='Full'):
    rows=db.execute('SELECT r.*, f.rating,f.evidence,f.checks,f.lessons,f.created AS feedback_at FROM runs r JOIN feedback f ON r.id=f.run_id ORDER BY f.created DESC,r.id DESC')
    for r in rows:
        stored=json.loads(r['context'])
        if selection_mode == 'Light' and stored.get('workflow') != LIGHT_WORKFLOW:
            continue  # old Light policies are retained in storage, not used for restored workflow
        if stored.get('selection_mode','Full') == selection_mode and stored['domain']==ctx['domain'] and stored['stack']==ctx['stack'] and (stored['project'] is None or stored['project']==ctx['project']): yield r

def strategies(db,ctx,selection_mode='Full'):
    groups={}
    for row in matching(db,ctx,selection_mode):
        key=(row['profile'],row['skills'],row['techniques'])
        groups.setdefault(key,[]).append(row)
    out=[]
    for (profile,skills,techniques),rows in groups.items():
        successes=sum(r['rating']=='positive' for r in rows)
        verified=sum(r['rating']=='positive' and r['evidence']=='observed' and bool(set(json.loads(r['checks'])) & {'tests','build','smoke','acceptance'}) for r in rows)
        failures=sum(r['rating']=='negative' for r in rows)
        # Evidence-gated promotion; recent negative feedback suspends promotion.
        eligible=len(rows)>=3 and verified>=2 and successes/len(rows)>=0.75 and rows[0]['rating']!='negative'
        out.append({'selection_mode':selection_mode,'profile':profile,'skills':json.loads(skills),'techniques':json.loads(techniques),'samples':len(rows),'positive':successes,'observed_positive':verified,'negative':failures,'status':'preferred_candidate' if eligible else 'experimental','recent_negative':rows[0]['rating']=='negative'})
    return sorted(out,key=lambda x:(x['status']!='preferred_candidate',-x['observed_positive'],-x['samples'],dump(x)))[:5]

def data_arg(path):
    if path=='-':
        text=sys.stdin.read(65537)
    else:
        with Path(path).open(encoding='utf-8') as stream:
            text=stream.read(65537)
    require(len(text)<=65536,'input too large')
    def unique(pairs):
        result={}
        for key,value in pairs:
            require(key not in result,'duplicate JSON key')
            result[key]=value
        return result
    def invalid_constant(value):
        raise Invalid('non-finite JSON constant')
    obj=json.loads(text,object_pairs_hook=unique,parse_constant=invalid_constant)
    require(isinstance(obj,dict),'expected JSON object'); return obj

def keys(obj, required, optional=()):
    require(set(required)<=set(obj) and not set(obj)-set(required)-set(optional),'missing or unexpected fields')

def record_run(db,obj):
    active(db)
    keys(obj,('domain','stack','profile','skills','techniques'),('project','selection_mode'))
    ctx=scope(obj['domain'],obj['stack'],obj.get('project'))
    selection_mode=obj.get('selection_mode','Full')
    require(isinstance(selection_mode,str) and selection_mode in SELECTION_MODES,'invalid selection mode')
    ctx['selection_mode']=selection_mode
    if selection_mode == 'Light':
        ctx['workflow'] = LIGHT_WORKFLOW
    require(obj['profile'] in PROFILES,'exactly one valid profile required')
    skills=tokens(obj['skills']); techniques=tokens(obj['techniques'])
    require(set(techniques)<=TECHNIQUES,'unknown technique ID')
    rid=str(uuid.uuid4())
    db.execute('INSERT INTO runs VALUES(?,?,?,?,?,?)',(rid,dump(ctx),obj['profile'],dump(skills),dump(techniques),now()))
    return {'run_id':rid,'status':'pending_feedback'}

def record_feedback(db,obj):
    active(db)
    keys(obj,('run_id','rating','evidence'),('checks','lessons'))
    rid=token(obj['run_id']); require(db.execute('SELECT 1 FROM runs WHERE id=?',(rid,)).fetchone(),'unknown run ID')
    require(obj['rating'] in {'positive','mixed','negative'},'invalid rating')
    require(obj['evidence'] in {'user_reported','observed'},'invalid evidence type')
    checks=tokens(obj.get('checks',[])); lessons=tokens(obj.get('lessons',[]))
    require(set(checks)<=CHECKS and set(lessons)<=LESSONS,'unknown check or lesson')
    require(obj['evidence']=='observed' or not checks,'user-reported feedback cannot assert observed checks')
    require(obj['evidence']!='observed' or checks,'observed feedback needs checks')
    require(not db.execute('SELECT 1 FROM feedback WHERE run_id=?',(rid,)).fetchone(),'feedback already exists; forget run to remove it')
    db.execute('INSERT INTO feedback VALUES(?,?,?,?,?,?)',(rid,obj['rating'],obj['evidence'],dump(checks),dump(lessons),now()))
    return {'run_id':rid,'status':'recorded','evidence':obj['evidence']}

def context(db,ctx,selection_mode=None):
    if db is None or mode(db)=='off': return {'mode':'off','selection_mode':selection_mode or 'Full','preferences':{},'strategies':[],'reflections':[]}
    current=mode(db)
    prefs=preferences(db,ctx)
    selection_mode=selection_mode or prefs.get('selection_mode',{}).get('value') or 'Full'
    reflections=[]
    for r in matching(db,ctx,selection_mode):
        if len(reflections)>=8: break
        lessons=json.loads(r['lessons'])
        if lessons: reflections.append({'rating':r['rating'],'evidence':r['evidence'],'lessons':lessons})
    return {'mode':current,'selection_mode':selection_mode,'preferences':prefs,'strategies':strategies(db,ctx,selection_mode) if current in {'strategy','proposal'} else [],'reflections':reflections}

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--db',type=Path,default=DEFAULT,help='explicit alternate local memory file (use for testing)')
    sub=parser.add_subparsers(dest='command',required=True)
    p=sub.add_parser('enable');p.add_argument('--mode',choices=sorted(MODES-{'off'}),default='strategy')
    sub.add_parser('disable');sub.add_parser('status');sub.add_parser('export')
    for cmd in ('set-pref','forget-pref'):
        p=sub.add_parser(cmd);p.add_argument('key',choices=sorted(PREFERENCES));
        if cmd=='set-pref':p.add_argument('value')
        g=p.add_mutually_exclusive_group();g.add_argument('--domain');g.add_argument('--language');g.add_argument('--project')
    p=sub.add_parser('context');p.add_argument('--domain',required=True);p.add_argument('--stack',nargs='*',default=[]);p.add_argument('--project');p.add_argument('--selection-mode',choices=sorted(SELECTION_MODES))
    for cmd in ('register','feedback'):
        p=sub.add_parser(cmd);p.add_argument('json',help='JSON file or - for stdin')
    p=sub.add_parser('forget-run');p.add_argument('id')
    p=sub.add_parser('forget-project');p.add_argument('project')
    p=sub.add_parser('reset');p.add_argument('--confirm',action='store_true')
    p=sub.add_parser('backup');p.add_argument('destination',type=Path)
    p=sub.add_parser('propose');p.add_argument('run_id');p.add_argument('kind',choices=['selection','prompt-template','evaluation','memory-policy'])
    p=sub.add_parser('resolve-proposal');p.add_argument('id');p.add_argument('decision',choices=['approved-for-review','rejected'])
    a=parser.parse_args(argv); cmd=a.command
    reads={'status','context','export','backup'}
    try:
        with connect(a.db,create=cmd=='enable',write=cmd not in reads) as db:
            if cmd=='enable':
                db.execute("UPDATE settings SET value=? WHERE key='mode'",(a.mode,)); result={'mode':a.mode}
            elif cmd=='status':
                result={'mode':mode(db) if db else 'off','initialized':db is not None,'counts':{t:db.execute('SELECT COUNT(*) FROM '+t).fetchone()[0] for t in ('preferences','runs','feedback','proposals')} if db else {}}
            elif cmd=='context':result=context(db,scope(a.domain,a.stack,a.project),a.selection_mode)
            elif cmd=='disable':
                if db: db.execute("UPDATE settings SET value='off' WHERE key='mode'")
                result={'mode':'off'}
            elif cmd=='export':
                result={'schema':SCHEMA,'tables':{t:[dict(r) for r in db.execute('SELECT * FROM '+t)] for t in ('settings','preferences','runs','feedback','proposals')} if db else {}}
            elif cmd=='backup':
                require(db is not None,'no memory to back up');dest=a.destination
                require(not dest.exists(),'backup destination already exists')
                fd=os.open(dest,os.O_CREAT|os.O_EXCL|os.O_RDWR,0o600);os.close(fd)
                try:
                    target=sqlite3.connect(dest)
                    try:db.backup(target)
                    finally:target.close()
                except Exception:
                    dest.unlink(missing_ok=True);raise
                result={'status':'backed_up'}
            elif cmd in {'set-pref','forget-pref'}:
                require(db is not None,'no memory initialized')
                s=pref_scope(a.domain,a.language,a.project)
                if cmd=='set-pref':
                    active(db);require(a.value in PREFERENCES[a.key],'invalid preference value')
                    db.execute('INSERT OR REPLACE INTO preferences VALUES(?,?,?,?)',(s,a.key,a.value,now()))
                else:db.execute('DELETE FROM preferences WHERE scope=? AND key=?',(s,a.key))
                result={'status':'saved' if cmd=='set-pref' else 'forgotten','scope':s,'key':a.key}
            elif cmd=='register': result=record_run(db,data_arg(a.json))
            elif cmd=='feedback': result=record_feedback(db,data_arg(a.json))
            elif cmd=='forget-run':
                require(db is not None,'no memory initialized');db.execute('DELETE FROM runs WHERE id=?',(token(a.id),));result={'status':'removed_if_present'}
            elif cmd=='forget-project':
                require(db is not None,'no memory initialized');p=token(a.project)
                ids=[r['id'] for r in db.execute('SELECT id,context FROM runs') if json.loads(r['context'])['project']==p]
                db.executemany('DELETE FROM runs WHERE id=?',[(i,) for i in ids]);db.execute('DELETE FROM preferences WHERE scope=?',('project:'+p,));result={'removed_runs':len(ids)}
            elif cmd=='reset':
                require(a.confirm,'reset requires --confirm');
                if db:
                    for t in ('proposals','feedback','runs','preferences'):db.execute('DELETE FROM '+t)
                    db.execute("UPDATE settings SET value='off' WHERE key='mode'")
                result={'status':'reset','mode':'off','note':'external backups and exports are not removed'}
            elif cmd=='propose':
                active(db,{'proposal'});require(db.execute('SELECT 1 FROM feedback WHERE run_id=?',(token(a.run_id),)).fetchone(),'proposal needs recorded feedback')
                pid=str(uuid.uuid4());db.execute('INSERT INTO proposals VALUES(?,?,?,?,?)',(pid,a.run_id,a.kind,'pending',now()));result={'proposal_id':pid,'status':'pending','note':'no source changes made'}
            elif cmd=='resolve-proposal':
                active(db,{'proposal'});cur=db.execute("UPDATE proposals SET status=? WHERE id=? AND status='pending'",(a.decision,token(a.id)));require(cur.rowcount==1,'unknown or already resolved proposal');result={'status':a.decision,'note':'no source changes made'}
        print(dump(result));return 0
    except (Invalid,ValueError,TypeError,KeyError,OSError,sqlite3.Error) as exc:
        print(dump({'error':str(exc)}),file=sys.stderr);return 2

if __name__=='__main__':sys.exit(main())
