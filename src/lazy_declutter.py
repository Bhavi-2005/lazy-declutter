# lazy_declutter.py
# Beginner-friendly desktop organizer that works if Desktop is in OneDrive or the normal location.

from pathlib import Path
import shutil
import os

# ---- classify files by extension ----
def classify_file(file: Path) -> str:
    ext = file.suffix.lower()
    if ext in [".jpg", ".jpeg", ".png", ".gif", ".webp", ".heic"]:
        return "Images"
    if ext in [".pdf", ".doc", ".docx", ".txt", ".rtf"]:
        return "Documents"
    if ext in [".mp4", ".mov", ".mkv", ".avi"]:
        return "Videos"
    if ext in [".zip", ".tar", ".gz", ".rar", ".7z"]:
        return "Archives"
    if ext in [".py", ".js", ".java", ".c", ".cpp", ".html", ".css"]:
        return "Code"
    return "Others"

# ---- move files into subfolders ----
def organize(folder_path: Path):
    if not folder_path.exists() or not folder_path.is_dir():
        print("Folder does not exist:", folder_path)
        return

    for f in folder_path.iterdir():
        # skip hidden files and folders
        if f.name.startswith('.') or f.name == 'desktop.ini':
            continue
        # only move files (not directories)
        if f.is_file():
            try:
                dest_folder = folder_path / classify_file(f)
                dest_folder.mkdir(exist_ok=True)
                dest_path = dest_folder / f.name
                # handle name conflict - append number if exists
                i = 1
                while dest_path.exists():
                    dest_path = dest_folder / f"{f.stem} ({i}){f.suffix}"
                    i += 1
                shutil.move(str(f), str(dest_path))
                print(f"Moved {f.name} → {dest_folder.name}")
            except PermissionError:
                print("Permission denied, skipping:", f)
            except Exception as e:
                print("Error moving", f, ":", e)

# ---- try to find Desktop automatically ----
def find_desktop() -> Path:
    candidates = [
        Path.home() / "Desktop",
        Path.home() / "OneDrive" / "Desktop",
        Path.home() / "OneDrive" / "Desktop (Personal)",
        Path(os.environ.get('USERPROFILE', '')) / "Desktop",
    ]
    for c in candidates:
        if c.exists() and c.is_dir():
            return c
    # fallback: ask user
    print("Could not auto-find Desktop. Please paste the full folder path to organize (example: C:\\Users\\Bhavishya\\OneDrive\\Desktop):")
    p = input("Folder path: ").strip()
    return Path(p)

# ---- main ----
if __name__ == "__main__":
    # allow optional argument --target when running: py lazy_declutter.py --target "C:\path\to\folder"
    import sys
    target = None
    if "--target" in sys.argv:
        idx = sys.argv.index("--target")
        if idx + 1 < len(sys.argv):
            target = Path(sys.argv[idx + 1]).expanduser().resolve()

    if target is None:
        desktop = find_desktop()
    else:
        desktop = target

    print("Organizing:", desktop)
    organize(desktop)
    print("Done!")
