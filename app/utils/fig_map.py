"""Map DI 'figures' JSON to stored slide images (slide_<n>_fig_<m>.*)."""

from __future__ import annotations
import os
import re
import glob
from typing import Dict, List, Tuple

FILENAME_RE = re.compile(r"^slide_(\d+)_fig_(\d+)\.(png|jpg|jpeg)$", re.I)


def build_dir_manifest(fig_dir: str = "stored_figures") -> Tuple[Dict, Dict]:
    """
    Scan stored_figures and build:
      - manifest: {"figures":[{slide_index, seq_on_slide, stored_path, figure_id}]}
      - index: {(slide_index, seq_on_slide) -> entry}
    """
    figures: List[Dict] = []
    for path in glob.glob(os.path.join(fig_dir, "*")):
        name = os.path.basename(path)
        m = FILENAME_RE.match(name)
        if not m:
            continue
        slide = int(m.group(1))
        seq = int(m.group(2))
        abs_path = os.path.abspath(path).replace("\\", "/")
        entry = {
            "slide_index": slide,
            "seq_on_slide": seq,
            "stored_path": abs_path,        # <— absolute
            "figure_id": f"s{slide}_f{seq}",
        }

        figures.append(entry)

    figures.sort(key=lambda e: (e["slide_index"], e["seq_on_slide"]))
    idx = {(e["slide_index"], e["seq_on_slide"]): e for e in figures}
    return {"figures": figures}, idx


def normalize_di_figures(di_json: Dict) -> List[Dict]:
    """
    Deduplicate DI 'figures' array → [{"di_id","page","seq","caption","raw"}].
    Accepts ids like "3.1" (page.fig_seq).
    """
    out, seen = [], set()
    for f in di_json.get("figures", []):
        di_id = str(f.get("id", "")).strip()
        page = int(f.get("boundingRegions", [{}])[0].get("pageNumber", 0))
        cap = ((f.get("caption") or {}).get("content") or "").strip()
        key = (di_id, page, cap)
        if key in seen:
            continue
        seen.add(key)

        seq = None
        if di_id and "." in di_id:
            try:
                _, seq = di_id.split(".", 1)
                seq = int(seq)
            except ValueError:
                seq = None

        out.append({"di_id": di_id, "page": page,
                   "seq": seq, "caption": cap, "raw": f})
    return out


def map_di_to_stored(di_figs, dir_index, page_offset: int = 0):
    """
    Join DI -> stored files.

    1) Try exact (page, seq).
    2) Fallback: pick the closest seq that exists on that page.
    3) If still nothing, leave unresolved.
    """
    # Build a page -> [(seq, entry), ...] helper for fallbacks
    by_page = {}
    for (slide, seq), entry in dir_index.items():
        by_page.setdefault(slide, []).append((seq, entry))
    for lst in by_page.values():
        lst.sort(key=lambda x: x[0])  # order by seq

    resolved, unresolved = [], []
    for d in di_figs:
        page = d["page"] + page_offset if d.get("page") else None
        seq = d.get("seq")

        cand = dir_index.get((page, seq)) if (page and seq) else None

        if not cand:  # fallback: nearest seq on that page
            options = by_page.get(page, [])
            if options:
                if seq is None:
                    # only page known → first on page
                    cand = options[0][1]
                else:
                    # pick seq with min |seq - di_seq|
                    cand = min(options, key=lambda s_e: abs(s_e[0] - seq))[1]

        if cand:
            resolved.append({
                **d,
                "stored_path": cand["stored_path"],
                "figure_id":   cand["figure_id"],
                "slide_index": cand["slide_index"],
                "seq_on_slide": cand["seq_on_slide"],
            })
        else:
            unresolved.append(d)

    return resolved, unresolved


def attach_figures_to_topics(
    topics_json: Dict,
    resolved_list: List[Dict],
    max_per_topic: int | None = None,   # set to 1 if you want only one per topic
) -> Dict:
    """
    topics_json: {"topics":[{"title":..., "figures":[{... DI figure ...}], ...}]}
    Adds a de-duplicated "resolved_figures" per topic.
    """
    # index resolved figures by (di_id, page)
    idx = {(r["di_id"], r["page"]): r for r in resolved_list}

    for t in topics_json.get("topics", []):
        res, seen = [], set()
        for f in t.get("figures", []):
            di_id = f.get("id")
            # Azure DI sometimes gives pageNumber as str; be defensive
            try:
                page = int(f.get("boundingRegions", [{}])[
                           0].get("pageNumber", 0))
            except Exception:
                page = f.get("page", 0)

            m = idx.get((di_id, page))
            if not m:
                continue

            # de-dup key: prefer stored_path; fallback to (page, seq_on_slide)
            key = m.get("stored_path") or (
                m.get("page"), m.get("seq_on_slide"))
            if key in seen:
                continue
            seen.add(key)

            res.append({
                "figure_id": m["figure_id"],
                "stored_path": m["stored_path"],
                "caption": m.get("caption"),
                "page": m["page"],
                "slide_index": m["slide_index"],
                "seq_on_slide": m["seq_on_slide"],
            })

            if max_per_topic and len(res) >= max_per_topic:
                break

        t["resolved_figures"] = res

    return topics_json


def topic_explanation_with_images(topic: dict, openai_explanation: str) -> str:
    """
    Merge OpenAI explanation (plain text or HTML) with resolved images for a topic.
    Returns a single HTML string for UI display (not markdown).
    """
    html = f"<div>{openai_explanation}</div>"
    figures = topic.get("resolved_figures", [])
    if figures:
        html += "<div style='margin-top:1em;'>"
        for fig in figures:
            img_path = fig.get("stored_path")
            caption = fig.get("caption") or fig.get("figure_id")
            if img_path:
                html += f"<div style='margin-bottom:1em;'><img src='file://{img_path}' style='max-width:400px;'><br><b>{caption}</b></div>"
        html += "</div>"
    return html
