import pytest
from unittest.mock import patch, mock_open
from engine.control.config.loader import load_json_schema_file


def test_load_json_schema_file_success():
    """
    Validates that a valid JSON schema file is successfully parsed.
    Mocks the file system read operation to return a predefined JSON structure.
    """
    mock_json = '{"type": "object", "properties": {"id": {"type": "string"}}}'
    with patch("builtins.open", mock_open(read_data=mock_json)):
        result = load_json_schema_file("fake_schema.json")

    assert result == {"type": "object", "properties": {"id": {"type": "string"}}}


@patch("engine.control.config.loader.logger.critical")
def test_load_json_schema_file_not_found(mock_logger_critical):
    """
    Validates the behavior when a schema file is missing.
    Ensures that a FileNotFoundError is properly raised.
    """
    with patch("builtins.open", side_effect=FileNotFoundError):
        with pytest.raises(FileNotFoundError):
            load_json_schema_file("missing_schema.json")


def test_load_json_schema_file_invalid_json(tmp_path):
    import pytest
    from engine.control.config.loader import load_json_schema_file

    bad = tmp_path / "bad.json"
    bad.write_text("{not-json", encoding="utf-8")
    with pytest.raises(ValueError, match="invalid JSON"):
        load_json_schema_file(str(bad))
