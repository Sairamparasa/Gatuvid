from backend.src.app.rag.parsers.dispatcher import parse_document

from dataclasses import asdict

from .io_utils import write_json_atomic
from backend.src.app.rag.schemas import ParsedDocument
from .heliovolt_config import PARSER_OPTIONS
from .profile_documents import (
    RAW_DIR,
    discover_documents,
    profile_document,
)

from .heliovolt_config import (
    PARSER_OPTIONS,
    DEFERRED_SOURCES,
)

OUTPUT_PATH = RAW_DIR.parent / "processed" / "parsed_corpus.json"


def main() -> int:
    paths = discover_documents(RAW_DIR)

    all_documents: list[ParsedDocument] = []
    deferred: dict[str, str] = {}


    if not paths:
        raise RuntimeError("No documents found")
    skipped =0
    successful = 0
    failed = 0
    total_sections = 0

    for path in paths:
        source = path.relative_to(RAW_DIR).as_posix()
        if source in DEFERRED_SOURCES:
            skipped += 1
            print(f"SKIP: {source} - {DEFERRED_SOURCES[source]}")
            deferred[source] = DEFERRED_SOURCES[source]
            continue
        

        try:
            profile = profile_document(path, RAW_DIR)

            documents = parse_document(
                path,
                profile.relative_path,
                profile.sha256,
                PARSER_OPTIONS.get(source),
            )

            successful += 1
            all_documents.extend(documents)
            total_sections += len(documents)

            print(f"PASS: {source} ({len(documents)} sections)")

        except Exception as exc:
            failed += 1
            print(f"FAIL: {source} - {type(exc).__name__}: {exc}")

    print("\nParsing Report")
    print(f"Total files: {len(paths)}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    print(f"Parsed sections: {total_sections}")
    print(f"Skipped: {skipped}")

    if failed or not all_documents:
        print("Corpus not updated.")
        return 1

    save_corpus(all_documents, deferred)
    print(f"Corpus saved: {OUTPUT_PATH}")

    return 0

def save_corpus(
    documents: list[ParsedDocument],
    deferred: dict[str, str],
) -> None:
    payload = {
        "schema_version": 1,
        "total_sections": len(documents),
        "deferred_sources": deferred,
        "documents": [asdict(doc) for doc in documents],
    }

    write_json_atomic(OUTPUT_PATH, payload)

if __name__ == "__main__":
    raise SystemExit(main())