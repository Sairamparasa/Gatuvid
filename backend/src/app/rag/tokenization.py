from functools import lru_cache

from tokenizers import Tokenizer


EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"


@lru_cache(maxsize=1)
def get_tokenizer() -> Tokenizer:
    tokenizer = Tokenizer.from_pretrained(EMBEDDING_MODEL)
    tokenizer.no_truncation()
    tokenizer.no_padding()

    return tokenizer


def count_tokens(text: str) -> int:
    return len(
        get_tokenizer().encode(
            text,
            add_special_tokens=False,
        ).ids
    )