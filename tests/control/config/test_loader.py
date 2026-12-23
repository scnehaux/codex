import pytest
import yaml
from unittest.mock import patch, mock_open
from engine.control.config.loader import (
    Operator,
    load_json_schema_file,
    load_repository_config,
)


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


CONFIG = {
    "contract_version": 1,
    "kind": "scnehaux-codex-repository",
    "repository": "acme/architecture",
    "visibility": "private",
    "owner": "Alice",
    "operators": [{"login": "alice", "id": 1001}, {"login": "bob", "id": 1002}],
}


def _config(root, **changes):
    value = {k: v for k, v in {**CONFIG, **changes}.items() if v is not None}
    (root / "codex.yaml").write_text(yaml.safe_dump(value), encoding="utf-8")


def test_repository_config_is_optional(tmp_path):
    assert load_repository_config(tmp_path) is None


def test_repository_config_declares_the_repository_identity(tmp_path):
    _config(tmp_path)
    config = load_repository_config(tmp_path)
    assert (config.repository, config.visibility) == ("acme/architecture", "private")
    assert config.owner == "Alice"
    assert config.operators == (Operator("alice", 1001), Operator("bob", 1002))
    assert config.company_packs == ()

    _config(tmp_path, company_packs=["governance/company-packs/acme.yaml"])
    assert load_repository_config(tmp_path).company_packs == (
        "governance/company-packs/acme.yaml",
    )


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"owner": None}, r"missing fields \['owner'\]"),
        ({"email": "a@example.com"}, r"unknown fields \['email'\]"),
        ({"contract_version": True}, "contract_version must be 1"),
        ({"contract_version": 2}, "contract_version must be 1"),
        ({"kind": "other"}, "kind must be"),
        ({"repository": "architecture"}, "full GitHub name"),
        ({"visibility": "secret"}, "visibility must be one of"),
        ({"visibility": ["public"]}, "visibility must be one of"),
        ({"operators": []}, "must not be empty"),
        ({"operators": ["alice"]}, "exactly login and id"),
        ({"operators": [{"login": "alice"}]}, "exactly login and id"),
        (
            {"operators": [{"login": "alice@example.com", "id": 1}]},
            "not a GitHub login",
        ),
        ({"operators": [{"login": "alice", "id": "1001"}]}, "numeric GitHub account"),
        ({"operators": [{"login": "alice", "id": True}]}, "numeric GitHub account"),
        ({"operators": [{"login": "alice", "id": 0}]}, "numeric GitHub account"),
        (
            {"operators": [{"login": "alice", "id": 1}, {"login": "ALICE", "id": 2}]},
            "repeats a login",
        ),
        (
            {"operators": [{"login": "alice", "id": 1}, {"login": "bob", "id": 1}]},
            "repeats an account id",
        ),
        ({"owner": "carol"}, "owner must be the login of one of the operators"),
        ({"company_packs": "acme.yaml"}, "must be a list of paths"),
    ],
)
def test_repository_config_rejects_a_wrong_identity(tmp_path, changes, message):
    _config(tmp_path, **changes)
    with pytest.raises(RuntimeError, match=message):
        load_repository_config(tmp_path)


@pytest.mark.parametrize("text", ["", "- list\n", "kind: [\n", "kind: a\nkind: b\n"])
def test_repository_config_rejects_unreadable_yaml(tmp_path, text):
    (tmp_path / "codex.yaml").write_text(text, encoding="utf-8")
    with pytest.raises(RuntimeError, match="codex.yaml: cannot be read"):
        load_repository_config(tmp_path)


def test_repository_config_does_not_ignore_the_other_extension(tmp_path):
    (tmp_path / "codex.yml").write_text("kind: a\n", encoding="utf-8")
    with pytest.raises(RuntimeError, match="rename codex.yml"):
        load_repository_config(tmp_path)
