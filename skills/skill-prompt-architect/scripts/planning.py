"""Audit a declared dependency plan and replay observed progress; never execute tasks."""
import argparse
import heapq
import json
import sys

import critic
import requirements
from research import (array, digest, enum, ident, index, integer, read_json,
                      refs, require, shape, string)

KINDS = ('work', 'integration', 'verification', 'approval', 'milestone')


def conflict(a, b):
    """Resource identifiers are declared aliases, not filesystem paths."""
    return sorted((set(a['writes']) & (set(b['reads']) | set(b['writes']))) |
                  (set(b['writes']) & set(a['reads'])))


def inspect_plan(data):
    shape(data, ('schema', 'mode', 'baseline', 'baseline_sha256', 'handoff',
                 'critic', 'critic_sha256', 'tasks', 'final_milestone'))
    require(type(data['schema']) is int and data['schema'] == 1, 'unsupported schema')
    mode = enum(data['mode'], ('Light', 'Full'))
    base = requirements.baseline(data['baseline'])
    require(base['baseline_sha256'] == data['baseline_sha256'], 'baseline changed')
    active = {k: v for k, v in index(data['baseline']['requirements']).items()
              if k in base['active_ids']}
    upstream = {'requirements': base['status']}
    handoff = data['handoff']
    if handoff is not None:
        h = requirements.handoff(handoff)
        require(h['mode'] == mode and h['baseline_sha256'] == base['baseline_sha256'], 'handoff mismatch')
        upstream['handoff'] = h['status']
    review = data['critic']
    if review is None:
        require(data['critic_sha256'] is None, 'absent critic hash')
    else:
        require(handoff is not None and digest(review) == data['critic_sha256'], 'critic mismatch')
        c = critic.audit(review)
        require(c['mode'] == mode and c['baseline_sha256'] == base['baseline_sha256'] and
                c['delivery_sha256'] == handoff['prompt_sha256'], 'critic delivery mismatch')
        upstream['critic'] = c['status']
    tasks = index(data['tasks'], 256)
    require(tasks, 'empty plan')
    final = ident(data['final_milestone'])
    require(final in tasks, 'unknown final milestone')
    children = {t: [] for t in tasks}
    deps = {}
    findings = []
    coverage = {r: [] for r in active}
    checks = {(r, k): [] for r, row in active.items() for k in row['acceptance']}
    for tid, t in tasks.items():
        shape(t, ('id', 'title', 'kind', 'rationale', 'requirement_ids', 'depends_on',
                  'reads', 'writes', 'approval_ids', 'completion', 'acceptance',
                  'estimate_minutes', 'recovery', 'prompt_fragment'))
        for key in ('title', 'rationale', 'completion'):
            string(t[key], 1200)
        kind = enum(t['kind'], KINDS)
        rids = refs(t['requirement_ids'], active)
        ds = refs(t['depends_on'], tasks)
        require(tid not in ds, 'self dependency')
        deps[tid] = ds
        for d in ds:
            children[d].append(tid)
        for field in ('reads', 'writes'):
            values = [ident(v) for v in array(t[field], 64)]
            require(len(values) == len(set(values)), 'duplicate resource')
        approvals = refs(t['approval_ids'], tasks)
        require(all(tasks[a].get('kind') == 'approval' for a in approvals), 'invalid approval reference')
        if kind in ('work', 'integration', 'verification'):
            require(rids, 'unjustified task: no active requirement')
        else:
            require(not t['writes'], 'approval/milestone cannot write resources')
        if kind == 'approval':
            require(not approvals, 'approval cannot require another approval declaration')
        if kind in ('work', 'integration'):
            for r in rids:
                coverage[r].append(tid)
        local_checks = set()
        for row in array(t['acceptance'], 256):
            shape(row, ('requirement_id', 'criterion'))
            pair = (ident(row['requirement_id']), string(row['criterion'], 1200))
            require(kind == 'verification' and pair in checks and pair[0] in rids and pair not in local_checks,
                    'invalid or duplicate acceptance mapping')
            local_checks.add(pair)
            checks[pair].append(tid)
        require(kind != 'verification' or local_checks, 'verification needs acceptance criteria')
        if t['estimate_minutes'] is not None:
            integer(t['estimate_minutes'], 0 if kind in ('approval', 'milestone') else 1, 525600)
        recovery = shape(t['recovery'], ('policy', 'max_attempts', 'instructions'))
        policy = enum(recovery['policy'], ('stop', 'manual', 'retry'))
        attempts = integer(recovery['max_attempts'], 1, 5)
        string(recovery['instructions'], 1200)
        require((policy == 'retry') == (attempts > 1), 'invalid retry bound')
        require(kind != 'approval' or policy == 'stop', 'approval cannot retry')
        fragment = t['prompt_fragment']
        if handoff is None:
            require(fragment is None, 'planning-only cannot claim prompt fragment')
        else:
            require(requirements.text(fragment) in handoff['prompt'], 'task fragment missing from prompt')

    require(tasks[final]['kind'] == 'milestone' and not children[final], 'invalid final milestone')
    # Stable topological order, ancestor closure and dependency-only duration estimates.
    indegree = {t: len(ds) for t, ds in deps.items()}
    queue = [t for t in tasks if not indegree[t]]
    heapq.heapify(queue)
    order, ancestors = [], {}
    while queue:
        t = heapq.heappop(queue)
        order.append(t)
        ancestors[t] = set(deps[t])
        for d in deps[t]:
            ancestors[t].update(ancestors[d])
        for child in children[t]:
            indegree[child] -= 1
            if not indegree[child]:
                heapq.heappush(queue, child)
    require(len(order) == len(tasks), 'dependency cycle')
    require(ancestors[final] == set(tasks) - {final}, 'all tasks must precede final milestone')
    for t in order:
        require(set(tasks[t]['approval_ids']) <= ancestors[t], 'approval gate missing from dependency path')
    for r, work in coverage.items():
        if not work:
            findings.append({'code': 'missing_work', 'requirement_id': r})
    for (r, criterion), vs in checks.items():
        if not vs:
            findings.append({'code': 'missing_acceptance', 'requirement_id': r, 'criterion_sha256': digest(criterion)})
        for v in vs:
            if not set(coverage[r]) <= ancestors[v]:
                findings.append({'code': 'premature_verification', 'task_id': v, 'requirement_id': r})
    # Integration is useful only when it actually integrates preceding work.
    for t in order:
        if tasks[t]['kind'] == 'integration':
            require(any(tasks[d]['kind'] in ('work', 'integration') for d in ancestors[t]), 'integration has no upstream work')
    # Conservative waves: dependency-ready tasks with no declared resource hazards.
    remaining, done, waves = set(tasks), set(), []
    while remaining:
        wave = []
        for t in order:
            if t in remaining and set(deps[t]) <= done and not any(conflict(tasks[t], tasks[x]) for x in wave):
                wave.append(t)
        require(wave, 'wave scheduling failed')
        waves.append(wave)
        done.update(wave)
        remaining.difference_update(wave)
    hazards = []
    for i, t in enumerate(order):
        for u in order[i+1:]:
            if t not in ancestors[u] and u not in ancestors[t]:
                resources = conflict(tasks[t], tasks[u])
                if resources:
                    hazards.append({'tasks': [t, u], 'resources': resources})
    # Estimates are not measured time or a resource-constrained schedule.
    critical = None
    if all(t['estimate_minutes'] is not None for t in tasks.values()):
        finish, path = {}, {}
        for t in order:
            prior = max(deps[t], key=lambda d: (finish[d], d)) if deps[t] else None
            finish[t] = (finish[prior] if prior else 0) + tasks[t]['estimate_minutes']
            path[t] = (path[prior] if prior else []) + [t]
        tail = {}
        for t in reversed(order):
            tail[t] = tasks[t]['estimate_minutes'] + max((tail[c] for c in children[t]), default=0)
        critical = {'estimated_minutes': finish[final], 'representative_path': path[final],
                    'critical_tasks': [t for t in order if finish[t] + tail[t] - tasks[t]['estimate_minutes'] == finish[final]],
                    'kind': 'precedence_only_lower_bound'}
    blocked = bool(findings) or any(s not in ('review_ready_attestation', 'conditional_attestation') for s in upstream.values())
    status = 'blocked' if blocked else ('conditional_attestation' if 'conditional_attestation' in upstream.values() else 'plan_ready_attestation')
    report = {'status': status, 'plan_sha256': digest(data), 'baseline_sha256': base['baseline_sha256'],
              'mode': mode, 'upstream': upstream, 'topological_order': order, 'parallel_waves': waves,
              'unordered_resource_conflicts': hazards, 'critical_path': critical, 'findings': findings,
              'approval_gates': [t for t in order if tasks[t]['kind'] == 'approval'],
              'note': 'Declared graph and estimates only. Host verifies scope, dependencies, resource aliases, authorization and actual execution evidence. No task execution.'}
    return report, tasks, deps, ancestors


def plan(data):
    return inspect_plan(data)[0]


def progress(data):
    shape(data, ('schema', 'plan', 'plan_sha256', 'authorization_sources', 'events'))
    require(type(data['schema']) is int and data['schema'] == 1, 'unsupported schema')
    report, tasks, deps, ancestors = inspect_plan(data['plan'])
    require(data['plan_sha256'] == report['plan_sha256'], 'plan changed')
    require(report['status'] != 'blocked', 'blocked plan cannot advance')
    sources = index(data['authorization_sources'], 128)
    for s in sources.values():
        shape(s, ('id', 'kind', 'text'))
        enum(s['kind'], ('confirmation',))
        requirements.text(s['text'])
    states = dict.fromkeys(tasks, 'pending')
    attempts = dict.fromkeys(tasks, 0)
    used_auth = set()
    for event in array(data['events'], 2048):
        shape(event, ('task_id', 'action', 'evidence_sha256', 'authorization', 'rationale'))
        t = ident(event['task_id'])
        require(t in tasks, 'unknown event task')
        action = enum(event['action'], ('start', 'retry', 'pass', 'fail', 'approve', 'deny'))
        string(event['rationale'], 1200)
        evidence = event['evidence_sha256']
        if action in ('pass', 'fail'):
            require(isinstance(evidence, str) and len(evidence) == 64 and all(c in '0123456789abcdef' for c in evidence), 'missing evidence fingerprint')
        else:
            require(evidence is None, 'unexpected evidence')
        auth = requirements.anchor_list(event['authorization'], sources, 1 if action in ('approve', 'deny') else 0, {'confirmation'})
        require(action in ('approve', 'deny') or not auth, 'unexpected approval')
        task = tasks[t]
        if action in ('start', 'retry', 'approve', 'deny'):
            require(all(states[d] == 'passed' for d in deps[t]), 'dependency not completed')
        if action in ('approve', 'deny'):
            require(task['kind'] == 'approval' and states[t] == 'pending', 'invalid gate event')
            require(not (set(auth) & used_auth), 'authorization span reused across gates')
            used_auth.update(auth)
            states[t] = 'passed' if action == 'approve' else 'denied'
        elif action in ('start', 'retry'):
            require(task['kind'] != 'approval', 'approval requires explicit gate event')
            if action == 'start':
                require(states[t] == 'pending', 'invalid start')
            else:
                require(states[t] == 'failed' and task['recovery']['policy'] == 'retry' and attempts[t] < task['recovery']['max_attempts'], 'retry not permitted')
            require(not any(states[u] == 'running' and conflict(task, tasks[u]) for u in tasks), 'concurrent resource conflict')
            attempts[t] += 1
            states[t] = 'running'
        else:
            require(states[t] == 'running', 'completion requires running task')
            states[t] = 'passed' if action == 'pass' else 'failed'
    ready, retryable, gates, blocked = [], [], [], []
    running = [t for t in report['topological_order'] if states[t] == 'running']
    terminal = {t for t in tasks if states[t] == 'denied' or (states[t] == 'failed' and
                (tasks[t]['recovery']['policy'] != 'retry' or attempts[t] >= tasks[t]['recovery']['max_attempts']))}
    for t in report['topological_order']:
        if states[t] in ('passed', 'running'):
            continue
        if t in terminal or terminal & ancestors[t]:
            blocked.append(t)
            continue
        if not all(states[d] == 'passed' for d in deps[t]):
            continue
        if tasks[t]['kind'] == 'approval':
            gates.append(t)
        elif not any(conflict(tasks[t], tasks[u]) for u in running):
            (retryable if states[t] == 'failed' else ready).append(t)
    final = data['plan']['final_milestone']
    return {'status': 'completed_attestation' if states[final] == 'passed' else ('blocked' if blocked else 'in_progress'),
            'plan_status': report['status'], 'plan_sha256': report['plan_sha256'], 'progress_sha256': digest(data), 'states': states,
            'attempts': attempts, 'ready': ready, 'retryable': retryable, 'awaiting_approval': gates,
            'running': running, 'blocked': blocked,
            'note': 'Replay of declared events only; hashes do not prove evidence or consent. Ready tasks may conflict with each other; check resource hazards before starting. No automatic retry or execution.'}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('plan', 'progress'))
    parser.add_argument('ledger', help='JSON file or - for stdin')
    args = parser.parse_args(argv)
    try:
        result = (plan if args.command == 'plan' else progress)(read_json(args.ledger))
        print(json.dumps(result, indent=2, ensure_ascii=True, allow_nan=False))
        return 2 if result['status'] == 'blocked' else 0
    except (ValueError, TypeError, KeyError, OSError, RecursionError, OverflowError):
        print('Invalid planning input or inaccessible file; see planning/ledger.md.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
