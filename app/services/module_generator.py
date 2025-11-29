# app/services/module_generator.py

import json
import textwrap
from typing import List

from app.agents.summarizer_agent import summarizer_agent
from app.agents.training_agent import training_agent

# -----------------------------
# Optional: token counting (tiktoken if available)
# -----------------------------
try:
    import tiktoken

    _enc = tiktoken.get_encoding("cl100k_base")

    def count_tokens(text: str) -> int:
        return len(_enc.encode(text))

except ImportError:
    _enc = None

    def count_tokens(text: str) -> int:
        # Fallback: crude approximation via words
        return len(text.split())


# Hard caps to stay well under model limits
SUMMARY_CHUNK_TOKEN_LIMIT = 50000   # for summarizer_agent
TRAINING_CHUNK_CHAR_LIMIT = 12000   # for training_agent (on compressed text)


def safe_text(x) -> str:
    """
    Normalize any agent output into a plain string.
    Works with Agno RunOutput, dicts, primitives, etc.
    """
    if x is None:
        return ""

    # Agno RunOutput usually exposes .content or .output
    if hasattr(x, "content"):
        return x.content
    if hasattr(x, "output"):
        return x.output

    if isinstance(x, dict):
        try:
            return json.dumps(x, ensure_ascii=False)
        except Exception:
            return str(x)

    return str(x)


# -------------------------------------------------
# Token-based chunking over a list of row texts
# -------------------------------------------------
def token_chunk_notes(notes_list: List[str],
                      token_limit: int = SUMMARY_CHUNK_TOKEN_LIMIT,
                      min_rows_per_chunk: int = 2) -> List[str]:
    """
    Create token-safe chunks from a list of row-level strings.

    - Each element of notes_list is a row-level text (typically one meeting row).
    - We accumulate rows into a chunk until adding another would breach token_limit.
    - If a single row is itself too large, we break it into smaller slices.
    """
    chunks: List[str] = []
    current_rows: List[str] = []
    current_tokens: int = 0

    for row_text in notes_list:
        text = row_text or ""
        t = count_tokens(text)

        # If a single row is larger than the limit, slice it directly
        if t > token_limit:
            # First, flush any existing chunk
            if current_rows:
                chunks.append("\n\n".join(current_rows))
                current_rows = []
                current_tokens = 0

            # Slice this huge row into smaller token-safe segments
            slices = _split_large_text(text, max_tokens=token_limit - 1000)
            chunks.extend(slices)
            continue

        # If adding this row would blow the budget, and we already have some rows,
        # finalize the current chunk (as long as it has at least min_rows_per_chunk).
        if current_tokens + t > token_limit and len(current_rows) >= min_rows_per_chunk:
            chunks.append("\n\n".join(current_rows))
            current_rows = []
            current_tokens = 0

        # Add row to current chunk
        current_rows.append(text)
        current_tokens += t

    # Final chunk
    if current_rows:
        chunks.append("\n\n".join(current_rows))

    return chunks


def _split_large_text(text: str, max_tokens: int) -> List[str]:
    """
    Split one extremely long text into multiple token-safe chunks.
    Uses tiktoken if available, otherwise falls back to character slicing.
    """
    if _enc is None:
        # Fallback: character-based rough slicing
        approx_chars = max_tokens * 4  # very rough heuristic
        return [text[i:i + approx_chars] for i in range(0, len(text), approx_chars)]

    tokens = _enc.encode(text)
    slices: List[str] = []
    for i in range(0, len(tokens), max_tokens):
        token_slice = tokens[i:i + max_tokens]
        slices.append(_enc.decode(token_slice))
    return slices


# -------------------------------------------------
# Compression pipeline: notes_list[List[str]] → compressed_text[str]
# -------------------------------------------------
def compress_notes(notes_list: List[str]) -> str:
    """
    High-level compression step:

    1. Take mapped row-level texts (one per meeting row).
    2. Group them into token-based chunks (<= SUMMARY_CHUNK_TOKEN_LIMIT).
    3. Summarize each chunk with summarizer_agent.
    4. Return a single combined compressed text.
    """
    print(f"Total mapped rows: {len(notes_list)}")

    if not notes_list:
        return ""

    row_chunks = token_chunk_notes(notes_list)
    print(f"Generated {len(row_chunks)} token-safe chunks for summarization")

    summaries: List[str] = []

    for i, chunk in enumerate(row_chunks, start=1):
        print(f"Summarizing chunk {i}/{len(row_chunks)}...")
        try:
            raw = summarizer_agent.run(chunk)
            summaries.append(safe_text(raw))
        except Exception as e:
            print(f"Error summarizing chunk {i}: {e}")

    combined = "\n".join(summaries)
    print("Compression complete. Compressed length:", len(combined))
    return combined


# -------------------------------------------------
# Module generation pipeline: compressed_text → topics JSON
# -------------------------------------------------
def generate_modules_from_notes(notes_list: List[str]):
    """
    Full pipeline entrypoint used by FastAPI route:

    Input  : notes_list = List[str] (one text per mapped row)
    Output : {"topics": [...]} for storage / retrieval

    Steps:
    1. Compress notes via summarizer_agent (token-based chunking).
    2. Optionally split compressed text into smaller char chunks.
    3. For each compressed chunk, call training_agent to generate JSON topics.
    4. Merge and return a combined {"topics": [...]} dict.
    """
    print("Preparing full text from mapped rows...")
    if not notes_list:
        return {"topics": []}

    # Step 1: compress
    print("Compressing notes...")
    reduced_text = compress_notes(notes_list)

    if not reduced_text.strip():
        print("Reduced text is empty after compression.")
        return {"topics": []}

    # Step 2: final coarse character-based chunking for training agent
    final_chunks = textwrap.wrap(reduced_text, TRAINING_CHUNK_CHAR_LIMIT)
    print(f"Generated {len(final_chunks)} compressed chunks for training module generation")

    all_topics = []

    # Step 3: generate modules per compressed chunk
    for i, chunk in enumerate(final_chunks, start=1):
        print(f"Generating modules from compressed chunk {i}/{len(final_chunks)}...")
        try:
            raw = training_agent.run(chunk)
            text = safe_text(raw)

            # training_agent is instructed to output JSON with "topics"
            parsed = json.loads(text)
            topics = parsed.get("topics", [])
            if isinstance(topics, list):
                all_topics.extend(topics)
        except json.JSONDecodeError as je:
            print(f"JSON parse error on chunk {i}: {je}")
            print("Raw content snippet:", text[:500])
        except Exception as e:
            print(f"Error generating modules on chunk {i}: {e}")

    print(f"Total topics generated: {len(all_topics)}")
    return {"topics": all_topics}