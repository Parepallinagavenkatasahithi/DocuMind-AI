from app.rag.prompt_builder import build_grounded_prompt


def test_build_grounded_prompt():
    chunks = [
        {"document_title": "Doc A", "page_number": 2, "section_title": "Sec 1", "content": "Sample content text"}
    ]
    prompt = build_grounded_prompt("What is in Sec 1?", chunks)

    assert "Doc A" in prompt
    assert "Page: 2" in prompt
    assert "Sample content text" in prompt
    assert "USER QUESTION:" in prompt
