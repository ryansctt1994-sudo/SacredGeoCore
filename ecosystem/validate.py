"""Fail-closed Phase I validator; no network or third-party dependencies."""
from __future__ import annotations
import json
import re
import sys
from pathlib import Path

SHA40 = re.compile(r'[0-9a-f]{40}')
SHA256 = re.compile(r'[0-9a-f]{64}')
ID = re.compile(r'[A-Z][A-Z0-9]*(?:\.[A-Z0-9]+)+')
REPO = re.compile(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+')
REGISTERS = frozenset({'FORMAL_LOGIC','HISTORICAL_TAXONOMY','RESOURCE_DISCOVERY',
                       'PHILOLOGICAL_DATA','GEOMETRIC_CONSTRUCTION'})
GOVERNANCE = {'policy':'pinned-adapter-only','default_status':'QUARANTINED',
              'fail_closed':True,'kernel_mutation':False,'automatic_promotion':False,
              'license_audit_required':True,'provenance_required':True}
ROOT = {'schema_version':'0.1.0','project':'SacredGeoCore',
        'registry_id':'SGC.EXTERNAL.RESEARCH'}
REQUIRED = {'id','repo','commit','register','license','license_status','status'}


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'duplicate JSON key: {key}')
        result[key] = value
    return result


def _reject_constant(value):
    raise ValueError(f'invalid JSON constant: {value}')


def read_json(path: Path):
    return json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=_unique,
                      parse_constant=_reject_constant)


def matches(pattern, value):
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def same(a, b):
    return type(a) is type(b) and a == b


def validate_data(data) -> list[str]:
    if not isinstance(data, dict):
        return ['registry must be an object']
    errors = []
    if set(data) != set(ROOT) | {'governance','dependencies'}:
        errors.append('invalid registry keys')
    for key, value in ROOT.items():
        if not same(data.get(key), value):
            errors.append(f'invalid {key}')
    gov = data.get('governance')
    if not isinstance(gov, dict) or set(gov) != set(GOVERNANCE):
        errors.append('invalid governance keys')
    else:
        for key, value in GOVERNANCE.items():
            if not same(gov[key], value):
                errors.append(f'GOVERNANCE_VIOLATION: {key}')
    deps = data.get('dependencies')
    if not isinstance(deps, list) or not deps:
        return errors + ['dependencies must be a nonempty array']
    seen = set()
    for i, dep in enumerate(deps):
        prefix = f'dependencies[{i}]'
        if not isinstance(dep, dict):
            errors.append(f'{prefix}: must be an object'); continue
        if not REQUIRED <= set(dep) or set(dep) - (REQUIRED | {'toolchain'}):
            errors.append(f'{prefix}: invalid dependency keys')
        ident = dep.get('id')
        if not matches(ID, ident):
            errors.append(f'{prefix}: invalid id')
        elif ident in seen:
            errors.append(f'{prefix}: duplicate id {ident}')
        else:
            seen.add(ident)
        for key, pattern in [('repo',REPO),('commit',SHA40)]:
            if not matches(pattern, dep.get(key)):
                errors.append(f'{prefix}: invalid {key}')
        repo = dep.get('repo')
        if isinstance(repo,str) and any(x in {'.','..'} for x in repo.split('/')):
            errors.append(f'{prefix}: invalid repository path')
        if not isinstance(dep.get('register'),str) or dep['register'] not in REGISTERS:
            errors.append(f'{prefix}: invalid register')
        if dep.get('license') is not None and not (isinstance(dep['license'],str) and dep['license'].strip()):
            errors.append(f'{prefix}: invalid license')
        if dep.get('license_status') not in ('AUDIT_REQUIRED','DATA_AUDIT_REQUIRED','AUDITED'):
            errors.append(f'{prefix}: invalid license_status')
        if dep.get('license_status') == 'AUDITED' and not dep.get('license'):
            errors.append(f'{prefix}: audited license missing')
        if dep.get('status') != 'QUARANTINED':
            errors.append(f'{prefix}: activation disabled in Phase I-II')
        if 'toolchain' in dep and not (isinstance(dep['toolchain'],str) and dep['toolchain'].strip()):
            errors.append(f'{prefix}: invalid toolchain')
    return errors


def validate_registry(path: Path) -> list[str]:
    try:
        return validate_data(read_json(path))
    except (OSError, ValueError, RecursionError) as exc:
        return [f'registry unreadable: {exc}']


def main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) == 2 else Path(__file__).with_name('registry.json')
    if len(sys.argv) > 2:
        print('usage: python -m ecosystem.validate [registry.json]',file=sys.stderr); return 1
    errors = validate_registry(path)
    for error in errors:
        print(f'[FAIL] {error}',file=sys.stderr)
    if errors:
        return 1
    print('[PASS] registry structure valid; all dependencies remain quarantined.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
