from pathlib import Path
from data_sources.rekordbox import parse_rekordbox_xml
from logic.library_analysis import find_unused_track_paths
import shutil

# Filter input paths returning Path objects that exist on the filesystem. 
def validate_paths(paths):
    valid_paths = []
    for p in paths:
        path_obj = Path(p)
        if path_obj.exists() and path_obj.is_file():
            valid_paths.append(path_obj)
    return valid_paths

def move_to_quarantine(paths_to_move):

    # Add folder to desktop for unused files
    desktop_folder = Path.home() / "Desktop" / "rekordbox_unused"
    desktop_folder.mkdir(exist_ok=True)

    print(f"\nIdentified {len(paths_to_move)} unused tracks.")
    
    # Handle case no tracks to relocate
    if len(paths_to_move) == 0:
        print("There are currently no unused tracks to relocate")
        return

    # Confirm with user before moving files
    confirmation = input(f"Do you want to relocate these tracks to '{desktop_folder}'? (y/n): ").strip().lower()
    if confirmation != "y":
        print("No files were relocated.")
        return

    # Initialize variables to track successfully moved files and failures
    moved_count = 0
    failed_moves = []

    # Relocate files to quarantine folder
    for path in paths_to_move:
        try:
            shutil.move(path, desktop_folder / path.name)
            moved_count += 1
        except Exception as e:
            print(f"Failed to move {path}: {e}")
            failed_moves.append(path)
    
    print(f"\nRelocated {moved_count} tracks to {desktop_folder}")

    # Display information on any failed moves
    if failed_moves:
        print(f"Failed to move {len(failed_moves)} tracks:")
        for fail in failed_moves:
            print(f" - {fail}")
    
    return

def main():
    # Path to rekordbox XML export
    xml_file = Path.home() / "Documents/rekordbox/exports/collection_export.xml"

    # Parse rekordbox XML
    collection_dict, playlist_keys  = parse_rekordbox_xml(xml_file)

    # Find unused track file paths
    unused_paths = find_unused_track_paths(collection_dict, playlist_keys)

    # Validate paths that still exisit on disk
    valid_unused_paths = validate_paths(unused_paths)

    # Move files to quarantine folder to be previewed before deletion
    move_to_quarantine(valid_unused_paths)


if __name__ == "__main__":
    main()
