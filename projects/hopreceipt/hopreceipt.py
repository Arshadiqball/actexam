"""hopreceipt — a multi-hop trace that explains every extra hop."""
from __future__ import annotations


def trace(hops: list[dict]) -> dict:
    if not hops:
        raise ValueError("hops required")
    cleaned = []
    for index, hop in enumerate(hops):
        query = str(hop.get("query", "")).strip()
        chunk = str(hop.get("chunk", "")).strip()
        if not query or not chunk:
            raise ValueError("query and chunk required")
        why = str(hop.get("why_next", "")).strip()
        last = index == len(hops) - 1
        if last and why:
            raise ValueError("last hop cannot demand another hop")
        if not last and not why:
            raise ValueError("why_next required")
        cleaned.append({"query": query, "chunk": chunk, "why_next": why})
    return {"count": len(cleaned), "hops": cleaned}
