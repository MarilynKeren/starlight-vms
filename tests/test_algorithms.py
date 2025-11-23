import sys
import os
import unittest

# Ensure `src` is importable when running tests from project root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from algorithms import FIFO, LRU, OPT


class TestAlgorithms(unittest.TestCase):

    def test_fifo_chooses_oldest(self):
        frames = [
            {"page_number": 2, "load_time": 10, "last_used": 20},
            {"page_number": 3, "load_time": 5, "last_used": 15},
            {"page_number": None, "load_time": 0, "last_used": 0}
        ]

        victim = FIFO().choose_victim(frames, page_table=None)
        self.assertEqual(victim, 1)

    def test_lru_chooses_least_recent(self):
        frames = [
            {"page_number": 1, "load_time": 10, "last_used": 30},
            {"page_number": 2, "load_time": 20, "last_used": 5},
            {"page_number": 3, "load_time": 15, "last_used": 10}
        ]

        victim = LRU().choose_victim(frames, page_table=None)
        self.assertEqual(victim, 1)

    def test_opt_prefers_never_used_again(self):
        frames = [
            {"page_number": 0, "load_time": 1, "last_used": 1},
            {"page_number": 1, "load_time": 2, "last_used": 2},
            {"page_number": 2, "load_time": 3, "last_used": 3},
        ]

        # future_trace: pages 0 and 2 will be used later; page 1 never used
        future_trace = [('R', 0), ('R', 512)]  # pages 0 and 2 with page_size=256

        victim = OPT().choose_victim(frames, page_table=None, current_access_index=-1, future_trace=future_trace, page_size=256)

        # page 1 (index 1) is never used so should be chosen
        self.assertEqual(victim, 1)


if __name__ == '__main__':
    unittest.main()
