from abc import ABC, abstractmethod
import sys


class ReplacementAlgorithm(ABC):
    @abstractmethod
    def choose_victim(self, frames, page_table, current_access_index=None, future_trace=None, page_size=256):
        pass


class FIFO(ReplacementAlgorithm):
    def choose_victim(self, frames, page_table, current_access_index=None, future_trace=None, page_size=256):
        oldest_time = sys.maxsize
        victim_frame = 0

        for i, frame in enumerate(frames):
            if frame.get("page_number") is not None:
                if frame.get("load_time", sys.maxsize) < oldest_time:
                    oldest_time = frame["load_time"]
                    victim_frame = i

        return victim_frame


class LRU(ReplacementAlgorithm):
    def choose_victim(self, frames, page_table, current_access_index=None, future_trace=None, page_size=256):
        oldest_time = sys.maxsize
        victim_frame = 0

        for i, frame in enumerate(frames):
            if frame.get("page_number") is not None:
                if frame.get("last_used", sys.maxsize) < oldest_time:
                    oldest_time = frame["last_used"]
                    victim_frame = i

        return victim_frame


class OPT(ReplacementAlgorithm):
    def choose_victim(self, frames, page_table, current_access_index=None, future_trace=None, page_size=256):
        # If no lookahead, default to frame 0
        if future_trace is None or current_access_index is None:
            return 0

        farthest_use = -1
        victim_frame = 0

        for i, frame in enumerate(frames):
            page_num = frame.get("page_number")

            # If the frame is empty, just use it immediately
            if page_num is None:
                return i


            next_use = sys.maxsize

            # Search future accesses for this page.
            # `future_trace` may be either:
            # - a list of page numbers (as produced by simulator.run_trace for OPT),
            # - or a list of (op, virtual_address) tuples.
            if isinstance(future_trace, list):
                # If entries are ints (page numbers)
                if len(future_trace) > 0 and isinstance(future_trace[0], int):
                    for dist, future_page in enumerate(future_trace):
                        if future_page == page_num:
                            next_use = dist
                            break
                else:
                    # assume tuples (op, vaddr)
                    for dist, entry in enumerate(future_trace):
                        try:
                            _, vaddr = entry
                        except Exception:
                            continue
                        future_page = vaddr // page_size
                        if future_page == page_num:
                            next_use = dist
                            break
            else:
                # Unknown format: skip
                next_use = sys.maxsize

            # If not used again, best victim
            if next_use == sys.maxsize:
                return i

            # Track the page used farthest in the future
            if next_use > farthest_use:
                farthest_use = next_use
                victim_frame = i

        return victim_frame
