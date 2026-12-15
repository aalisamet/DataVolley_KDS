import json
import unittest

import protocol
from detectors import MatchAnalyzer
from test_detectors import event


class ProtocolTest(unittest.TestCase):
    def test_chronology_and_overlap(self):
        files = json.loads(protocol.PILOT.read_text())
        self.assertEqual(protocol.verify_pilot(files), (3, 4))
        with self.assertRaisesRegex(ValueError, 'chronological'):
            protocol.test_indices(files[::-1])
        files[3]['sha256'] = files[0]['sha256']
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            protocol.test_indices(files)
        with self.assertRaisesRegex(ValueError, 'manifest'):
            protocol.verify_pilot(files)

    def test_prediction_precedes_outcome(self):
        model = dict(probabilities={'4': .57}, threshold=.9, tolerance=.15)
        def assess(winner):
            engine = MatchAnalyzer(rotation_model=model)
            return engine.process(event(1, winner=winner))['assessments'][0]['evidence']
        won, lost = assess('HOME'), assess('AWAY')
        self.assertEqual(won['expectedSideoutProbability'], lost['expectedSideoutProbability'])
        self.assertNotEqual(won['cusum'], lost['cusum'])
