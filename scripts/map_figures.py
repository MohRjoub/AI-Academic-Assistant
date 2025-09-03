"""
Map DI 'figures' to stored slide images (slide_<n>_fig_<m>.*),
optionally enrich topics.json, and (with --ui) preview figures per topic in Gradio.

Examples:
  python -m scripts.map_figures --fig-dir stored_figures --di outputs/di_figures.json --ui
  python -m scripts.map_figures --fig-dir stored_figures --di outputs/di_figures.json \
      --topics-in "outputs/extracted_topics 3.json" --topics-out outputs/topics_with_figs.json --ui
"""

from __future__ import annotations

import argparse
import json
import os
import glob
from typing import Tuple, Dict, List

from app.utils.fig_map import (
    build_dir_manifest,
    normalize_di_figures,
    map_di_to_stored,           # supports page_offset in your utils
    attach_figures_to_topics,
)

try:
    import gradio as gr
except Exception:
    gr = None


def run_mapping(
    fig_dir: str,
    di_path: str,
    topics_in: str | None,
    topics_out: str | None,
    outputs_dir: str = "outputs",
    page_offset: int = 0,
) -> Tuple[List[Dict], List[Dict]]:
    """Perform mapping and write debug artifacts."""
    # 1) Build manifest from stored images
    _, idx = build_dir_manifest(fig_dir)

    # 2) Read DI figures
    if not os.path.exists(di_path):
        raise FileNotFoundError(f"DI file not found: {di_path}")
    with open(di_path, "r", encoding="utf-8") as f:
        di = json.load(f)

    di_figs = normalize_di_figures(di)
    resolved, unresolved = map_di_to_stored(
        di_figs, idx, page_offset=page_offset)

    # 3) Save debug outputs
    os.makedirs(outputs_dir, exist_ok=True)
    with open(os.path.join(outputs_dir, "figures_resolved.json"), "w", encoding="utf-8") as f:
        json.dump(resolved, f, indent=2, ensure_ascii=False)
    with open(os.path.join(outputs_dir, "figures_unresolved.json"), "w", encoding="utf-8") as f:
        json.dump(unresolved, f, indent=2, ensure_ascii=False)

    # 4) Optionally enrich topics.json
    if topics_in and topics_out and os.path.exists(topics_in):
        with open(topics_in, "r", encoding="utf-8") as f:
            topics = json.load(f)
        topics = attach_figures_to_topics(topics, resolved)
        with open(topics_out, "w", encoding="utf-8") as f:
            json.dump(topics, f, indent=2, ensure_ascii=False)
        print(f"✓ Wrote {topics_out}")

    print(f"✓ Resolved: {len(resolved)} | Unresolved: {len(unresolved)}")
    return resolved, unresolved


def launch_ui(topics_json_path: str, fig_dir: str = "stored_figures", outputs_dir: str = "outputs") -> None:
    if gr is None:
        print("Gradio not installed. Skip --ui or `pip install gradio`.")
        return

    def _load_json(path):
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        return None

    def _fallback_topics() -> Dict:
        # Prefer last run's resolved mappings
        res = _load_json(os.path.join(
            outputs_dir, "figures_resolved.json")) or []
        if res:
            return {
                "topics": [{
                    "title": "Resolved Figures",
                    "resolved_figures": [{
                        "stored_path": r.get("stored_path"),
                        "caption": r.get("caption") or r.get("di_id") or r.get("figure_id"),
                        "figure_id": r.get("figure_id"),
                    } for r in res if r.get("stored_path")]
                }]
            }
        # otherwise just show everything in the folder
        imgs = sorted(glob.glob(os.path.join(fig_dir, "*.*")))
        return {
            "topics": [{
                "title": "All Images",
                "resolved_figures": [{
                    "stored_path": os.path.abspath(p).replace("\\", "/"),
                    "caption": os.path.basename(p)
                } for p in imgs]
            }]
        }

    def load_topics():
        data = _load_json(topics_json_path)
        # Fallback if no topics OR topics have no existing image paths
        if not data or not data.get("topics"):
            return _fallback_topics()
        has_imgs = any(
            any(os.path.exists(f.get("stored_path", ""))
                for f in t.get("resolved_figures", []))
            for t in data["topics"]
        )
        return data if has_imgs else _fallback_topics()

    def list_topics() -> list[str]:
        data = load_topics()
        # label = title or first words of content, else "Topic i"
        return [
            (t.get("title") or t.get("content") or f"Topic {i+1}")
            for i, t in enumerate(data.get("topics", []))
        ]

    def items_for_topic(label: str):
        import re
        data = load_topics()
        topics = data.get("topics", [])
        labels = [
            (t.get("title") or t.get("content") or f"Topic {i+1}")
            for i, t in enumerate(topics)
        ]
        # find index by label (or fallback to parsing "Topic N")
        try:
            idx = labels.index(label)
        except ValueError:
            m = re.search(r'(\d+)', label or "")
            idx = int(m.group(1)) - 1 if m else None
        if idx is None or not (0 <= idx < len(topics)):
            return []

        topic = topics[idx]
        items = []
        for fig in topic.get("resolved_figures", []):
            p = fig.get("stored_path")
            if not p:
                continue
            # normalize & verify path
            p = os.path.abspath(p).replace("\\", "/")
            if os.path.exists(p):
                cap = fig.get("caption") or fig.get("figure_id")
                items.append((p, cap))
        return items

    # --- UI ---
    with gr.Blocks(title="Topic Figures Preview") as demo:
        gr.Markdown("### Topic Figures Preview")

        topics = list_topics()
        default_topic = topics[0] if topics else None

        dd = gr.Dropdown(
            choices=topics,
            value=default_topic,              # <— auto-select first topic
            label="Topic",
            interactive=True
        )

        gal = gr.Gallery(
            value=items_for_topic(default_topic) if default_topic else [
            ],  # <— pre-load gallery
            label="Figures",
            columns=3,
            height=420
        )

        refresh = gr.Button("Refresh topics")

        # When user changes topic, update gallery
        dd.change(items_for_topic, inputs=dd, outputs=gal)

        # Refresh choices and keep current selection's gallery in sync
        def refresh_all(current):
            return gr.update(choices=list_topics()), items_for_topic(current)
        refresh.click(refresh_all, inputs=dd, outputs=[dd, gal])

    demo.launch()


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Map DI figures to stored slide images.")
    p.add_argument("--fig-dir", default="stored_figures",
                   help="Folder of saved images.")
    p.add_argument("--di", required=True,
                   help="Path to DI figures JSON (must contain top-level 'figures').")
    p.add_argument("--topics-in", default=None,
                   help="Input topics JSON (optional).")
    p.add_argument("--topics-out", default=None,
                   help="Enriched topics JSON output (optional).")
    p.add_argument("--outputs-dir", default="outputs",
                   help="Folder for debug outputs.")
    p.add_argument("--page-offset", type=int, default=0,
                   help="Adjust DI page numbers when matching (cover pages etc.).")
    p.add_argument("--ui", action="store_true",
                   help="Launch Gradio preview after mapping.")
    return p.parse_args()


def main() -> None:
    args = parse_args()
    run_mapping(
        fig_dir=args.fig_dir,
        di_path=args.di,
        topics_in=args.topics_in,
        topics_out=args.topics_out,
        outputs_dir=args.outputs_dir,
        page_offset=args.page_offset,
    )
    if args.ui:
        # If topics_out isn't provided, viewer falls back to resolved/all images
        viewer_src = args.topics_out or os.path.join(
            args.outputs_dir, "topics_with_figs.json")
        launch_ui(viewer_src, fig_dir=args.fig_dir,
                  outputs_dir=args.outputs_dir)


if __name__ == "__main__":
    main()
