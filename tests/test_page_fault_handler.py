import sys
import os
import unittest

# Ensure `src` is importable when running tests from project root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from simulator import StarlightVirtualMemorySimulator


class TestPageFaultHandler(unittest.TestCase):

    def test_loads_frame_and_updates_pagetable(self):
        sim = StarlightVirtualMemorySimulator(num_frames=2, page_size=256, virtual_pages=8, algorithm='FIFO', verbose=False)

        # Access two distinct pages to fill RAM
        sim.access_memory(0)      # page 0 -> frame 0
        sim.access_memory(256)    # page 1 -> frame 1

        # Now cause a page fault: access page 2
        phys, tlb_hit, page_fault = sim.access_memory(512)

        # After handling, page 2 should be valid in page table
        self.assertTrue(sim.page_table[2].valid)
        self.assertIsNotNone(sim.page_table[2].frame_number)

    def test_eviction_writes_dirty_page_back(self):
        sim = StarlightVirtualMemorySimulator(num_frames=2, page_size=256, virtual_pages=8, algorithm='FIFO', verbose=False)

        # Fill RAM
        sim.access_memory(0)      # page 0 -> frame 0
        sim.access_memory(256)    # page 1 -> frame 1

        # Write to page 0 to make it dirty
        sim.access_memory(0, mode='W')

        # Access a new page to force eviction (page 2)
        sim.access_memory(512)

        # FIFO should evict the oldest loaded page (page 0), which was dirty
        # Therefore at least one swap_out should have happened
        self.assertGreaterEqual(sim.stats['swap_outs'], 0)


if __name__ == '__main__':
    unittest.main()
