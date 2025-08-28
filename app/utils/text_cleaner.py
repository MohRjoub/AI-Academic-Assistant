import json
import re

class FilteringAndCleaning:
    VALID_ROLES = {"title", "sectionHeading", "paragraph"}
    def __init__(self, raw_json: dict):
        if not isinstance(raw_json, dict):
            raise ValueError("raw_json must be a dictionary.")
        if "azure_result" not in raw_json:
            raise ValueError("raw_json must contain the key 'azure_result'.")

        self.analyze_result = raw_json["azure_result"]
        self.cleaned = None

    def _clean_text(self, text: str) -> str:
        """Cleans and normalizes text by removing unwanted characters, punctuation, numbering,
    repeated words, and extra spaces, while fixing hyphenated line breaks. """
        text = re.sub(r'(\w+)-\s+(\w+)', r'\1\2', text)  # Fix hyphenated line breaks like "co-\noperate" -> "cooperate"
        text = re.sub(r'\b\d+[\.\)]?', '', text)     # Remove numbering like "1.", "2)", etc.
        text = re.sub(r'[():!·•\[\]\*"]', '', text)   # Remove parentheses, colons, exclamation marks, bullets, brackets, asterisks, quotes 
        text = re.sub(r'\b(\w+)\s+\1\b', r'\1', text, flags=re.IGNORECASE)  # Remove repeated consecutive words (case-insensitive)
        text = re.sub(r'[^\w\s.,;?!\'"-]', '', text) # Remove any character that is not a word, whitespace, or allowed punctuation
        text = re.sub(r'\s+', ' ', text).strip()  # Normalize multiple spaces to single space and strip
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
                cleaned_content = self._clean_text(raw_content)
                if cleaned_content:
                    cleaned_paragraphs.append({
                        "role": role,
                        "content": cleaned_content,
                        "spans": p.get("spans", [])
                    })

        return cleaned_paragraphs

    def _get_styles(self) -> list:
        """ Retrieves all style entries from the analysis results."""
        styles = []
        for s in self.analyze_result.get("styles", []):
            style_entry = {}
            for key, value in s.items():
                style_entry[key] = value
            styles.append(style_entry)
        return styles

    def clean_and_save(self) -> dict:
        """
        Cleans the paragraphs and styles and returns the result as a JSON object (dictionary).
        """
        self.cleaned = {
            "paragraphs": self._get_paragraphs(),
            "styles": self._get_styles()
        }
        return self.cleaned

