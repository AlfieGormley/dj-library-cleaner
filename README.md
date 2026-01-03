# dj-library-cleaner
Safely relocate music files not used by your Rekordbox library

Project Motivation:

Over time music libraries accumulate thousands of tracks that are no longer used in playlists. These unused files occupy unnecessary storage space. Rekordbox does not provide functionality for identification and deletion of files that are unused across a users playlists. This project is a tool that analyses Rekordbox XML exports and safely relocates music files that are no longer referenced by a user's playlists.

Project Structure

Rekordbox.py:
 - file_url_to_path(file_url):

    This helper function converts a file URL into a Python Path object. Rekordbox XML exports use file URLs to reference the location of music files. Using this function allows the program to work directly with local filesystem paths, enabling checks like .exists() to safely identify missing files before attempting operations.

 - parse_rekordbox_xml(xml_path):

    This function is passed an xml_path pointing to the XML export of the users rekordbox collection.
    The function first ensures the xml_path is a Path object using the pathlib module's Path class.
    After confirming the xml_path is a Path object we use Python's built-in xml.etree.ElementTree
    module to parse the XML file into memory. This creates an element tree object that represents
    the full XML document in memory. We then retrieve the root element of the XML document from this
    tree object using the getroot() function. This root element serves as an entry point for traversing
    the XML tree. 
    
    Our next step is to create a lookup dictionary of the collection. This is necessary as in rekordbox playlists do not store file paths directly; they store unique Track IDs and associate them with file URLs. We convert these file URLs into local filesystem paths using the file_url_to_path helper function. Building a dictionary that maps each track ID to its corresponding file path enables fast lookups when comparing playlists against the full collection.

    After building the lookup dictionary we process playlist data contained within the XML export. Rekordbox playlists are stored as a nested tree structure composed of <NODE> elements that represent either folders or playlists. Playlists contain <TRACK> elements that reference tracks by their unique Track ID via the "Key" attribute.

    Due to the nested playlist structure we use a recursive approach to traverse the playlist tree. A helper function (collect_playlist_keys) explores each node, collecting keys from <TRACK> elements and recursively descending into child <NODE> elements. This approach ensures all track keys are collected from all playlists regardless of nesting depth. Once the traversal is complete we have
    constructed our set of unique track ID's which represent all the tracks currently used across our playlists.

library_analysis.py:
 - find_unused_track_paths(collection_dict, playlist_keys):

    This function uses the collection dictionary and the set of playlist Track IDs created by parse_rekordbox_xml function to identify unused tracks. The function computes the set difference between collection Track IDs and the playlist Track IDs, resulting in a set of unused Track IDs. Using Python’s set operations ensures an efficient comparison and that all entries are unique.
     
    Next the unused Track IDs are mapped to their file paths. Iterating through the set of unused IDs and retrieving each path from the collection dictionary generates a set of file paths for unused tracks that can safely be removed or relocated.

cleaner.py:
 - validate_paths(paths):

    This function takes a collection of file paths and returns only those that exist on the local filesystem. Each path is converted into a Path object and checked using .exists() and .is_file(). This ensures that directories, invalid paths and stale references are excluded from file operations. Executing this validation step prevents errors during file relocation.

 - move_to_quarantine(paths_to_move):

    This function relocates a pre-determined collection of files into a quarantine folder located on the user’s Desktop based on the file paths provided. If the folder does not already exist, it is created automatically.

    The function uses Python’s pathlib module to construct the destination path and shutil.move() to safely relocate each file. Files are moved individually inside a controlled loop, allowing errors to be handled on a per-file basis rather than terminating the entire process. Before any files are relocated, the user is shown how many unused tracks were identified and is prompted for confirmation. Any files that fail at the relocation stage are logged and reported at the end of execution. Files are never deleted automatically. This design decision ensures users have the opportunity to review and verify the quarantined tracks before manually deleting them.

 - main():

    This function is responsible for orchestrating the full cleanup workflow. It coordinates each stage
    of the process via calls to the lower-level functions defined across the project. The function performs the following in sequence:

    1 - Loads the Rekordbox XML export
    2 - Parses the XML to extract the full collection and playlist Track IDs
    3 - Identifies unused track file paths by comparing playlist usage against the collection
    4 - Validates that each unused path exists on disk and points to a real file
    5 - Relocates these unused files into a quarantine folder on the user's Desktop

    Centralising this logic in a single function maintains a clear separation between data parsing, analysis, and file operations, providing a simple and maintainable execution flow.

<img width="1142" height="1048" alt="Screenshot 2026-01-03 at 21 20 21" src="https://github.com/user-attachments/assets/a3a16cd5-6163-4717-9b8f-70a7d0f03c1e" />

