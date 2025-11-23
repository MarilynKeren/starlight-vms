# src/simulator.py

import sys
import os
from colorama import Fore, Style

# Add the current directory to Python path (so imports from src/ work when running main.py)
sys.path.append(os.path.dirname(__file__))

# Import memory components, replacement algorithms and visualizer
from memory_components import PageTableEntry, TLBCache, RAM
from algorithms import FIFO, LRU, OPT
from visualizer import Visualizer


class StarlightVirtualMemorySimulator:
    def __init__(self, num_frames=4, page_size=256, tlb_size=8,
                 virtual_pages=16, algorithm='FIFO', verbose=False):
        self.num_frames = num_frames
        self.page_size = page_size
        self.tlb_size = tlb_size
        self.virtual_pages = virtual_pages
        self.verbose = verbose

        # Initialize components
        self.ram = RAM(num_frames)
        self.tlb = TLBCache(tlb_size)
        self.page_table = [PageTableEntry() for _ in range(virtual_pages)]
        self.disk = {i: f"Page_{i}_Data" for i in range(virtual_pages)}

        # Set replacement algorithm object
        if algorithm.upper() == 'FIFO':
            self.replacement_algo = FIFO()
        elif algorithm.upper() == 'LRU':
            self.replacement_algo = LRU()
        elif algorithm.upper() == 'OPT':
            self.replacement_algo = OPT()
        else:
            raise ValueError(f"Unknown algorithm: {algorithm}")

        # Statistics
        self.stats = {
            'total_accesses': 0,
            'tlb_hits': 0,
            'tlb_misses': 0,
            'page_faults': 0,
            'swap_ins': 0,
            'swap_outs': 0
        }

        self.visualizer = Visualizer() if verbose else None

    def extract_page_number_offset(self, virtual_address):
        page_number = virtual_address // self.page_size
        offset = virtual_address % self.page_size
        return page_number, offset

    def handle_page_fault(self, page_number, future_pages=None, current_index=None):
        """
        Central page fault handler.

        future_pages: list of upcoming page numbers (used by OPT/LRU implementations)
        current_index: index of current access in trace (if needed by algorithm)
        """

        self.stats['page_faults'] += 1

        if self.verbose:
            print(f"\n{Fore.RED}⚠ PAGE FAULT occurred for page {page_number}{Style.RESET_ALL}")

        # See if a free frame exists
        free_frame = self.ram.find_free_frame()  # expected to return frame index or None

        if free_frame is None:
            # Ask replacement algorithm to pick a victim frame index
            victim_frame = self.replacement_algo.choose_victim(
                frames=self.ram.frames,
                page_table=self.page_table,
                current_access_index=current_index,
                future_trace=future_pages
            )

            # Validate victim_frame
            if victim_frame is None:
                raise RuntimeError("Replacement algorithm returned no victim (None)")

            victim_page = self.ram.frames[victim_frame].get("page_number")

            if self.verbose:
                print(f"{Fore.YELLOW}Evicting page {victim_page} from frame {victim_frame}{Style.RESET_ALL}")

            # If dirty, write back (simulate)
            if self.ram.frames[victim_frame].get("dirty", False):
                self.stats['swap_outs'] += 1
                # Mark page table entry as not dirty (simulated write-back)
                if victim_page is not None:
                    self.page_table[victim_page].dirty = False
                if self.verbose:
                    print(f"{Fore.YELLOW}Writing dirty page {victim_page} back to disk{Style.RESET_ALL}")

            # Invalidate victim page in page table
            if victim_page is not None:
                self.page_table[victim_page].valid = False

            free_frame = victim_frame

        # Load new page into free_frame (simulate swap-in)
        self.stats['swap_ins'] += 1
        # Expect RAM.allocate_frame(page_number) to return a dict describing the frame entry
        allocated = self.ram.allocate_frame(page_number, frame_index=free_frame)

        # If allocate_frame does not set the frame, ensure we set it
        if allocated is None:
            # Fall back to setting the frame structure directly
            self.ram.frames[free_frame] = {
                "page_number": page_number,
                "dirty": False,
                "last_used": 0
            }

        # Update page table
        self.page_table[page_number].valid = True
        self.page_table[page_number].frame_number = free_frame
        self.page_table[page_number].swap_location = f"disk_block_{page_number}"
        self.page_table[page_number].dirty = False

        if self.verbose:
            print(f"{Fore.GREEN}Loaded page {page_number} into frame {free_frame}{Style.RESET_ALL}")

        return free_frame

    def access_memory(self, virtual_address, mode='R', future_pages=None, current_index=None):
        """
        Simulate a single memory access.
        Returns (physical_address, tlb_hit(bool), page_fault(bool))
        """
        self.stats['total_accesses'] += 1

        if self.verbose and self.visualizer:
            self.visualizer.clear_screen()
            self.visualizer.print_header("STARLIGHT VIRTUAL MEMORY SIMULATOR - MEMORY ACCESS")

        # Extract page number and offset
        page_number, offset = self.extract_page_number_offset(virtual_address)

        if page_number >= self.virtual_pages:
            raise ValueError(f"Page number {page_number} exceeds virtual pages limit {self.virtual_pages}")

        if self.verbose:
            print(f"\nProcessing: {Fore.CYAN}{mode} 0x{virtual_address:04X}{Style.RESET_ALL}")
            print(f"Page: {page_number}, Offset: {offset}")

        # Step 1: TLB Check
        frame_number = self.tlb.lookup(page_number)
        tlb_hit = frame_number is not None

        if tlb_hit:
            self.stats['tlb_hits'] += 1
            if self.verbose:
                print(f"{Fore.GREEN}TLB HIT: Page {page_number} -> Frame {frame_number}{Style.RESET_ALL}")
        else:
            self.stats['tlb_misses'] += 1
            if self.verbose:
                print(f"{Fore.YELLOW}TLB MISS: Checking page table...{Style.RESET_ALL}")

        # Step 2: Page Table Check (if TLB miss)
        page_fault = False
        if not tlb_hit:
            if self.page_table[page_number].valid:
                frame_number = self.page_table[page_number].frame_number
                if self.verbose:
                    print(f"{Fore.GREEN}PAGE TABLE HIT: Page {page_number} -> Frame {frame_number}{Style.RESET_ALL}")
            else:
                page_fault = True
                # call page fault handler with the future page list and current index
                frame_number = self.handle_page_fault(page_number, future_pages, current_index)
                if self.verbose:
                    print(f"{Fore.RED}PAGE FAULT HANDLED: Page {page_number} -> Frame {frame_number}{Style.RESET_ALL}")

        # Step 3: Update TLB (after potential page load)
        if not tlb_hit and frame_number is not None:
            self.tlb.update(page_number, frame_number)

        # Step 4: Update RAM usage and dirty bit
        if frame_number is not None:
            self.ram.update_usage(frame_number)
            if mode.upper() == 'W':
                self.ram.mark_dirty(frame_number)
                self.page_table[page_number].dirty = True

        # Step 5: Compute physical address (frame * page_size + offset)
        physical_address = None
        if frame_number is not None:
            physical_address = (frame_number * self.page_size) + offset

        # Visualization hooks
        if self.verbose and self.visualizer:
            self.visualizer.display_access_result(
                virtual_address, page_number, offset, physical_address, tlb_hit, page_fault
            )
            self.visualizer.display_memory_state(self.ram, self.page_table, page_number)
            self.visualizer.display_page_table(self.page_table, page_number)
            self.visualizer.display_tlb(self.tlb)

        return physical_address, tlb_hit, page_fault

    def run_trace(self, trace_data):
        """
        Run through the trace (list of (op, address) tuples).
        For OPT algorithm we construct a future_pages list of page numbers and pass an appropriate slice to the handler.
        """
        # Pre-compute page number list for convenience
        page_sequence = [addr // self.page_size for (_, addr) in trace_data]

        for i, (operation, address) in enumerate(trace_data):
            # For OPT we pass a list of future page numbers (from i+1 onwards).
            future_pages = page_sequence[i+1:] if isinstance(self.replacement_algo, OPT) else None
            self.access_memory(address, operation, future_pages, i)

        return self.get_statistics()

    def get_statistics(self):
        stats = self.stats.copy()
        # TLB hit rate: use TLBCache.hit_rate() if available, else compute safe fallback
        try:
            stats['tlb_hit_rate'] = self.tlb.hit_rate()
        except Exception:
            stats['tlb_hit_rate'] = (self.stats['tlb_hits'] / self.stats['total_accesses']) if self.stats['total_accesses'] else 0

        stats['page_fault_rate'] = stats['page_faults'] / stats['total_accesses'] if stats['total_accesses'] > 0 else 0
        stats['algorithm'] = self.replacement_algo.__class__.__name__
        stats['num_frames'] = self.num_frames

        return stats

    def reset(self):
        """Reset simulator state for a new simulation"""
        self.ram = RAM(self.num_frames)
        self.tlb = TLBCache(self.tlb_size)
        self.page_table = [PageTableEntry() for _ in range(self.virtual_pages)]
        self.stats = {
            'total_accesses': 0,
            'tlb_hits': 0,
            'tlb_misses': 0,
            'page_faults': 0,
            'swap_ins': 0,
            'swap_outs': 0
        }
