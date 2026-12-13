import unittest
from analysis_engine import analyze, summarize
class AnalysisTests(unittest.TestCase):
    def test_sustained(self): self.assertEqual(len(analyze([{'temperature':90}]*5)),1)
    def test_rise(self): self.assertEqual(len(analyze([{'temperature':t} for t in [40,42,44,48,50]])),1)
    def test_short(self): self.assertEqual(analyze([{'temperature':90}]),[])
    def test_missing(self): self.assertEqual(analyze([{'temperature':None}]*5),[])
    def test_summary(self): self.assertEqual(summarize([{'temperature':40},{'temperature':60}])['temperature'],{'mean':50,'max':60})
    def test_empty(self): self.assertIsNone(summarize([])['watts'])
