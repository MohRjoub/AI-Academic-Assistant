"""
Map stored figures (stored_figures/slide_<n>_fig_<m>.*) to the DI 'figures' inside
your extracted-topics JSON, and attach `resolved_figures` per topic.

"""
from __future__ import annotations
import json
import re
import glob
import os
from pathlib import Path
from typing import Dict, List, Optional
# import gradio as gr
FILENAME_RE = re.compile(
    r"^slide_(\d+)_fig_(\d+)\.(png|jpg|jpeg|bmp|gif|tif|tiff)$", re.I)
A4_HEIGHT_IN = 11.69

# ---------- scan stored_figures ----------


def build_dir_manifest(fig_dir: str) -> tuple[dict, dict, dict[int, list[dict]]]:
    figures: List[Dict] = []
    for p in glob.glob(os.path.join(fig_dir, "*")):
        name = os.path.basename(p)
        m = FILENAME_RE.match(name)
        if not m:
            continue
        slide = int(m.group(1))
        seq = int(m.group(2))
        entry = {
            "slide_index": slide,
            "seq_on_slide": seq,
            "stored_path": os.path.abspath(p).replace("\\", "/"),
            "figure_id": f"s{slide}_f{seq}",
        }
        figures.append(entry)

    figures.sort(key=lambda e: (e["slide_index"], e["seq_on_slide"]))
    idx = {(e["slide_index"], e["seq_on_slide"]): e for e in figures}
    buckets: Dict[int, List[Dict]] = {}
    for e in figures:
        buckets.setdefault(e["slide_index"], []).append(e)
    return {"figures": figures}, idx, buckets


def page_to_slide_indices(page: int, slides_per_page: int) -> List[int]:
    start = (page - 1) * slides_per_page + 1
    return list(range(start, start + slides_per_page))


def guess_slide_from_polygon(di_entry: Dict, slides_per_page: int) -> Optional[int]:
    """Use DI polygon Y centroid to choose vertical slot when multiple slides per page."""
    brs = di_entry.get("boundingRegions") or []
    if not brs or slides_per_page <= 1:
        return None
    page = int(brs[0].get("pageNumber", 0) or 0)
    poly = brs[0].get("polygon") or []
    if not page or not isinstance(poly, list) or len(poly) < 4:
        return None
    ys = poly[1::2]
    if not ys:
        return None
    y_avg = sum(ys) / len(ys)
    slot_h = A4_HEIGHT_IN / slides_per_page
    slot = int(max(0, min(slides_per_page - 1, y_avg // slot_h)))
    return (page - 1) * slides_per_page + (slot + 1)


def flatten_and_dedupe_di(doc: Dict) -> List[Dict]:
    """Collect all DI figures from topics, dedupe on (id,page,caption), parse optional seq from id like '2.3'."""
    out, seen = [], set()
    for t in (doc.get("topics") or {}).get("topics", []) or []:
        for f in t.get("figures", []) or []:
            di_id = str(f.get("id", "")).strip()
            brs = f.get("boundingRegions") or []
            page = int(brs[0].get("pageNumber", 0)) if brs else 0
            cap = ((f.get("caption") or {}).get("content") or "").strip()
            key = (di_id, page, cap)
            if key in seen:
                continue
            seen.add(key)
            seq = None
            if di_id and "." in di_id:
                try:
                    _, seq_s = di_id.split(".", 1)
                    seq = int(seq_s)
                except ValueError:
                    pass
            out.append({"di_id": di_id, "page": page,
                       "seq": seq, "caption": cap, "raw": f})
    return out

# ---------- mapping ----------


def map_di_to_stored(
    di_figs: List[Dict],
    index_by_key: Dict[tuple[int, int], Dict],
    buckets_by_slide: Dict[int, List[Dict]],
    slides_per_page: int,
) -> tuple[List[Dict], List[Dict]]:
    used = set()
    resolved, unresolved = [], []

    for d in di_figs:
        page = d.get("page") or 0
        seq = d.get("seq")
        raw = d.get("raw") or {}

        # Build candidate slide list (best guess first)
        candidates = []
        sg = guess_slide_from_polygon(raw, slides_per_page)
        if sg:
            candidates.append(sg)
        candidates += [s for s in page_to_slide_indices(
            page, slides_per_page) if s not in candidates]

        chosen = None

        # 1) Try exact (slide, seq)
        if seq is not None:
            for s in candidates:
                cand = index_by_key.get((s, seq))
                if cand and cand["stored_path"] not in used:
                    chosen = cand
                    break

        # 2) Fallback: first unused on the most likely slide(s)
        if not chosen:
            for s in candidates:
                for e in buckets_by_slide.get(s, []):
                    if e["stored_path"] not in used:
                        chosen = e
                        break
                if chosen:
                    break

        if chosen:
            used.add(chosen["stored_path"])
            resolved.append({
                "di_id": d["di_id"],
                "caption": d.get("caption"),
                "page": page,
                "slide_index": chosen["slide_index"],
                "seq_on_slide": chosen["seq_on_slide"],
                "stored_path": chosen["stored_path"],
            })
        else:
            unresolved.append(d)

    return resolved, unresolved


def attach_to_topics(doc: Dict, resolved: List[Dict]) -> Dict:
    """Attach resolved figures per topic: field name = `resolved_figures`."""
    ix = {(r["di_id"], r["page"]): r for r in resolved}
    for t in (doc.get("topics") or {}).get("topics", []) or []:
        res, seen = [], set()
        for f in t.get("figures", []) or []:
            di_id = f.get("id")
            brs = f.get("boundingRegions") or []
            page = int(brs[0].get("pageNumber", 0)) if brs else 0
            m = ix.get((di_id, page))
            if not m:
                continue
            key = m["stored_path"]
            if key in seen:
                continue
            seen.add(key)
            res.append({
                "figure_id": f"{m['slide_index']}.{m['seq_on_slide']}",
                "stored_path": m["stored_path"],
                "caption": m.get("caption"),
                "page": m["page"],
                "slide_index": m["slide_index"],
                "seq_on_slide": m["seq_on_slide"],
            })
        t["resolved_figures"] = res
    return doc


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--in-json", required=True,
                    help="Path to the combined JSON (like your result_*.json)")
    ap.add_argument("--slides-per-page", type=int, default=1,
                    help="Must match how the PDF was created (e.g., 2)")
    ap.add_argument("--fig-dir", default="stored_figures")
    ap.add_argument("--out-json", default="outputs/topics_with_figs.json")
    args = ap.parse_args()

    with open(args.in_json, "r", encoding="utf-8") as f:
        doc = json.load(f)

    _, index_by_key, buckets_by_slide = build_dir_manifest(args.fig_dir)
    di_flat = flatten_and_dedupe_di(doc)
    resolved, unresolved = map_di_to_stored(
        di_flat, index_by_key, buckets_by_slide, args.slides_per_page)

    out_doc = attach_to_topics(doc, resolved)

    out_path = Path(args.out_json)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out_doc, f, ensure_ascii=False, indent=2)

    print(f"[OK] wrote {out_path}")
    if unresolved:
        print(
            f"[WARN] {len(unresolved)} DI figures could not be matched (no suitable stored image).")
