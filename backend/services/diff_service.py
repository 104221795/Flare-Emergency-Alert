from difflib import SequenceMatcher


def split_blocks(text: str):
    return [
        block.strip()
        for block in text.split("\n\n")
        if block.strip()
    ]


def build_diff(template_text: str, draft_text: str):
    template_blocks = split_blocks(template_text)
    draft_blocks = split_blocks(draft_text)

    matcher = SequenceMatcher(
        None,
        template_blocks,
        draft_blocks
    )

    template_segments = []
    draft_segments = []

    added = 0
    removed = 0

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            for block in template_blocks[i1:i2]:
                template_segments.append({
                    "text": block,
                    "changed": False
                })
            for block in draft_blocks[j1:j2]:
                draft_segments.append({
                    "text": block,
                    "changed": False
                })

        else:
            for block in template_blocks[i1:i2]:
                removed += len(block.split())
                template_segments.append({
                    "text": block,
                    "changed": True
                })

            for block in draft_blocks[j1:j2]:
                added += len(block.split())
                draft_segments.append({
                    "text": block,
                    "changed": True
                })

    drift = added + removed

    if drift <= 20:
        risk = "low"
    elif drift <= 60:
        risk = "moderate"
    else:
        risk = "high"

    return {
        "risk": risk,
        "added_count": added,
        "removed_count": removed,
        "template_segments": template_segments,
        "draft_segments": draft_segments,
    }