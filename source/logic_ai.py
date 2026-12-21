"""
Music Folder Builder
--------------------
Interactively builds a yearly folder structure:

    2027/
    ├── ! All 2027 Songs
    ├── ! Kits
    ├── 1 January 2027/
    │   ├── Project Files
    │   └── Bounces
    └── ... through December

Run it:  python folder_builder.py
"""

import calendar
from pathlib import Path

# ---- Settings you can tweak ------------------------------------------------
DEFAULT_ROOT_FOLDERS = ["All {year} Songs"]   # {year} is filled in automatically
DEFAULT_MONTH_FOLDERS = ["Project Files (WORK IN PROGRESS)", "Project Files (FINISHED)", "Bounces"]
ROOT_PREFIX = "! "   # keeps root folders at the top of the list. Use "" for none.
# -----------------------------------------------------------------------------
def ask_top_name(year):
    value = input(f"What should the top folder be called? (Enter = {year}): ").strip()
    return value if value else str(year)

def is_duplicate(name, items, skip_index=None):
    return any(i.lower() == name.lower() for n, i in enumerate(items) if n != skip_index)

def ask_list(title, defaults):
    """Show the defaults, then collect extra names one by one until a blank line."""
    items = list(defaults)
    print(f"\n{title}")
    print("  Already included: " + (", ".join(items) if items else "(none)"))
    print("  Add more one at a time. Press Enter on a blank line when done.")
    while True:
        name = input("  + ").strip()
        if not name:
            return items
        if name.lower() in (i.lower() for i in items):
            print(f"    '{name}' is already in the list.")
        else:
            items.append(name)

def ask_number(count, prompt):
    """Ask for an item number between 1 and count. Returns the index, or None if cancelled."""
    span = "1" if count == 1 else f"1-{count}"
    while True:
        value = input(f"  {prompt} ({span}, Enter to cancel): ").strip()
        if not value:
            return None
        if value.isdigit() and 1 <= int(value) <= count:
            return int(value) - 1
        print(f"    Please enter a number from {span}.")


def change_list(title, items):
    """Show a numbered list and let the user remove, rename or add entries."""
    items = list(items)
    while True:
        print(f"\n{title}")
        if items:
            for n, item in enumerate(items, 1):
                print(f"  {n}. {item}")
            print("\n  [R]emove an item  |  [C]hange an item's name  |  [A]dd an item  |  [D]one")
        else:
            print("  (empty)")
            print("\n  [A]dd an item  |  [D]one")

        choice = input("  What would you like to do? ").strip().lower()

        if choice in ("d", "done", ""):
            return items

        if choice in ("a", "add"):
            name = input("  Name to add: ").strip()
            if not name:
                continue
            if is_duplicate(name, items):
                print(f"    '{name}' is already in the list.")
            else:
                items.append(name)

        elif choice in ("r", "remove") and items:
            index = ask_number(len(items), "Which item to remove?")
            if index is not None:
                print(f"    Removed '{items.pop(index)}'.")

        elif choice in ("c", "change") and items:
            index = ask_number(len(items), "Which item to rename?")
            if index is None:
                continue
            new_name = input(f"  New name for '{items[index]}': ").strip()
            if not new_name:
                continue
            if is_duplicate(new_name, items, skip_index=index):
                print(f"    '{new_name}' is already in the list.")
            else:
                print(f"    Changed '{items[index]}' to '{new_name}'.")
                items[index] = new_name

        else:
            print("    Please choose one of the options shown.")
                
def ask_year():
    while True:
        value = input("Which year? (e.g. 2027): ").strip()
        if value.isdigit() and len(value) == 4:
            return int(value)
        print("  Please enter a 4-digit year.")


def ask_location():
    value = input("Where should it be created? (Enter = current folder): ").strip().strip('"')
    return Path(value) if value else Path.cwd()


def build_plan(base, year, root_folders, month_folders, top_name):
    """Return every folder path to create."""
    top = base / top_name
    paths = [top]
    paths += [top / f"{ROOT_PREFIX}{name}" for name in root_folders]
    for number in range(1, 13):
        month = top / f"{number} {calendar.month_name[number]} {year}"
        paths.append(month)
        paths += [month / sub for sub in month_folders]
    return paths


def show_preview(base, year, root_folders, month_folders, top_name):
    print(f"\nThis will create, inside {base}:\n")
    print(f"  {top_name}/")
    for name in root_folders:
        print(f"  ├── {ROOT_PREFIX}{name}")
    for number in (1, 2):
        print(f"  ├── {number} {calendar.month_name[number]} {year}/")
        for sub in month_folders:
            print(f"  │     └── {sub}")
    print("  └── ... through 12 " + calendar.month_name[12] + f" {year} (same subfolders)")


def main():
    print("=== Music Folder Builder ===\n")
    year = ask_year()
    base = ask_location()
    top_name = ask_top_name(year)                                     # NEW
    root_defaults = [name.format(year=year) for name in DEFAULT_ROOT_FOLDERS]
    root_folders = ask_list("Root folders (top level, e.g. Kits, Templates, Back Log)", root_defaults)
    month_folders = ask_list("Folders inside each month (e.g. Samples)", DEFAULT_MONTH_FOLDERS)

    while True:
        show_preview(base, year, root_folders, month_folders, top_name)   # CHANGED
        if input("\nCreate these folders? (y/n): ").strip().lower() == "y":
            break

        print("\nWhat would you like to do?")
        print("  1. Edit root folders")
        print("  2. Edit month subfolders")
        print("  3. Rename the top folder")                          # NEW
        print("  4. Reset everything and start over")
        print("  5. Cancel (create nothing)")
        choice = input("Choose 1-4: ").strip()

        if choice == "1":
            root_folders = change_list("Root folders", root_folders)
        elif choice == "2":
            month_folders = change_list("Month subfolders", month_folders)
        elif choice == "3":                                          # NEW
            top_name = ask_top_name(year)
        elif choice == "4":
            print("\nStarting over...\n")
            return main()
        else:
            print("Cancelled. Nothing was created.")
            return

    created = skipped = 0
    for path in build_plan(base, year, root_folders, month_folders):
        if path.exists():
            skipped += 1
        else:
            path.mkdir(parents=True)
            created += 1

    print(f"\nDone. Created {created} folders, skipped {skipped} that already existed.")


if __name__ == "__main__":
    main()