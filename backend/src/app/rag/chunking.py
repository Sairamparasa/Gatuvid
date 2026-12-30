from langchain_text_splitters import RecursiveCharacterTextSplitter

from .tokenization import count_tokens

import hashlib
import json

from .schemas import Chunk, ParsedDocument

CHUNK_SIZE = 384
CHUNK_OVERLAP = 48


def split_content(content: str) -> list[str]:
    if not content.strip():
        raise ValueError("Cannot chunk empty content")

    if count_tokens(content) <= CHUNK_SIZE:
        return [content]

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=count_tokens,
        separators=["\n\n", "\n", " ", ""],
    )

    chunks = splitter.split_text(content)

    if any(count_tokens(chunk) > CHUNK_SIZE for chunk in chunks):
        raise ValueError("Chunk exceeds token limit")

    return chunks

def generate_chunk_id(
    document: ParsedDocument,
    section_index: int,
    chunk_index: int,
    content: str,
) -> str:
    identity = json.dumps([
        document.source_path,
        document.source_hash,
        section_index,
        chunk_index,
        content,
    ])

    return hashlib.sha256(
        identity.encode("utf-8")
    ).hexdigest()

def chunk_document(
    document: ParsedDocument,
    section_index: int,
) -> list[Chunk]:
    contents = split_content(document.content)

    return [
        Chunk(
            chunk_id=generate_chunk_id(
                document, section_index, index, content
            ),
            content=content,
            source_path=document.source_path,
            source_hash=document.source_hash,
            section_index=section_index,
            chunk_index=index,
            token_count=count_tokens(content),
            page_number=document.page_number,
            section=document.section,
        )
        for index, content in enumerate(contents)
    ]