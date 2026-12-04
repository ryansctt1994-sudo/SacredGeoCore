import copy
import tempfile
import unittest
from pathlib import Path
from ecosystem.validate import read_json, validate_data, validate_registry

REGISTRY = Path(__file__).resolve().parents[1] / 'ecosystem' / 'registry.json'


class TestRegistry(unittest.TestCase):
    def setUp(self):
        self.data = read_json(REGISTRY)

    def test_baseline(self):
        self.assertEqual(validate_registry(REGISTRY), [])
        self.assertEqual(len(self.data['dependencies']), 7)

    def test_governance_strict(self):
        for k, v in self.data['governance'].items():
            data = copy.deepcopy(self.data)
            data['governance'][k] = int(v) if isinstance(v, bool) else 'invalid'
            with self.subTest(key=k): self.assertTrue(validate_data(data))

    def test_invalid_pins(self):
        for pin in ('main', 'a'*39, 'A'*40, 'a'*40+'\n', 12, None):
            self.data['dependencies'][0]['commit'] = pin
            with self.subTest(pin=pin): self.assertTrue(validate_data(self.data))

    def test_duplicate_id(self):
        self.data['dependencies'].append(copy.deepcopy(self.data['dependencies'][0]))
        self.assertTrue(validate_data(self.data))

    def test_malformed_shapes(self):
        for v in (None, [], {}, 1, {'dependencies': []}, {'dependencies': [None]}):
            with self.subTest(value=v): self.assertTrue(validate_data(v))
        for field, value in [('register',{}),('id',[]),('repo',None),('status',[])]:
            data = copy.deepcopy(self.data); data['dependencies'][0][field] = value
            with self.subTest(field=field): self.assertTrue(validate_data(data))

    def test_missing_and_unknown_keys(self):
        for field in self.data['dependencies'][0]:
            data = copy.deepcopy(self.data); del data['dependencies'][0][field]
            with self.subTest(field=field): self.assertTrue(validate_data(data))
        self.data['dependencies'][0]['override'] = True
        self.assertTrue(validate_data(self.data))

    def test_activation_disabled_even_with_license(self):
        self.data['dependencies'][0].update(status='ACTIVE',license='MIT',license_status='AUDITED')
        self.assertTrue(validate_data(self.data))

    def test_json_errors_and_missing_file(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/'registry.json'
            self.assertTrue(validate_registry(path))
            for raw in ('{', '{"a":1,"a":2}', '{"a":NaN}'):
                path.write_text(raw,encoding='utf-8')
                with self.subTest(raw=raw): self.assertTrue(validate_registry(path))
