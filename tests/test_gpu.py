import unittest
from gpu_doctor import Sample, warnings, demo

class TestRules(unittest.TestCase):
    def test_normal(self): self.assertEqual(warnings(Sample('test',60,20,100,1000,50)), [])
    def test_hot(self): self.assertEqual(len(warnings(Sample('test',85,20,100,1000,50))),1)
    def test_memory(self): self.assertEqual(len(warnings(Sample('test',60,20,950,1000,50))),1)
    def test_missing(self): self.assertEqual(warnings(Sample('test',None,None,None,None,None)),[])
    def test_demo(self): self.assertLessEqual(demo().used_mb,8192)
