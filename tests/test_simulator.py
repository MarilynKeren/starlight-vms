import sys
import os
import unittest

# Ensure `src` is importable when running tests from project root or from within the tests folder
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from simulator import StarlightVirtualMemorySimulator

class TestVirtualMemorySimulator(unittest.TestCase):

    def setUp(self):
        self.trace = [
            ('R', 0),
            ('R', 256),
            ('R', 512),
            ('R', 768),
            ('R', 0),
            ('R', 1024),
            ('W', 256),
            ('R', 512)
        ]

    def run_sim(self, algorithm):
        sim = StarlightVirtualMemorySimulator(
            num_frames=4,
            page_size=256,
            tlb_size=8,
            virtual_pages=16,
            algorithm=algorithm,
            verbose=False
        )
        stats = sim.run_trace(self.trace)
        return stats

    def test_fifo(self):
        stats = self.run_sim("FIFO")
        self.assertGreater(stats['page_faults'], 0)

    def test_lru(self):
        stats = self.run_sim("LRU")
        self.assertGreater(stats['page_faults'], 0)

    def test_opt_better_or_equal(self):
        fifo = self.run_sim("FIFO")
        lru = self.run_sim("LRU")
        opt = self.run_sim("OPT")

        # OPT should never be worse
        self.assertLessEqual(opt['page_faults'], fifo['page_faults'])
        self.assertLessEqual(opt['page_faults'], lru['page_faults'])

if __name__ == '__main__':
    unittest.main()
