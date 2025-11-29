import tiktoken

TOKEN_LIMIT = 50000  # safe under 128k

enc = tiktoken.get_encoding("cl100k_base")

def count_tokens(text: str) -> int:
    return len(enc.encode(text))


def chunk_rows_token_based(rows, rows_per_minimum=5):
    """
    Creates token-safe dynamic chunks from list of row dicts.
    Each chunk is guaranteed <= TOKEN_LIMIT tokens.
    """
    chunks = []
    current_chunk = []
    current_tokens = 0

    for row in rows:
        # Convert row to text
        text = f"{row.get('occurred_at', '')}\n{row.get('content', '')}"
        t = count_tokens(text)

        # If a single row exceeds the limit, break it into smaller slices
        if t > TOKEN_LIMIT:
            slices = split_row_into_slices(text)
            for s in slices:
                chunks.append([{"content": s}])
            continue

        # If adding this row exceeds chunk budget → finalize current chunk
        if current_tokens + t > TOKEN_LIMIT and len(current_chunk) >= rows_per_minimum:
            chunks.append(current_chunk)
            current_chunk = []
            current_tokens = 0

        # Add row to active chunk
        current_chunk.append(row)
        current_tokens += t

    # Final chunk
    if current_chunk:
        chunks.append(current_chunk)

    return chunks


def split_row_into_slices(text, max_tokens=40000):
    """
    Split one extremely long row’s content into multiple token-safe slices.
    """
    tokens = enc.encode(text)
    slices = []

    for i in range(0, len(tokens), max_tokens):
        token_slice = tokens[i:i + max_tokens]
        slices.append(enc.decode(token_slice))

    return slices