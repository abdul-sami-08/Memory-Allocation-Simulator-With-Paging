import tkinter as tk
from tkinter import ttk, messagebox
import tkinter.font as tkfont
from process import Process
from memory_manager import MemoryManager

# --- COLOR PALETTE (Professional Dark) ---
COLOR_BG = "#1e1e1e"           # Main Window Background
COLOR_PANEL = "#252526"        # Panel/Frame Background
COLOR_TEXT = "#d4d4d4"         # Main Text
COLOR_ACCENT = "#007acc"       # Blue Buttons/Highlight
COLOR_ACCENT_HOVER = "#005f9e" # Darker Blue
COLOR_INPUT_BG = "#3c3c3c"     # Entry fields
COLOR_INPUT_FG = "#ffffff"     # Entry text
COLOR_BORDER = "#3e3e42"       # Borders
COLOR_SUCCESS = "#4ec9b0"      # Green text
COLOR_ERROR = "#f44747"        # Red text
COLOR_FREE_BLOCK = "#2d2d30"   # Dark Grey for empty slots

# Darker, richer colors for processes
OCCUPIED_COLORS = [
    "#C70039", "#2E86C1", "#28B463", "#D4AC0D", 
    "#884EA0", "#D35400", "#17A589", "#A93226"
]

class MemorySimulatorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Memory Allocation Simulator (Interactive Page Table)")
        
        try:
            self.root.state('zoomed')
        except:
            self.root.geometry("1200x800")

        self.root.configure(bg=COLOR_BG)

        self.mem_manager = None
        self.color_map = {}
        self.color_cycle_idx = 0
        self.selected_pid = None # To track which process is being viewed

        self.apply_styles()

        # --- Main Layout Containers ---
        # Left Sidebar (Controls)
        self.left_panel = tk.Frame(self.root, bg=COLOR_BG, width=400)
        self.left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=20, pady=20)
        
        # Right Area (Visuals)
        self.right_panel = tk.Frame(self.root, bg=COLOR_BG)
        self.right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Build UI Components
        self.create_header()
        self.create_setup_panel()
        
        # Placeholders
        self.controls_frame = None
        self.vis_frame = None
        self.bottom_split_frame = None
        self.log_text = None
        self.page_table_tree = None

        # Initialize the placeholders (hidden until needed)
        self.create_info_panel()

    def apply_styles(self):
        style = ttk.Style()
        style.theme_use('clam') 
        style.configure("TFrame", background=COLOR_BG)
        style.configure("TLabelframe", background=COLOR_BG, foreground=COLOR_TEXT, bordercolor=COLOR_BORDER, relief="solid", borderwidth=1)
        style.configure("TLabelframe.Label", background=COLOR_BG, foreground=COLOR_ACCENT, font=("Segoe UI", 11, "bold"))
        style.configure("TLabel", background=COLOR_BG, foreground=COLOR_TEXT, font=("Segoe UI", 10))
        style.configure("TButton", font=("Segoe UI", 10, "bold"), background=COLOR_ACCENT, foreground="white", borderwidth=0, focuscolor="none", padding=(10, 5))
        style.map("TButton", background=[('active', COLOR_ACCENT_HOVER), ('pressed', '#003e6a')])
        style.configure("TEntry", fieldbackground=COLOR_INPUT_BG, foreground=COLOR_INPUT_FG, insertcolor="white", borderwidth=0)
        
        # Treeview Styles (for Page Table)
        style.configure("Treeview", background=COLOR_INPUT_BG, foreground="white", fieldbackground=COLOR_INPUT_BG, borderwidth=0)
        style.configure("Treeview.Heading", background=COLOR_PANEL, foreground="white", font=("Segoe UI", 9, "bold"))
        style.map("Treeview", background=[('selected', COLOR_ACCENT)])

    def create_header(self):
        title_lbl = tk.Label(self.left_panel, text="Memory Manager", font=("Segoe UI", 24, "bold"), bg=COLOR_BG, fg="white")
        title_lbl.pack(anchor="w", pady=(0, 20))

    def create_setup_panel(self):
        self.setup_frame = ttk.LabelFrame(self.left_panel, text=" System Configuration ", padding=20)
        self.setup_frame.pack(fill=tk.X, pady=(0, 20))
        ttk.Label(self.setup_frame, text="Total Memory (KB):").grid(row=0, column=0, sticky="w", pady=5)
        self.entry_total_mem = ttk.Entry(self.setup_frame, width=15)
        self.entry_total_mem.grid(row=0, column=1, padx=10, pady=5)
        self.entry_total_mem.insert(0, "64")
        ttk.Label(self.setup_frame, text="Page Size (KB):").grid(row=1, column=0, sticky="w", pady=5)
        self.entry_page_size = ttk.Entry(self.setup_frame, width=15)
        self.entry_page_size.grid(row=1, column=1, padx=10, pady=5)
        self.entry_page_size.insert(0, "4")
        ttk.Button(self.setup_frame, text="Initialize System", command=self.init_memory).grid(row=2, column=0, columnspan=2, sticky="ew", pady=(15, 0))

    def create_controls_panel(self):
        if self.controls_frame: self.controls_frame.destroy()
        self.controls_frame = ttk.LabelFrame(self.left_panel, text=" Process Controls ", padding=20)
        self.controls_frame.pack(fill=tk.X, pady=(0, 20))
        ttk.Label(self.controls_frame, text="ADD PROCESS", foreground=COLOR_ACCENT, font=("Segoe UI", 9, "bold")).grid(row=0, column=0, sticky="w", columnspan=2, pady=(0, 10))
        ttk.Label(self.controls_frame, text="Process ID:").grid(row=1, column=0, sticky="w", pady=5)
        self.entry_pid = ttk.Entry(self.controls_frame, width=15)
        self.entry_pid.grid(row=1, column=1, padx=10, pady=5)
        ttk.Label(self.controls_frame, text="Size (KB):").grid(row=2, column=0, sticky="w", pady=5)
        self.entry_psize = ttk.Entry(self.controls_frame, width=15)
        self.entry_psize.grid(row=2, column=1, padx=10, pady=5)
        ttk.Button(self.controls_frame, text="Allocate Process", command=self.add_process).grid(row=3, column=0, columnspan=2, sticky="ew", pady=(10, 20))
        tk.Frame(self.controls_frame, height=1, bg=COLOR_BORDER).grid(row=4, column=0, columnspan=2, sticky="ew", pady=10)
        ttk.Label(self.controls_frame, text="REMOVE PROCESS", foreground=COLOR_ACCENT, font=("Segoe UI", 9, "bold")).grid(row=5, column=0, sticky="w", columnspan=2, pady=(10, 10))
        ttk.Label(self.controls_frame, text="Target PID:").grid(row=6, column=0, sticky="w", pady=5)
        self.entry_remove_pid = ttk.Entry(self.controls_frame, width=15)
        self.entry_remove_pid.grid(row=6, column=1, padx=10, pady=5)
        btn_remove = tk.Button(self.controls_frame, text="Deallocate Process", command=self.remove_process, bg=COLOR_ERROR, fg="white", font=("Segoe UI", 10, "bold"), relief="flat", activebackground="#c9302c", activeforeground="white")
        btn_remove.grid(row=7, column=0, columnspan=2, sticky="ew", pady=(10, 0))

    def create_visualization_area(self):
        if self.vis_frame: self.vis_frame.destroy()
        self.vis_frame = tk.Frame(self.right_panel, bg=COLOR_BG)
        self.vis_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, pady=(0, 10))
        
        lbl = tk.Label(self.vis_frame, text="Physical Memory Map (Click a block to view Page Table)", font=("Segoe UI", 14, "bold"), bg=COLOR_BG, fg="white")
        lbl.pack(anchor="w", pady=(0, 10))
        
        canvas_container = tk.Frame(self.vis_frame, bg=COLOR_BORDER, padx=1, pady=1)
        canvas_container.pack(fill=tk.BOTH, expand=True)
        self.canvas = tk.Canvas(canvas_container, bg=COLOR_PANEL, highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(canvas_container, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg=COLOR_PANEL)
        self.scrollable_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

    def create_info_panel(self):
        # Container for Log (Right) and Page Table (Left)
        self.bottom_split_frame = tk.Frame(self.right_panel, bg=COLOR_BG, height=200)
        self.bottom_split_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=(10, 0))

        # --- LEFT: PAGE TABLE ---
        pt_container = tk.Frame(self.bottom_split_frame, bg=COLOR_BG)
        pt_container.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        self.pt_label = tk.Label(pt_container, text="Page Table Viewer (Select a process)", font=("Segoe UI", 12, "bold"), bg=COLOR_BG, fg=COLOR_ACCENT)
        self.pt_label.pack(anchor="w", pady=(0, 5))

        # Treeview for the table
        self.page_table_tree = ttk.Treeview(pt_container, columns=("Page", "Frame"), show="headings", height=8)
        self.page_table_tree.heading("Page", text="Logical Page #")
        self.page_table_tree.heading("Frame", text="Physical Frame #")
        self.page_table_tree.column("Page", anchor="center", width=100)
        self.page_table_tree.column("Frame", anchor="center", width=100)
        self.page_table_tree.pack(fill=tk.BOTH, expand=True)

        # --- RIGHT: SYSTEM LOG ---
        log_container = tk.Frame(self.bottom_split_frame, bg=COLOR_BG)
        log_container.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))

        tk.Label(log_container, text="System Log", font=("Segoe UI", 12, "bold"), bg=COLOR_BG, fg="white").pack(anchor="w", pady=(0, 5))
        self.log_text = tk.Text(log_container, height=8, bg="black", fg=COLOR_SUCCESS, insertbackground="white", font=("Consolas", 10), relief="flat", padx=10, pady=10, state='disabled')
        self.log_text.pack(fill=tk.BOTH, expand=True)

    def log(self, message):
        self.log_text.config(state='normal')
        prefix, tag = ">> ", "info"
        if "Failed" in message or "Error" in message: tag, prefix = "error", "[ERR] "
        elif "Initialized" in message or "Added" in message: tag, prefix = "success", "[OK]  "
        self.log_text.tag_config("error", foreground=COLOR_ERROR)
        self.log_text.tag_config("success", foreground=COLOR_SUCCESS)
        self.log_text.tag_config("info", foreground="#aaaaaa")
        self.log_text.insert(tk.END, prefix + message + "\n", tag)
        self.log_text.see(tk.END)
        self.log_text.config(state='disabled')

    def init_memory(self):
        try:
            total_mem = int(self.entry_total_mem.get())
            page_size = int(self.entry_page_size.get())
            if total_mem <= 0 or page_size <= 0: raise ValueError
        except ValueError:
            messagebox.showerror("Input Error", "Please enter positive integers.")
            return

        self.mem_manager = MemoryManager(total_mem, page_size)
        self.create_controls_panel()
        self.create_visualization_area()
        self.log(f"System Initialized: {total_mem}KB Memory, {page_size}KB Page Size.")
        self.draw_memory_grid()

    def show_page_table(self, pid):
        """Updates the Page Table Viewer with the selected process's data."""
        self.selected_pid = pid
        self.pt_label.config(text=f"Page Table: {pid}")
        
        # Clear current table
        for item in self.page_table_tree.get_children():
            self.page_table_tree.delete(item)

        process = self.mem_manager.processes.get(pid)
        if process:
            # Populate table: Index in list is Page#, Value is Frame#
            for page_num, frame_num in enumerate(process.page_table):
                self.page_table_tree.insert("", "end", values=(f"Page {page_num}", f"Frame {frame_num}"))
        else:
            self.pt_label.config(text="Page Table Viewer (Select a process)")

    def draw_memory_grid(self):
        for widget in self.scrollable_frame.winfo_children(): widget.destroy()
        if not self.mem_manager: return

        self.scrollable_frame.configure(bg=COLOR_PANEL)
        COLUMNS, CELL_WIDTH, CELL_HEIGHT = 8, 110, 70

        for i, pid in enumerate(self.mem_manager.frames):
            cell = tk.Canvas(self.scrollable_frame, width=CELL_WIDTH, height=CELL_HEIGHT, bg=COLOR_FREE_BLOCK, highlightthickness=1, highlightbackground=COLOR_BORDER)
            cell.grid(row=i // COLUMNS, column=i % COLUMNS, padx=4, pady=4)

            text_content, text_color = f"Frame {i}\nFREE", "#666666"

            if pid is not None:
                if pid not in self.color_map:
                    self.color_map[pid] = OCCUPIED_COLORS[self.color_cycle_idx % len(OCCUPIED_COLORS)]
                    self.color_cycle_idx += 1
                p_color = self.color_map[pid]
                text_color, fill_ratio = "white", 1.0 
                page_size = self.mem_manager.page_size_kb
                current_block_size = page_size 
                frag_text = ""
                
                process = self.mem_manager.processes.get(pid)
                if process and process.page_table:
                    if i == process.page_table[-1]:
                        frag = process.get_internal_fragmentation(page_size)
                        if frag > 0:
                            current_block_size = page_size - frag
                            fill_ratio = current_block_size / page_size 
                            frag_text = f"\n(Frag: {frag}KB)"

                cell.create_rectangle(0, 0, CELL_WIDTH * fill_ratio, CELL_HEIGHT, fill=p_color, outline="")
                text_content = f"Frame {i}\nProcess ID: {pid}\nUsed: {current_block_size}KB{frag_text}"
                
                # --- MAKE INTERACTIVE ---
                # Bind click event to show Page Table
                cell.bind("<Button-1>", lambda e, p=pid: self.show_page_table(p))
                # Add pointer cursor on hover to indicate clickability
                cell.config(cursor="hand2")

            cell.create_text(CELL_WIDTH/2, CELL_HEIGHT/2, text=text_content, justify="center", font=("Segoe UI", 8, "bold"), fill=text_color)
            # Re-bind the click to the text too, so clicking text also works
            if pid is not None:
                cell.tag_bind(tk.ALL, "<Button-1>", lambda e, p=pid: self.show_page_table(p))

    def add_process(self):
        if not self.mem_manager: return
        pid = self.entry_pid.get().strip()
        if pid == "" or pid in self.mem_manager.processes:
            messagebox.showerror("Error", "Invalid or Duplicate PID.")
            return
        try:
            size = int(self.entry_psize.get())
            if size <= 0: raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Size must be positive.")
            return

        process = Process(pid, size)
        if self.mem_manager.allocate_process(process, "Paging"):
            frag = process.get_internal_fragmentation(self.mem_manager.page_size_kb)
            self.log(f"Added {pid} ({size}KB). Frames: {process.frames_needed}")
            if frag > 0: self.log(f" - Internal Fragmentation: {frag} KB")
            self.draw_memory_grid()
            self.show_page_table(pid) # Auto-show table for new process
            self.entry_pid.delete(0, tk.END)
            self.entry_psize.delete(0, tk.END)
        else:
            messagebox.showwarning("Allocation Failed", "Not enough memory.")
            self.log(f"Failed to allocate {pid}.")

    def remove_process(self):
        if not self.mem_manager: return
        pid = self.entry_remove_pid.get().strip()
        if self.mem_manager.deallocate_process(pid):
            self.log(f"Process {pid} removed.")
            self.draw_memory_grid()
            # Clear table if removed process was being viewed
            if self.selected_pid == pid:
                 self.selected_pid = None
                 self.pt_label.config(text="Page Table Viewer")
                 for item in self.page_table_tree.get_children(): self.page_table_tree.delete(item)
            self.entry_remove_pid.delete(0, tk.END)
        else:
            messagebox.showerror("Error", "Process ID not found.")

if __name__ == "__main__":
    root = tk.Tk()
    app = MemorySimulatorGUI(root)
    root.mainloop()