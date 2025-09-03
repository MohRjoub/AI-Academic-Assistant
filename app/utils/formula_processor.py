"""Utility functions for processing document formulas and substituting them in text."""
import re
from typing import List, Dict, Any

def find_overlapping_formulas(paragraph: Dict, formulas: List[Dict]) -> List[Dict]:
    """
    Find formulas that overlap with the paragraph's text span.
    """
    para_start = paragraph['spans'][0]['offset']
    para_end = para_start + paragraph['spans'][0]['length']

    overlapping_formulas = []

    for formula in formulas:
        formula_start = formula['span']['offset']
        formula_end = formula_start + formula['span']['length']

        if (formula_start < para_end and formula_end > para_start):
            overlapping_formulas.append(formula)
    return overlapping_formulas

def substitute_formula_placeholders(content: str, formulas: List[Dict],
                                    paragraph_offset: int) -> str:
    """
    Replace 'formula' placeholders in paragraph content with actual LaTeX formulas.
    """
    result = content

    para_formulas = []
    for formula in formulas:
        formula_pos = formula['span']['offset'] - paragraph_offset
        if 0 <= formula_pos <= len(content):
            para_formulas.append((formula_pos, formula))

    para_formulas.sort(key=lambda x: x[0])

    formula_count = 0
    pattern = r'\bformula\b'

    def replace_formula(match):
        nonlocal formula_count
        if formula_count < len(para_formulas):
            latex = para_formulas[formula_count][1]['value']
            formula_count += 1
            return f"${latex}$"
        return match.group(0)

    result = re.sub(pattern, replace_formula, result)

    return result

def process_document(doc_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Process the document to substitute formulas and add formula attributes.
    """
    paragraphs = doc_data['paragraphs']
    formulas = doc_data['formulas']
    figures = doc_data.get('figures', [])

    processed_paragraphs = []

    for paragraph in paragraphs:
        processed_para = paragraph.copy()

        overlapping_formulas = find_overlapping_formulas(paragraph, formulas)

        if overlapping_formulas:
            processed_para['formulas'] = []
            for formula in overlapping_formulas:
                formula_info = {
                    'kind': formula['kind'],
                    'value': formula['value'],
                    'confidence': formula['confidence'],
                    'page_number': formula['page_number'],
                    'relative_position': formula['span']['offset'] - paragraph['spans'][0]['offset']
                }
                processed_para['formulas'].append(formula_info)
        else:
            processed_para['formulas'] = []

        if paragraph['role'] in ['paragraph', 'sectionHeading']:
            paragraph_offset = paragraph['spans'][0]['offset']
            processed_para['content'] = substitute_formula_placeholders(
                paragraph['content'],
                overlapping_formulas,
                paragraph_offset
            )

        processed_paragraphs.append(processed_para)

    processed_doc = {
        'paragraphs': processed_paragraphs,
        'figures': figures
    }

    return processed_doc
