#!/usr/bin/env python3
"""Check workflow-delivery structural consistency; not a semantic or execution verifier."""
import argparse
import json
import sys
from pathlib import Path


def check(spec, stage, report=None):
    errors = []
    def require(ok, msg):
        if not ok:
            errors.append(msg)
    def index(obj, key, prefix):
        rows = obj.get(key)
        require(isinstance(rows, list), f'{key}: expected list')
        result = {}
        for row in rows if isinstance(rows, list) else []:
            if not isinstance(row, dict):
                errors.append(f'{key}: expected object'); continue
            rid = row.get('id')
            if not isinstance(rid, str) or not rid.startswith(prefix) or len(rid) <= len(prefix):
                errors.append(f'{key}: invalid ID {rid!r}'); continue
            require(rid not in result, f'{key}: duplicate ID {rid}')
            result[rid] = row
        return result
    def refs(row, key, target, label):
        values = row.get(key)
        if not isinstance(values, list) or not all(isinstance(x, str) for x in values):
            errors.append(f'{label}.{key}: expected list of strings'); return set()
        require(len(values) == len(set(values)), f'{label}.{key}: duplicate reference')
        require(set(values) <= set(target), f'{label}.{key}: unknown references {sorted(set(values)-set(target))}')
        return set(values) & set(target)
    def present(row, key, label):
        v = row.get(key)
        require(v is not None and v != '' and v != [] and v != {}, f'{label}.{key}: missing')
    version = spec.get('version')
    require(isinstance(version, str) and bool(version.strip()), 'version: missing')
    sources = index(spec, 'sources', 'SRC-')
    rules = index(spec, 'rules', 'R-')
    scenarios = index(spec, 'scenarios', 'S-')
    cases = index(spec, 'cases', 'AC-')
    questions = index(spec, 'questions', 'Q-')
    for k, v in sources.items():
        present(v, 'location', k)
        require(v.get('status') in ('accessible', 'unavailable'), f'{k}: invalid status')
    rule_sources = {}
    for k, v in rules.items():
        for field in ('kind', 'title', 'statement'): present(v, field, k)
        require(v.get('status') in ('specified', 'assumed', 'unknown', 'rejected'), f'{k}: invalid status')
        rule_sources[k] = refs(v, 'sourceIds', sources, k)
        if v.get('status') == 'specified':
            require(any(sources[s].get('status') == 'accessible' for s in rule_sources[k]), f'{k}: specified rule needs an accessible source')
    for k, v in scenarios.items():
        present(v, 'title', k); present(v, 'context', k)
        require(isinstance(v.get('context'), dict), f'{k}: context must be object')
    mappings = {}
    for k, v in cases.items():
        present(v, 'title', k)
        mappings[k] = refs(v, 'ruleIds', rules, k)
        require(bool(mappings[k]), f'{k}: no mapped rule')
        require(v.get('scenarioId') in scenarios, f'{k}: unknown scenario')
        require(v.get('level') in ('unit','component','integration','e2e','visual','manual'), f'{k}: invalid level')
        present(v, 'input', k); present(v, 'expected', k)
    question_refs = {}
    for k, v in questions.items():
        present(v, 'title', k)
        require(v.get('status') in ('open','resolved','deferred'), f'{k}: invalid status')
        require(isinstance(v.get('blocking'), bool), f'{k}: blocking must be boolean')
        question_refs[k] = refs(v, 'ruleIds', rules, k)
    approval = spec.get('approval', {})
    if not isinstance(approval, dict):
        errors.append('approval must be object'); approval = {}
    scope = {}
    for gate in ('business','acceptance'):
        row = approval.get(gate, {})
        if not isinstance(row, dict):
            errors.append(f'{gate}: invalid approval'); row = {}
        require(row.get('status') in ('pending','approved'), f'{gate}: invalid approval status')
        rs = refs(row, 'ruleIds', rules, gate); cs = refs(row, 'caseIds', cases, gate)
        scope[gate] = (rs, cs)
        if stage != 'draft' or row.get('status') == 'approved':
            require(row.get('status') == 'approved', f'{gate}: not approved')
            present(row, 'source', gate)
            require(row.get('version') == version, f'{gate}: approval version mismatch')
            require(bool(rs), f'{gate}: empty approved rule scope')
    approved, _ = scope['business']; acceptance_rules, approved_cases = scope['acceptance']
    if stage != 'draft':
        require(approved == acceptance_rules, 'business and acceptance rule scopes differ')
        for rid in approved:
            require(rules[rid].get('status') == 'specified', f'{rid}: approved rule not specified')
        for qid, q in questions.items():
            if q.get('status') != 'resolved' and q.get('blocking'):
                require(bool(question_refs[qid]) and not (question_refs[qid] & approved), f'{qid}: unresolved blocker in approved scope or unscoped')
        for cid in approved_cases:
            require(mappings[cid] <= approved, f'{cid}: case maps to unapproved rule')
        covered = set().union(*(mappings[c] for c in approved_cases)) if approved_cases else set()
        require(approved <= covered, f'approved rules without approved cases: {sorted(approved-covered)}')
    if stage == 'delivery':
        if not isinstance(report, dict):
            errors.append('delivery requires a verification report'); report = {}
        require(report.get('version') == version, 'report version mismatch')
        rows = report.get('results', [])
        require(isinstance(rows, list), 'report.results must be list')
        seen = {}
        for row in rows if isinstance(rows, list) else []:
            if not isinstance(row, dict):
                errors.append('invalid result'); continue
            cid = row.get('caseId')
            if cid not in cases:
                errors.append(f'unknown result case {cid}'); continue
            require(cid not in seen, f'{cid}: duplicate result'); seen[cid] = row
            require(row.get('status') in ('pass','fail','blocked','not-run'), f'{cid}: invalid result status')
            if row.get('status') == 'pass':
                for field in ('evidence','environment','executedAt','command'):
                    present(row, field, cid)
                require(row.get('exitCode') == 0, f'{cid}: pass needs exitCode 0')
                require(row.get('level') == cases[cid].get('level'), f'{cid}: result level mismatch')
        for cid in approved_cases:
            require(cid in seen and seen[cid].get('status') == 'pass', f'{cid}: approved case not passed')
    return errors


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('spec', type=Path)
    p.add_argument('--stage', choices=('draft','baseline','delivery'), default='draft')
    p.add_argument('--report', type=Path)
    a = p.parse_args()
    try:
        spec = json.loads(a.spec.read_text(encoding='utf-8'))
        report = json.loads(a.report.read_text(encoding='utf-8')) if a.report else None
        if not isinstance(spec, dict): raise ValueError('spec must be object')
        errors = check(spec, a.stage, report)
    except (OSError, ValueError, TypeError, AttributeError) as e:
        print(f'ERROR: {e}', file=sys.stderr); return 2
    if errors:
        for e in errors: print(f'ERROR: {e}', file=sys.stderr)
        return 1
    print(f'PASS: {a.stage} structural checks only; not business approval or proof of execution.')
    return 0

if __name__ == '__main__':
    sys.exit(main())
