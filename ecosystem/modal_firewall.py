"""Staging contracts only: no execution, proof admission or kernel promotion."""
from pathlib import PurePosixPath
from .validate import SHA40, SHA256, REPO, matches, validate_data

FORBIDDEN = {
    ('MODAL_DERIVATION','EMPIRICAL_EXISTENCE'): 'MODAL_DERIVATION => EMPIRICAL_EXISTENCE',
    ('MODEL_CONSISTENCY','AXIOM_TRUTH'): 'MODEL_CONSISTENCY => AXIOM_TRUTH',
    ('ONTOLOGY_LINK','HISTORICAL_DEPENDENCE'): 'ONTOLOGY_LINK => HISTORICAL_DEPENDENCE',
    ('EMBEDDING_COSINE','THEOLOGICAL_IDENTITY'): 'EMBEDDING_COSINE => THEOLOGICAL_IDENTITY',
    ('EXTERNAL_PROVER','KERNEL_R2'): 'EXTERNAL_PROVER => KERNEL_R2',
}
STAGING = frozenset({('MODAL_DERIVATION','FORMAL_RESEARCH'),('MODEL_CONSISTENCY','FORMAL_RESEARCH'),
                     ('ONTOLOGY_LINK','HISTORICAL_RESEARCH'),('EMBEDDING_COSINE','SPECULATIVE_RESEARCH'),
                     ('EXTERNAL_PROVER','FORMAL_RESEARCH')})


def audit_transition(source, target):
    """Return rejection reasons; an empty list permits non-evidentiary staging only."""
    if not isinstance(source,str) or not isinstance(target,str):
        return ['invalid transition types']
    pair = (source,target)
    if pair in FORBIDDEN:
        return [f'forbidden transition: {FORBIDDEN[pair]}']
    if pair not in STAGING:
        return ['unrecognized or non-staging transition']
    return []


def _text(value):
    return isinstance(value,str) and bool(value.strip())


def validate_provenance(record, registry):
    errors = validate_data(registry)
    if errors:
        return ['invalid registry'] + errors
    keys = {'dependency_id','repo','commit','artifact_path','artifact_sha256','evidentiary'}
    if not isinstance(record,dict) or set(record) != keys:
        return ['invalid provenance keys']
    if record['evidentiary'] is not False:
        errors.append('external staging must be non-evidentiary')
    dep = next((x for x in registry['dependencies'] if x['id'] == record['dependency_id']),None)
    if dep is None or dep['repo'] != record['repo'] or dep['commit'] != record['commit']:
        errors.append('provenance does not match registered pin')
    if not matches(REPO,record['repo']) or not matches(SHA40,record['commit']):
        errors.append('invalid source identity')
    if not matches(SHA256,record['artifact_sha256']):
        errors.append('invalid artifact digest')
    path = record['artifact_path']
    if not _text(path) or '\\' in path or '\x00' in path or any(x in ('','.','..') for x in path.split('/')) or PurePosixPath(path).is_absolute():
        errors.append('unsafe artifact path')
    return errors


def validate_proof(record, registry):
    keys = {'schema_version','provenance','system','logic','axioms','statement',
            'result_kind','verification_status','evidentiary'}
    if not isinstance(record,dict) or set(record) != keys:
        return ['invalid proof record keys']
    errors = validate_provenance(record['provenance'],registry)
    if record['schema_version'] != '0.1.0': errors.append('invalid schema version')
    if record['evidentiary'] is not False or record['verification_status'] != 'UNVERIFIED':
        errors.append('proof execution/admission is disabled in Phase I-II')
    for key in ('system','logic','statement'):
        if not _text(record[key]): errors.append(f'invalid {key}')
    axioms = record['axioms']
    if not isinstance(axioms,list) or not all(_text(a) for a in axioms) or len(set(axioms)) != len(axioms):
        errors.append('invalid or duplicate axioms')
    if record['result_kind'] not in ('DERIVATION','MODEL_SATISFACTION','COUNTERMODEL'):
        errors.append('invalid result kind')
    if not errors:
        dep = next(x for x in registry['dependencies'] if x['id'] == record['provenance']['dependency_id'])
        if dep['register'] != 'FORMAL_LOGIC': errors.append('proof source must be FORMAL_LOGIC')
    return errors
