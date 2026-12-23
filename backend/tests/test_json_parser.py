import json

import pytest

from app.ingestion.parsers.json_parser import JSONParser


def test_json_parser_dict_and_list(tmp_path):
    dict_path = tmp_path / "cfg.json"
    dict_path.write_text(json.dumps({"service": "documind", "limits": {"max_mb": 50}}))
    parsed = JSONParser().parse(str(dict_path))
    assert len(parsed.sections) == 2
    assert parsed.sections[0].section_title == "Key: service"
    assert "max_mb" in parsed.sections[1].content

    list_path = tmp_path / "items.json"
    list_path.write_text(json.dumps([{"id": i} for i in range(12)]))
    parsed_list = JSONParser().parse(str(list_path))
    assert len(parsed_list.sections) == 2
    assert parsed_list.sections[0].section_title == "Records 1-10"
    assert parsed_list.sections[1].section_title == "Records 11-12"


def test_json_parser_invalid_raises(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text("{not json")
    with pytest.raises(json.JSONDecodeError):
        JSONParser().parse(str(bad))
