class MemoryManager:
    def __init__(self, total_mem_kb, page_size_kb):
        self.total_mem_kb = total_mem_kb
        self.page_size_kb = page_size_kb
        self.num_frames = total_mem_kb // page_size_kb
        self.frames = [None] * self.num_frames
        self.processes = {}

    def count_free_frames(self):
        """Counts how many frames are currently empty."""
        return self.frames.count(None)

    def allocate_process(self, process, algo_name):
        """
        In Paging, 'First/Best/Worst Fit' don't apply in the traditional sense
        because we don't need contiguous blocks. We just need ENOUGH blocks.
        
        This function implements Pure Paging:
        1. Check if we have enough TOTAL free frames.
        2. If yes, scatter the process into any available frames.
        """
        process.calculate_frames(self.page_size_kb)
        needed = process.frames_needed

        if needed == 0: return False

        # KEY FIX: Check total availability, not contiguous availability
        if self.count_free_frames() < needed:
            return False  # Not enough memory in total

        # --- PAGING ALLOCATION (Scattered) ---
        frames_assigned = 0
        for i in range(self.num_frames):
            if self.frames[i] is None:
                # Found a free frame! Use it.
                self.frames[i] = process.pid
                process.page_table.append(i)
                frames_assigned += 1

                # Stop once we have assigned all needed frames
                if frames_assigned == needed:
                    break

        self.processes[process.pid] = process
        return True

    def deallocate_process(self, pid):
        if pid not in self.processes:
            return False

        # Free frames (Scattered removal)
        for i in range(self.num_frames):
            if self.frames[i] == pid:
                self.frames[i] = None

        del self.processes[pid]
        return True