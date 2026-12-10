import json
import unittest
from pathlib import Path
from evaluate import evaluate, score, strict_json

ROOT=Path(__file__).resolve().parents[1]
def load(name):
    return json.loads((ROOT/'examples'/f'{name}.json').read_text())

class EvaluationTests(unittest.TestCase):
    def test_reference(self):
        self.assertEqual(evaluate(load('dataset'),load('reference'))['accuracy'],1)
    def test_flawed(self):
        r=evaluate(load('dataset'),load('flawed'))
        self.assertEqual(r['passed'],7)
        self.assertEqual(r['binary']['f1'],.5)
    def test_missing(self):
        r=evaluate(load('dataset'),[])
        self.assertEqual(r['accuracy'],0)
        self.assertEqual(len(r['missing']),12)
    def test_duplicate(self):
        s=load('reference')
        with self.assertRaises(ValueError): evaluate(load('dataset'),s+s)
    def test_strict_json(self):
        for text in ['{"x":1,"x":2}','NaN']:
            with self.assertRaises(ValueError): strict_json(text)
    def test_type(self):
        self.assertFalse(score({'kind':'json','expected':{'x':True}},'{"x":1}'))
    def test_telemetry(self):
        r=evaluate(load('dataset'),[{'id':'e1','response':'96','latency_ms':120}])
        self.assertEqual(r['telemetry']['latency_ms']['mean'],120)
        self.assertIsNone(r['telemetry']['cost_usd']['mean'])
    def test_unknown(self):
        with self.assertRaises(ValueError): evaluate(load('dataset'),[{'id':'unknown','response':'x'}])
