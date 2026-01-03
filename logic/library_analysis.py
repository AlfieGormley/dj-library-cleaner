
def find_unused_track_paths(collection_dict, playlist_keys):
    
    unused_track_keys = set(collection_dict.keys()) - playlist_keys
    unused_paths = {collection_dict[key] for key in unused_track_keys}

    return unused_paths
    