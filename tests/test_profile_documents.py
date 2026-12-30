from pathlib import Path

from scripts.profile_documents import (
    find_empty_files,
    profile_document,
)


def test_detects_empty_file(tmp_path: Path) -> None:
    # Arrange
    file = tmp_path / "empty.txt"
    file.touch()

    # Act
    profile = profile_document(file, tmp_path)
    result = find_empty_files([profile])

    # Assert
    assert result == ["empty.txt"]