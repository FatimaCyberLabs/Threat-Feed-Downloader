from src.normalizer import deduplicate, normalize


def test_classifies_supported_iocs():
    assert normalize("8.8.8.8", "test").ioc_type == "ipv4"
    assert normalize("example.org", "test").ioc_type == "domain"
    assert normalize("https://example.org", "test").ioc_type == "url"
    assert normalize("a" * 64, "test").ioc_type == "sha256"


def test_invalid_value_is_discarded():
    assert normalize("not a valid ioc", "test") is None


def test_deduplication():
    values = [normalize("1.1.1.1", "one"), normalize("1.1.1.1", "two")]
    unique, removed = deduplicate([item for item in values if item])
    assert len(unique) == 1
    assert removed == 1
