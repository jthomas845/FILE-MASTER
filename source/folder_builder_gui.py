"""
Music Folder Builder - Window Version
-------------------------------------
Same folder structure as logic_ai.py, with a point-and-click window.
Keep this file in the SAME folder as logic_ai.py (it reuses its code).

Run it:  python folder_builder_gui.py
"""

import io
import tkinter as tk
from contextlib import redirect_stdout
from datetime import date
from pathlib import Path
from tkinter import filedialog, messagebox, simpledialog, ttk

from logic_ai import (
    DEFAULT_MONTH_FOLDERS,
    DEFAULT_ROOT_FOLDERS,
    build_plan,
    is_duplicate,
    show_preview,
)


# ---- Logic that doesn't need a window (easy to test) -------------------------
def default_year():
    today = date.today()
    return today.year + 1 if today.month >= 11 else today.year


def parse_year(text):
    text = text.strip()
    return int(text) if text.isdigit() and len(text) == 4 else None


def preview_text(base, year, root_folders, month_folders, top_name):
    """Reuse the command-line preview so both versions always match."""
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        show_preview(base, year, root_folders, month_folders, top_name)
    return buffer.getvalue()


def create_folders(base, year, root_folders, month_folders, top_name):
    """Build the folders. Returns (created, skipped)."""
    created = skipped = 0
    for path in build_plan(base, year, root_folders, month_folders, top_name):
        if path.exists():
            skipped += 1
        else:
            path.mkdir(parents=True)
            created += 1
    return created, skipped


# ---- The window --------------------------------------------------------------
class FolderBuilderApp:
    def __init__(self, window):
        self.window = window
        window.title("File Master")
        window.minsize(760, 640)

        year = default_year()
        self.last_year = str(year)
        self.year_var = tk.StringVar(value=str(year))
        self.top_var = tk.StringVar(value="< my folder >")
        self.location_var = tk.StringVar(value=str(Path.home()))
        self.root_items = [name.format(year=year) for name in DEFAULT_ROOT_FOLDERS]
        self.month_items = list(DEFAULT_MONTH_FOLDERS)

        self.build_layout()
        self.refresh()

    # -- layout --
    def build_layout(self):
        frame = ttk.Frame(self.window, padding=12)
        frame.pack(fill="both", expand=True)
        frame.columnconfigure(1, weight=1)

        #root = tk.Tk()
        self.window.iconbitmap(r'C:\Users\hyper\Desktop\Python Workspace\FILE-MASTER (v1)\source\hammer.ico')
        
        ttk.Label(frame, text="Year").grid(row=0, column=0, sticky="w", pady=4)
        year_entry = ttk.Entry(frame, textvariable=self.year_var, width=10)
        year_entry.grid(row=0, column=1, sticky="w", pady=4)

        ttk.Label(frame, text="Top folder name").grid(row=1, column=0, sticky="w", pady=4)
        ttk.Entry(frame, textvariable=self.top_var).grid(row=1, column=1, sticky="ew", pady=4)
        ttk.Label(frame, text="(leave blank to use the year)", foreground="gray").grid(
            row=1, column=2, sticky="w", padx=6
        )

        ttk.Label(frame, text="Create it in").grid(row=2, column=0, sticky="w", pady=4)
        ttk.Entry(frame, textvariable=self.location_var).grid(row=2, column=1, sticky="ew", pady=4)
        ttk.Button(frame, text="Browse...", command=self.browse).grid(row=2, column=2, padx=6)

        lists = ttk.Frame(frame)
        lists.grid(row=3, column=0, columnspan=3, sticky="nsew", pady=10)
        lists.columnconfigure((0, 1), weight=1)
        self.root_box = self.build_list_panel(lists, 0, "Root folders", self.root_items)
        self.month_box = self.build_list_panel(lists, 1, "Folders inside each month", self.month_items)

        ttk.Label(frame, text="Preview").grid(row=4, column=0, sticky="w")
        self.preview = tk.Text(frame, height=14, state="disabled", font=("Courier", 10), wrap="none")
        self.preview.grid(row=5, column=0, columnspan=3, sticky="nsew")
        frame.rowconfigure(5, weight=1)

        ttk.Button(frame, text="Create Folders", command=self.create).grid(
            row=6, column=0, columnspan=3, pady=(10, 0), ipadx=20, ipady=4
        )

        for var in (self.year_var, self.top_var, self.location_var):
            var.trace_add("write", lambda *_: self.on_field_change())

    def build_list_panel(self, parent, column, title, items):
        panel = ttk.LabelFrame(parent, text=title, padding=8)
        panel.grid(row=0, column=column, sticky="nsew", padx=4)
        panel.columnconfigure(0, weight=1)

        box = tk.Listbox(panel, height=7, exportselection=False)
        box.grid(row=0, column=0, columnspan=3, sticky="nsew")

        ttk.Button(panel, text="Add", command=lambda: self.add_item(items)).grid(row=1, column=0, pady=(6, 0))
        ttk.Button(panel, text="Rename", command=lambda: self.rename_item(items, box)).grid(row=1, column=1, pady=(6, 0))
        ttk.Button(panel, text="Remove", command=lambda: self.remove_item(items, box)).grid(row=1, column=2, pady=(6, 0))
        return box

    # -- list actions --
    def add_item(self, items):
        name = simpledialog.askstring("Add folder", "Folder name:", parent=self.window)
        name = (name or "").strip()
        if not name:
            return
        if is_duplicate(name, items):
            messagebox.showinfo("Already there", f"'{name}' is already in the list.")
            return
        items.append(name)
        self.refresh()

    def rename_item(self, items, box):
        selection = box.curselection()
        if not selection:
            messagebox.showinfo("Pick one", "Click an item in the list first.")
            return
        index = selection[0]
        name = simpledialog.askstring(
            "Rename folder", "New name:", initialvalue=items[index], parent=self.window
        )
        name = (name or "").strip()
        if not name:
            return
        if is_duplicate(name, items, skip_index=index):
            messagebox.showinfo("Already there", f"'{name}' is already in the list.")
            return
        items[index] = name
        self.refresh()

    def remove_item(self, items, box):
        selection = box.curselection()
        if not selection:
            messagebox.showinfo("Pick one", "Click an item in the list first.")
            return
        items.pop(selection[0])
        self.refresh()

    # -- other actions --
    def browse(self):
        chosen = filedialog.askdirectory(initialdir=self.location_var.get() or str(Path.home()))
        if chosen:
            self.location_var.set(chosen)

    def on_field_change(self):
        """If the year changes, update the year inside the root folder names too."""
        new_year = self.year_var.get().strip()
        if parse_year(new_year) and new_year != self.last_year:
            self.root_items[:] = [name.replace(self.last_year, new_year) for name in self.root_items]
            self.last_year = new_year
        self.refresh()

    def current_settings(self):
        year = parse_year(self.year_var.get())
        top_name = self.top_var.get().strip() or self.year_var.get().strip()
        base = Path(self.location_var.get().strip().strip('"') or ".")
        return year, base, top_name

    def refresh(self):
        for box, items in ((self.root_box, self.root_items), (self.month_box, self.month_items)):
            box.delete(0, "end")
            for item in items:
                box.insert("end", item)

        year, base, top_name = self.current_settings()
        if year is None:
            text = "Please enter a 4-digit year."
        else:
            text = preview_text(base, year, self.root_items, self.month_items, top_name)
        self.preview.config(state="normal")
        self.preview.delete("1.0", "end")
        self.preview.insert("1.0", text)
        self.preview.config(state="disabled")

    def create(self):
        year, base, top_name = self.current_settings()
        if year is None:
            messagebox.showerror("Year needed", "Please enter a 4-digit year.")
            return
        try:
            created, skipped = create_folders(base, year, self.root_items, self.month_items, top_name)
        except OSError as error:
            messagebox.showerror("Couldn't create folders", str(error))
            return
        messagebox.showinfo(
            "Done", f"Created {created} folders.\nSkipped {skipped} that already existed."
        )


def main():
    window = tk.Tk()
    FolderBuilderApp(window)
    window.mainloop()


if __name__ == "__main__":
    main()
    