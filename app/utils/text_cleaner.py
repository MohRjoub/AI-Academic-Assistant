import json
import re


class FilteringAndCleaning:
    VALID_ROLES = {"title", "sectionHeading", "paragraph", "formulaBlock"}

    def __init__(self, raw_json: dict):
        if not isinstance(raw_json, dict):
            raise ValueError("raw_json must be a dictionary.")
        if "azure_result" not in raw_json:
            raise ValueError("raw_json must contain the key 'azure_result'.")

        self.analyze_result = raw_json["azure_result"]
        self.cleaned = None

    def clean_text(self, text: str) -> str:
        """Cleans and normalizes text by removing unwanted characters, punctuation, numbering,
    repeated words, and extra spaces, while fixing hyphenated line breaks. """
        text = re.sub(r'(\w+)-\s+(\w+)', r'\1\2',
                      text)  # Fix hyphenated line breaks like "co-\noperate" -> "cooperate"
        # Remove numbering like "1.", "2)", etc.
        text = re.sub(r'\b\d+[\.\)]?', '', text)
        # Remove parentheses, exclamation marks, bullets, brackets, asterisks, quotes
        text = re.sub(r'[()!·•\[\]\*"]', '', text)
        # Remove repeated consecutive words (case-insensitive)
        text = re.sub(r'\b(\w+)\s+\1\b', r'\1', text, flags=re.IGNORECASE)
        # Remove any character that is not a word, whitespace, or allowed punctuation
        text = re.sub(r'[^\w\s.,;?!\'"-]', '', text)
        # Normalize multiple spaces to single space and strip
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    def _get_paragraphs(self) -> list:
        """ Extracts and cleans paragraphs from the analysis results, keeping only those with valid roles.
            Each paragraph is cleaned using _clean_text and includes its role and spans."""

        cleaned_paragraphs = []

        for p in self.analyze_result.get("paragraphs", []):
            raw_content = p.get("content", "").strip()
            if not raw_content:
                continue

            role = p.get("role") or "paragraph"

            if role in self.VALID_ROLES:
                cleaned_content = self.clean_text(raw_content)
                if cleaned_content:
                    cleaned_paragraphs.append({
                        "role": role,
                        "content": cleaned_content,
                        "spans": p.get("spans", [])
                    })

        return cleaned_paragraphs

    def _get_formulas(self) -> list:
        formulas = []
        for page in self.analyze_result.get("pages", []):
            for f in page.get("formulas", []):
                formula_entry = {k: v for k, v in f.items() if k != "polygon"}
                formula_entry["page_number"] = page.get("pageNumber")
                formulas.append(formula_entry)
        return formulas

    def _get_figures(self) -> list:
        """Extract figures"""
        figures = []
        for fig in self.analyze_result.get("figures", []):
            figure_entry = dict(fig)

            if "boundingRegions" in figure_entry:
                cleaned_regions = []
                for region in figure_entry["boundingRegions"]:
                    region_entry = {k: v for k, v in region.items()}
                    cleaned_regions.append(region_entry)
                figure_entry["boundingRegions"] = cleaned_regions

            # Handle caption if it exists
            if "caption" in figure_entry:
                caption = dict(figure_entry["caption"])

                if "boundingRegions" in caption:
                    cleaned_caption_regions = []
                    for region in caption["boundingRegions"]:
                        region_entry = {k: v for k, v in region.items()}
                        cleaned_caption_regions.append(region_entry)
                    caption["boundingRegions"] = cleaned_caption_regions

                figure_entry["caption"] = caption

            figures.append(figure_entry)
        return figures

    def clean_and_save(self) -> dict:
        """
        Cleans the paragraphs and styles and returns the result as a JSON object (dictionary).
        """
        self.cleaned = {
            "paragraphs": self._get_paragraphs(),
            "formulas": self._get_formulas(),
            "figures": self._get_figures()
        }
        with open("cleaned_topics_karmel.json", "w", encoding="utf-8") as f:
            json.dump(self.cleaned, f, indent=2, ensure_ascii=False)
        return self.cleaned

    def clean_topics(self, topics: dict) -> dict:
        """
        Cleans the topics structure by cleaning the 'content' and 'paragraph' fields of each topic.

        Args:
            topics (dict): The topics structure to be cleaned.

        Returns:
            dict: The cleaned topics structure.
        """
        if not isinstance(topics, dict) or "topics" not in topics:
            raise ValueError(
                "topics must be a dictionary containing the key 'topics'.")

        for topic in topics.get("topics", []):
            if isinstance(topic.get("content"), str):
                topic["content"] = self.clean_text(topic["content"])
            if isinstance(topic.get("paragraph"), str):
                topic["paragraph"] = self.clean_text(topic["paragraph"])

        return topics
