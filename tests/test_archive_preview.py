import zipfile
from pathlib import Path

from arife.core.models import FileEntry
from arife.plugins.archive_preview import ArchivePreviewPlugin


def test_supports_only_zip_files(tmp_path: Path) -> None:
    plugin = ArchivePreviewPlugin()

    zip_path = tmp_path / "data.zip"
    with zipfile.ZipFile(zip_path, "w"):
        pass
    assert plugin.supports(FileEntry.from_path(zip_path)) is True

    other = tmp_path / "file.txt"
    other.write_text("x")
    assert plugin.supports(FileEntry.from_path(other)) is False


def test_extract_reports_entry_count_and_size(tmp_path: Path) -> None:
    zip_path = tmp_path / "dataset.zip"
    with zipfile.ZipFile(zip_path, "w") as archive:
        archive.writestr("readme.txt", "hello")
        archive.writestr("data/values.csv", "a,b\n1,2\n")

    plugin = ArchivePreviewPlugin()
    values = plugin.extract(FileEntry.from_path(zip_path))

    assert values["Files"] == 2
    assert values["Entries"] == 2
    assert "First files" in values
    assert "readme.txt" in values["First files"]
    assert "data/values.csv" in values["First files"]
    assert "Encrypted" not in values


def test_extract_truncates_long_file_listings(tmp_path: Path) -> None:
    zip_path = tmp_path / "many.zip"
    with zipfile.ZipFile(zip_path, "w") as archive:
        for i in range(15):
            archive.writestr(f"file_{i:02d}.txt", "x")

    plugin = ArchivePreviewPlugin()
    values = plugin.extract(FileEntry.from_path(zip_path))

    assert values["Files"] == 15
    assert "5 more" in values["First files"]


def test_extract_counts_directory_entries_separately(tmp_path: Path) -> None:
    zip_path = tmp_path / "with_dirs.zip"
    with zipfile.ZipFile(zip_path, "w") as archive:
        archive.writestr("data/", "")
        archive.writestr("data/values.csv", "a,b\n1,2\n")

    plugin = ArchivePreviewPlugin()
    values = plugin.extract(FileEntry.from_path(zip_path))

    assert values["Entries"] == 2
    assert values["Files"] == 1
