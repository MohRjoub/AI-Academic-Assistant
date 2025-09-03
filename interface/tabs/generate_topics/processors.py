# interface/tabs/generate_topics/processors.py
from interface.tabs.generate_topics.models import CourseMaterial, Topic
from app.utils.file_handler import process_uploaded_file
from app.utils.text_cleaner import FilteringAndCleaning
from app.utils.topics_extraction import extract_topics


class FileProcessor:
    """Process uploaded files and extract topics."""

    def __init__(self):
        pass

    def process_file(self, file):
        print("[FileProcessor] STEP 1: process_file called with file:", file, flush=True)
        if not file:
            print("[FileProcessor] STEP 2: No file provided.", flush=True)
            return {"error": "No file provided"}

        filename = getattr(file, "name", str(file))
        file_type = filename.split('.')[-1].lower() if '.' in filename else "unknown"
        print(f"[FileProcessor] STEP 3: filename={filename}, file_type={file_type}", flush=True)
        if file_type not in ("pdf", "pptx"):
            print(f"[FileProcessor] STEP 4: Unsupported file type: {file_type}", flush=True)
            return {"error": f"Unsupported file type: {file_type}. Please upload a PDF or PPTX."}

        try:
            print("[FileProcessor] STEP 5: Calling process_uploaded_file...", flush=True)
            doc_info = process_uploaded_file(file.name)
            print("[FileProcessor] STEP 6: doc_info keys=", doc_info.keys(), flush=True)

            if not doc_info.get("json_data"):
                print("[FileProcessor] STEP 7: No JSON data found in doc_info", flush=True)
                return {"error": "No JSON data generated from document."}

            # Step 3: Clean text using the actual Azure DI JSON
            print("[FileProcessor] STEP 8: Running FilteringAndCleaning...", flush=True)
            cleaner = FilteringAndCleaning(doc_info["json_data"])
            cleaned = cleaner.clean_and_save()
            print("[FileProcessor] STEP 9: Cleaned text=", cleaned, flush=True)

            # Step 4: Extract topics
            print("[FileProcessor] STEP 10: Calling extract_topics...", flush=True)
            topics = extract_topics(cleaned)
            print("[FileProcessor] STEP 11: topics=", topics, flush=True)

            return {
                "topics": topics,
                "figures": doc_info.get("figures", {}),
                "pdf_path": doc_info.get("pdf_path"),
                "file_type": file_type
            }

        except Exception as e:
            print(f"[FileProcessor] STEP ERROR: Exception: {e}", flush=True)
            return {"error": str(e)}
