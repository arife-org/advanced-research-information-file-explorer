"""Built-in plugin previewing the contents of ZIP archives."""
from __future__ import annotations

import zipfile

from arife.core.models import FileEntry
from arife.core.plugin import InfoPlugin
from arife.plugins.basic_metadata import human_size

_SUPPORTED_SUFFIXES = {".zip"}
_MAX_LISTED_ENTRIES = 10


class ArchivePreviewPlugin(InfoPlugin):
    id = "archive_preview"
    display_name = "Archive Preview"
    description = "Entry count, uncompressed size, and a file listing for ZIP archives."

    def supports(self, entry: FileEntry) -> bool:
        return not entry.is_dir and entry.suffix in _SUPPORTED_SUFFIXES

    def extract(self, entry: FileEntry) -> dict[str, object]:
        with zipfile.ZipFile(entry.path) as archive:
            infos = archive.infolist()

        files = [info for info in infos if not info.is_dir()]
        total_uncompressed = sum(info.file_size for info in files)

        result: dict[str, object] = {
            "Entries": len(infos),
            "Files": len(files),
            "Uncompressed size": human_size(total_uncompressed),
        }

        names = [info.filename for info in files[:_MAX_LISTED_ENTRIES]]
        if names:
            listing = ", ".join(names)
            if len(files) > _MAX_LISTED_ENTRIES:
                listing += f", ... ({len(files) - _MAX_LISTED_ENTRIES} more)"
            result["First files"] = listing

        if any(info.flag_bits & 0x1 for info in infos):
            result["Encrypted"] = "Yes"

        return result
