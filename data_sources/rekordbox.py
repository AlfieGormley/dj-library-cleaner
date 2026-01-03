from pathlib import Path
from xml.etree import ElementTree as ET
from urllib.parse import urlparse, unquote

# Function for converting a file url to a file path
def file_url_to_path(file_url):
    parsed_url = urlparse(file_url)
    file_path = Path(unquote(parsed_url.path))
    return file_path

def parse_rekordbox_xml(xml_path):
    
    # Ensure the xml_path is a path object
    xml_path = Path(xml_path)  

    # Creates an element tree object that represents the XML document in memory
    tree = ET.parse(xml_path)

    # Collects the root element of the tree object
    root = tree.getroot()

    # Initialise lookup dictionary for the collection
    collection_dict = {}

    # Build lookup dictionary mapping trackID's to their locations
    for track in root.findall(".//COLLECTION/TRACK"):
        track_id = track.get("TrackID")
        location = track.get("Location")
        if track_id and location is not None:
            collection_dict[track_id] = file_url_to_path(location)

    
    # Recursive function for collecting all track keys from playlists
    def collect_playlist_keys(node):
        keys = set()
        for child in node:
            if child.tag == "TRACK" and "Key" in child.attrib:
                keys.add(child.attrib["Key"])
            elif child.tag == "NODE":
                keys.update(collect_playlist_keys(child))

        return keys

    # Find the top-level playlist node (<NODE Name="ROOT">) inside <PLAYLISTS>
    playlist_root = root.find("PLAYLISTS/NODE[@Name='ROOT']")

    # Saftey check: return an empty set if ROOT playlst doesnt exisit
    if playlist_root is None:
        playlist_keys = set()
    else:
        playlist_keys = collect_playlist_keys(playlist_root)

    return collection_dict, playlist_keys