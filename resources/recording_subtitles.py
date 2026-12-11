"""Select broadcast bitmap captions only for file-based TS playback."""
from urllib.parse import urlsplit


def bitmap_subtitle(file_path, subtitles):
    url = urlsplit(file_path)
    if url.scheme.lower() not in ('', 'file', 'nfs', 'smb'):
        return None
    if not url.path.lower().endswith(('.ts', '.m2ts', '.mts')):
        return None
    for subtitle in subtitles:
        if subtitle.get('name') == 'Japanese ARIB captions (bitmap)':
            return subtitle['index']
    return None
