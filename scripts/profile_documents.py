from pathlib import Path
import hashlib
from dataclasses import dataclass
from collections import defaultdict,Counter
PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"

SUPPORTED_EXTENSIONS = {
    ".pdf", ".txt", ".md", ".docx", ".json", ".csv"
}


def discover_documents(directory: Path) -> list[Path]:
    if not directory.is_dir():
        raise NotADirectoryError(directory)

    return sorted(
        path
        for path in directory.rglob("*")
        if path.is_file()
        and path.suffix.lower() in SUPPORTED_EXTENSIONS
        and not any(
            part.startswith(".")
            for part in path.relative_to(directory).parts
        )
    )
def calculate_file_hash(path: Path) -> str:
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


@dataclass(frozen=True, slots=True)
class DocumentProfile:
    relative_path: str
    extension: str
    size_bytes: int
    sha256: str


def profile_document(path: Path, root: Path) -> DocumentProfile:
    return DocumentProfile(
        relative_path=path.relative_to(root).as_posix(),
        extension=path.suffix.lower(),
        size_bytes=path.stat().st_size,
        sha256=calculate_file_hash(path),
    )

def find_duplicates(
    profiles: list[DocumentProfile],
) -> dict[str, list[str]]:
    groups: dict[str, list[str]] = defaultdict(list)

    for profile in profiles:
        groups[profile.sha256].append(profile.relative_path)

    return {
        digest: paths
        for digest, paths in groups.items()
        if len(paths) > 1
    }

def find_empty_files(
    profiles: list[DocumentProfile],
) -> list[str]:
    return [
        profile.relative_path
        for profile in profiles
        if profile.size_bytes == 0
    ]


def main() -> None:
    documents = discover_documents(RAW_DIR)

    if not documents:
        raise RuntimeError("No supported documents found")

    profiles = [
        profile_document(path, RAW_DIR)
        for path in documents
    ]

    duplicates = find_duplicates(profiles)
    empty_files = find_empty_files(profiles)

    extensions = Counter(
        profile.extension for profile in profiles
    )

    total_size = sum(
        profile.size_bytes for profile in profiles
    )

    print("Document Profiling Report")
    print(f"Total documents: {len(profiles)}")
    print(f"Total size: {total_size / 1024:.2f} KiB")
    print(f"Empty files: {len(empty_files)}")
    print(f"Duplicate groups: {len(duplicates)}")

    for extension, count in sorted(extensions.items()):
        print(f"{extension}: {count}")

    for path in empty_files:
        print(f"Empty: {path}")

    for paths in duplicates.values():
        print(f"Duplicates: {paths}")


if __name__ == "__main__":
    main()