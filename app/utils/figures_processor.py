"""Utility functions for processing document figures and associating them with paragraphs."""
from typing import List, Dict, Any

def find_overlapping_figures(paragraph: Dict, figures: List[Dict]) -> List[Dict]:
    """
    Find figures that overlap with the paragraph's text span.
    """
    para_start = paragraph['start']
    para_end = paragraph['end']

    overlapping_figures = []

    for figure in figures:
        fig_start = figure['spans'][0]['offset']
        fig_end = fig_start + figure['spans'][0]['length']

        if (fig_start < para_end and fig_end > para_start):
            overlapping_figures.append(figure)

    return overlapping_figures


def process_document(doc_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Process the document to add full figure objects to paragraphs.
    """
    paragraphs = doc_data['topics']
    figures = doc_data['figures']

    processed_paragraphs = []

    for paragraph in paragraphs:
        processed_para = paragraph.copy()

        overlapping_figures = find_overlapping_figures(paragraph, figures)
        processed_para['figures'] = overlapping_figures if overlapping_figures else []

        processed_paragraphs.append(processed_para)

    processed_doc = {
        'topics': processed_paragraphs,
        'formulas': doc_data.get('formulas', [])
    }

    return processed_doc
