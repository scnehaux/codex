import json
import logging


logger = logging.getLogger(__name__)


def load_json_schema_file(schema_path: str) -> dict:
    """
    Loads and parses a JSON schema file for the validation engine.
    Enforces a hard crash (exit code 1) if the mandatory schema file is missing.

    <pre>Args:
        - schema_path (str): File path to the JSON schema.

    Returns:
        dict: Parsed JSON schema.

    Raises:
        FileNotFoundError: If the schema file is not found.
    </pre>
    """
    try:
        with open(schema_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        raise FileNotFoundError(f"Schema file '{schema_path}' not found.")
    except json.JSONDecodeError as e:
        raise ValueError(f"Schema file '{schema_path}' contains invalid JSON: {e}")
