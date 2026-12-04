import copy
import unittest
from pathlib import Path
from ecosystem.validate import read_json
from ecosystem.modal_firewall import audit_transition, validate_proof, validate_provenance


class TestModalFirewall(unittest.TestCase):
    def setUp(self):
        self.registry = read_json(Path(__file__).resolve().parents[1]/'ecosystem'/'registry.json')
        dep = self.registry['dependencies'][1]
        self.prov = dict(dependency_id=dep['id'],repo=dep['repo'],commit=dep['commit'],
                         artifact_path='lean/Certificate.lean',artifact_sha256='a'*64,evidentiary=False)
        self.proof = dict(schema_version='0.1.0',provenance=self.prov,system='Scott 1987',logic='B',
                          axioms=['A1','A2'],statement='conditional theorem',result_kind='DERIVATION',
                          verification_status='UNVERIFIED',evidentiary=False)

    def test_named_forbidden_transitions(self):
        for source,target in [('MODAL_DERIVATION','EMPIRICAL_EXISTENCE'),('MODEL_CONSISTENCY','AXIOM_TRUTH'),
                              ('ONTOLOGY_LINK','HISTORICAL_DEPENDENCE'),('EMBEDDING_COSINE','THEOLOGICAL_IDENTITY'),
                              ('EXTERNAL_PROVER','KERNEL_R2')]:
            with self.subTest(source=source):
                self.assertEqual(audit_transition(source,target),[f'forbidden transition: {source} => {target}'])

    def test_staging_only(self):
        self.assertEqual(audit_transition('MODAL_DERIVATION','FORMAL_RESEARCH'),[])
        self.assertTrue(audit_transition('MODAL_DERIVATION','MATH'))
        self.assertTrue(audit_transition('UNKNOWN','FORMAL_RESEARCH'))
        self.assertTrue(audit_transition([],None))

    def test_valid_metadata_not_verified(self):
        self.assertEqual(validate_provenance(self.prov,self.registry),[])
        self.assertEqual(validate_proof(self.proof,self.registry),[])
        self.assertFalse(self.proof['evidentiary'])

    def test_pin_and_digest_mismatch(self):
        for field,value in [('repo','wrong/repo'),('commit','b'*40),('artifact_sha256','bad'),('dependency_id','MISSING')]:
            record = dict(self.prov,**{field:value})
            with self.subTest(field=field): self.assertTrue(validate_provenance(record,self.registry))

    def test_path_rejection(self):
        for path in ('/tmp/a','../a','a/../b','a//b','a\\b','a\x00b'):
            with self.subTest(path=path): self.assertTrue(validate_provenance(dict(self.prov,artifact_path=path),self.registry))

    def test_evidence_and_verification_escalation(self):
        for key,value in [('evidentiary',True),('verification_status','VERIFIED'),('evidentiary',0)]:
            with self.subTest(key=key): self.assertTrue(validate_proof(dict(self.proof,**{key:value}),self.registry))
        self.assertTrue(validate_proof(dict(self.proof,provenance=dict(self.prov,evidentiary=True)),self.registry))

    def test_wrong_register(self):
        dep = self.registry['dependencies'][2]
        prov = dict(self.prov,dependency_id=dep['id'],repo=dep['repo'],commit=dep['commit'])
        self.assertTrue(validate_proof(dict(self.proof,provenance=prov),self.registry))

    def test_bad_axioms_and_shapes(self):
        for axioms in (None,{},['a','a'],[{}],['']):
            with self.subTest(axioms=axioms): self.assertTrue(validate_proof(dict(self.proof,axioms=axioms),self.registry))
        self.assertTrue(validate_proof(None,self.registry))
        self.assertTrue(validate_proof(self.proof,{}))
