"""Merge style information into paragraph data."""
import json

def merge_styles(data: str) -> dict:
    """Merge style information into paragraph data.
    Args:
        input_file (str): Path to the input JSON file.
    Returns:
        dict: Merged data with styles applied to paragraphs.
    """
    paragraphs = data.get("paragraphs", [])
    styles = data.get("styles", [])

    style_map = []
    for style in styles:
        base_style = {k: v for k, v in style.items() if k not in ["spans", "confidence"]}
        for span in style.get("spans", []):
            style_map.append({
                "offset": span["offset"],
                "length": span["length"],
                "style": base_style
            })

    for para in paragraphs:
        content = para.get("content", "")
        if not content:
            continue

        applied_styles = []

        for span in para.get("spans", []):
            p_start = span.get("offset", 0)
            p_end = p_start + span.get("length", 0)

            for style in style_map:
                s_start = style["offset"]
                s_end = style["offset"] + style["length"]

                if s_start <= p_start and p_end <= s_end:
                    applied_styles.append(style["style"])

        if applied_styles:
            unique_styles = []
            for st in applied_styles:
                if st not in unique_styles:
                    unique_styles.append(st)
            para["styles"] = unique_styles

        para.pop("spans", None)

    return {"paragraphs": paragraphs}
