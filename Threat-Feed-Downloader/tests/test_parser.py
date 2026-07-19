from src.parser import detect_format, parse


def test_detects_and_parses_text():
    data = b"# comment\n1.1.1.1\nexample.org\n"
    assert detect_format(data) == "txt"
    assert parse(data, "txt") == ["1.1.1.1", "example.org"]


def test_parses_json():
    assert parse(b'{"iocs": [{"url": "https://example.org"}]}', "json") == ["https://example.org"]
