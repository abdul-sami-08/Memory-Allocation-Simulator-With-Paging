import math

class Process:
    def __init__(self, pid, size_kb):
        self.pid = pid
        self.size_kb = size_kb
        self.frames_needed = 0
        self.page_table = []  # List of frame numbers assigned to this process

    def calculate_frames(self, page_size_kb):
        """Calculates how many frames are required."""
        if self.size_kb <= 0:
            self.frames_needed = 0
            return
        self.frames_needed = math.ceil(self.size_kb / page_size_kb)

    def get_internal_fragmentation(self, page_size_kb):
        """Calculates wasted space in the last page in KB."""
        if self.size_kb == 0: return 0
        used_in_last_page = self.size_kb % page_size_kb
        if used_in_last_page == 0:
            return 0
        return page_size_kb - used_in_last_page