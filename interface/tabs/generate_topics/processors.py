from app.utils.file_handler import process_uploaded_file
from app.utils.text_cleaner import FilteringAndCleaning
from app.utils.topics_extraction import extract_topics
from app.utils.pptx_processor import PPTXProcessor
from app.core.explainer import TopicExplainer
from app.utils.map_figuers_to_topics import (
    build_dir_manifest,
    flatten_and_dedupe_di,
    map_di_to_stored,
    attach_to_topics,
)

from pathlib import Path
import json
import os

SLIDES_PER_PAGE = 1
FIG_DIR = "stored_figures"


class FileProcessor:
    """Process uploaded files and extract topics, then map stored figures to topics."""

    def __init__(self, figures_dir: str = "stored_figures", outputs_dir: str = "outputs", slides_per_page_default: int = 1):
        self.figures_dir = figures_dir
        self.outputs_dir = outputs_dir
        self.slides_per_page_default = slides_per_page_default

    def _normalize_topics_doc(self, topics_obj):
        """
        The mapper expects either:
          {"topics":{"topics":[...]}}  OR  {"topics":[...]}
        We'll wrap lists into {"topics":{"topics":[...]}} for consistency.
        """
        if isinstance(topics_obj, list):
            return {"topics": {"topics": topics_obj}}
        if isinstance(topics_obj, dict) and "topics" in topics_obj:
            # already like {"topics":[...]} or {"topics":{"topics":[...]}}
            inner = topics_obj["topics"]
            if isinstance(inner, list):
                return {"topics": {"topics": inner}}
            if isinstance(inner, dict) and "topics" in inner:
                return topics_obj  # already normalized
        # fallback: wrap anything else as empty list
        return {"topics": {"topics": []}}

    def process_file(self, file):
        print("[FileProcessor] STEP 1: process_file called with file:",
              file, flush=True)
        if not file:
            print("[FileProcessor] STEP 2: No file provided.", flush=True)
            return {"error": "No file provided"}

        filename = getattr(file, "name", str(file))
        file_type = filename.split(
            '.')[-1].lower() if '.' in filename else "unknown"
        print(
            f"[FileProcessor] STEP 3: filename={filename}, file_type={file_type}", flush=True)
        if file_type not in ("pdf", "pptx"):
            print(
                f"[FileProcessor] STEP 4: Unsupported file type: {file_type}", flush=True)
            return {"error": f"Unsupported file type: {file_type}. Please upload a PDF or PPTX."}

        try:
            PPTXProcessor(figures_dir=FIG_DIR,
                          slides_per_page=SLIDES_PER_PAGE).clean_figures_dir()
            print(
                "[FileProcessor] STEP 5: Calling process_uploaded_file...", flush=True)
            doc_info = process_uploaded_file(file.name)
            print("[FileProcessor] STEP 6: doc_info keys=",
                  list(doc_info.keys()), flush=True)

            if not doc_info.get("json_data"):
                print(
                    "[FileProcessor] STEP 7: No JSON data found in doc_info", flush=True)
                return {"error": "No JSON data generated from document."}

            # Step 3: Clean text using the actual Azure DI JSON
            print("[FileProcessor] STEP 8: Running FilteringAndCleaning...", flush=True)
            cleaner = FilteringAndCleaning(doc_info["json_data"])
            cleaned = cleaner.clean_and_save()
            print("[FileProcessor] STEP 9: Cleaned text=",
                  type(cleaned), flush=True)

            # Step 4: Extract topics
            print("[FileProcessor] STEP 10: Calling extract_topics...", flush=True)
            topics = extract_topics(cleaned)
            # explainer = TopicExplainer()

            # system_prompt = "You are a math tutor. Explain simply but clearly."
            # user_template = "Here is the topic:\n{topic}\n\nExplain it step by step."

            # html_output = explainer.explain_topic_with_ai(
            #     topics, system_prompt, user_template, save_to_file="pythagoras"
            # )

            # print(html_output)  

            print("[FileProcessor] STEP 11: topics extracted", flush=True)

            print(
                "[FileProcessor] STEP 12: Preparing for figures→topics mapping...", flush=True)

            # Where are figures stored?
            figures_dir = (
                doc_info.get("figures_dir")
                or doc_info.get("figuresDirectory")
                or self.figures_dir
            )
            # Make sure dir exists (mapping just skips if empty)
            Path(figures_dir).mkdir(parents=True, exist_ok=True)

            # slides_per_page used when creating the PDF thumbnails; default if absent
            slides_per_page = int(

                self.slides_per_page_default
            )

            # Normalize topics shape for the mapper
            combined_doc = self._normalize_topics_doc(topics)

            print(
                f"[FileProcessor] STEP 13: Scanning figures dir={figures_dir}", flush=True)
            _, index_by_key, buckets_by_slide = build_dir_manifest(figures_dir)

            print(
                "[FileProcessor] STEP 14: Flatten DI figures from topics JSON...", flush=True)
            di_flat = flatten_and_dedupe_di(combined_doc)

            print("[FileProcessor] STEP 15: map_di_to_stored()...", flush=True)
            resolved, unresolved = map_di_to_stored(
                di_flat, index_by_key, buckets_by_slide, slides_per_page
            )

            print("[FileProcessor] STEP 16: attach_to_topics()...", flush=True)
            mapped_doc = attach_to_topics(combined_doc, resolved)

            # Persist a pretty JSON for downstream (optional but handy)
            out_dir = Path(self.outputs_dir)
            out_dir.mkdir(parents=True, exist_ok=True)
            mapped_json_path = out_dir / "topics_with_figs.json"
            with open(mapped_json_path, "w", encoding="utf-8") as f:
                json.dump(mapped_doc, f, ensure_ascii=False, indent=2)
            print(
                f"[FileProcessor] STEP 17: Wrote {mapped_json_path}", flush=True)

            # Extract the normalized topics list back out for return
            topics_mapped = mapped_doc.get("topics", {}).get("topics", [])

            return {
                # raw extracted topics (pre-mapping)
                "topics": topics,
                # topics with `resolved_figures`
                "topics_mapped": topics_mapped,
                # how many DI figs couldn’t be matched
                "unresolved_count": len(unresolved),
                # saved JSON for convenience
                "mapped_json_path": str(mapped_json_path),
                # original figure index (if any)
                "figures": doc_info.get("figures", {}),
                "pdf_path": doc_info.get("pdf_path"),
                "file_type": file_type,
                "figures_dir": figures_dir,
                "slides_per_page": slides_per_page,
            }

        except Exception as e:
            print(f"[FileProcessor] STEP ERROR: Exception: {e}", flush=True)
            return {"error": str(e)}
