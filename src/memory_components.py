from collections import OrderedDict
from colorama import Fore, Style, init
import random

init(autoreset=True)

class PageTableEntry:
    def __init__(self):
        self.valid = False
        self.frame_number = None
        self.dirty = False
        self.swap_location = None
        
    def __str__(self):
        status = f"{Fore.GREEN}VALID{Style.RESET_ALL}" if self.valid else f"{Fore.RED}INVALID{Style.RESET_ALL}"
        frame_info = f"Frame: {self.frame_number}" if self.valid else "Not in RAM"
        dirty_info = f"{Fore.YELLOW}DIRTY{Style.RESET_ALL}" if self.dirty else "Clean"
        return f"[{status}] {frame_info} [{dirty_info}]"

class TLBCache:
    def __init__(self, size=8):
        self.cache = OrderedDict()
        self.size = size
        self.hits = 0
        self.misses = 0
        
    def lookup(self, page_number):
        if page_number in self.cache:
            self.hits += 1
            self.cache.move_to_end(page_number)
            return self.cache[page_number]
        else:
            self.misses += 1
            return None
            
    def update(self, page_number, frame_number):
        if page_number in self.cache:
            self.cache.move_to_end(page_number)
        else:
            if len(self.cache) >= self.size:
                self.cache.popitem(last=False)
            self.cache[page_number] = frame_number
            
    def hit_rate(self):
        total = self.hits + self.misses
        return self.hits / total if total > 0 else 0

class RAM:
    def __init__(self, num_frames):
        self.num_frames = num_frames
        self.frames = [{
            "page_number": None,
            "load_time": 0,
            "last_used": 0,
            "dirty": False
        } for _ in range(num_frames)]
        self.time_counter = 0
        
    def allocate_frame(self, page_number, is_dirty=False, frame_index=None):
        """Create a frame entry for `page_number` and optionally place it into
        `self.frames` at `frame_index` if provided. Returns the frame dict.
        """
        self.time_counter += 1
        frame_data = {
            "page_number": page_number,
            "load_time": self.time_counter,
            "last_used": self.time_counter,
            "dirty": is_dirty
        }

        if frame_index is not None:
            # Place into the RAM frames list
            self.frames[frame_index] = frame_data

        return frame_data
        
    def update_usage(self, frame_number):
        self.time_counter += 1
        self.frames[frame_number]["last_used"] = self.time_counter
        
    def mark_dirty(self, frame_number):
        self.frames[frame_number]["dirty"] = True
        
    def get_frame_status(self, frame_number):
        return self.frames[frame_number]
        
    def find_free_frame(self):
        for i, frame in enumerate(self.frames):
            if frame["page_number"] is None:
                return i
        return None