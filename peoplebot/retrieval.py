"""Retrieval over the HR policy documents.

Policies are split into chunks at Markdown headings (and every MAX_CHUNK_CHARS characters inside a
long section), embedded once when the app starts, and kept in memory. There are only a few dozen
chunks, so we do not need a vector database; the index is rebuilt on every restart (about 2 s).
"""

import math
import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path

# Chunks bigger than this mixed unrelated rules into one answer (e.g. meals and mileage).
MAX_CHUNK_CHARS = 500
DEFAULT_TOP_K = 3
# Tuned on a 40-question sample set: at 0.70 unrelated chunks got through, at 0.80 valid
# carry-over questions were missed. Below the threshold PeopleBot says it does not know.
DEFAULT_MIN_SIMILARITY = 0.75

Embed = Callable[[Sequence[str]], list[list[float]]]


@dataclass(frozen=True)
class Chunk:
    source: str  # "<file>#<heading-slug>", shown to employees as the citation
    text: str


@dataclass(frozen=True)
class Match:
    chunk: Chunk
    score: float


def _slug(heading: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", heading.lower()).strip("-") or "top"


def chunk_markdown(name: str, text: str, max_chars: int = MAX_CHUNK_CHARS) -> list[Chunk]:
    """Split a Markdown document into chunks, one or more per heading section."""
    chunks: list[Chunk] = []
    heading, lines = "top", []

    def flush() -> None:
        body = "\n".join(lines).strip()
        for start in range(0, len(body), max_chars):
            piece = body[start : start + max_chars].strip()
            if piece:
                chunks.append(Chunk(source=f"{name}#{_slug(heading)}", text=piece))

    for line in text.splitlines():
        if line.startswith("#"):
            flush()
            heading, lines = line.lstrip("#").strip(), []
        else:
            lines.append(line)
    flush()
    return chunks


def cosine(a: Sequence[float], b: Sequence[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b, strict=True))
    norm = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))
    return dot / norm if norm else 0.0


class PolicyIndex:
    def __init__(
        self,
        embed: Embed,
        top_k: int = DEFAULT_TOP_K,
        min_similarity: float = DEFAULT_MIN_SIMILARITY,
    ) -> None:
        self._embed = embed
        self.top_k = top_k
        self.min_similarity = min_similarity
        self._entries: list[tuple[Chunk, list[float]]] = []

    def add_directory(self, directory: str | Path) -> int:
        """Index every *.md file in the directory. Returns the number of chunks added."""
        added = 0
        for path in sorted(Path(directory).glob("*.md")):
            chunks = chunk_markdown(path.name, path.read_text(encoding="utf-8"))
            if not chunks:
                continue
            vectors = self._embed([c.text for c in chunks])
            self._entries.extend(zip(chunks, vectors, strict=True))
            added += len(chunks)
        return added

    def search(self, query: str) -> list[Match]:
        """The top_k most similar chunks, keeping only those at or above min_similarity."""
        if not self._entries:
            return []
        query_vector = self._embed([query])[0]
        scored = sorted(
            (Match(chunk, cosine(query_vector, vector)) for chunk, vector in self._entries),
            key=lambda match: match.score,
            reverse=True,
        )
        return [m for m in scored[: self.top_k] if m.score >= self.min_similarity]
