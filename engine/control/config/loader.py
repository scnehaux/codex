import json
import logging
import re
from dataclasses import dataclass
from pathlib import Path

from engine.control.framework.contracts import FrameworkContractError, load_yaml


logger = logging.getLogger(__name__)

REPOSITORY_CONFIG = "codex.yaml"
REPOSITORY_CONFIG_KIND = "scnehaux-codex-repository"
VALID_REPOSITORY_VISIBILITIES = frozenset({"public", "private", "internal"})
_LOGIN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,38}")
_REPOSITORY = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,38}/[A-Za-z0-9._-]{1,100}")
_REQUIRED_FIELDS = frozenset(
    {"contract_version", "kind", "repository", "visibility", "owner", "operators"}
)


@dataclass(frozen=True, slots=True)
class Operator:
    """A trusted GitHub account. The numeric ID stays the same when a login is renamed."""

    login: str
    id: int


@dataclass(frozen=True, slots=True)
class RepositoryConfig:
    """The identity that one repository declares in its own `codex.yaml`."""

    repository: str
    visibility: str
    owner: str
    operators: tuple[Operator, ...]
    company_packs: tuple[str, ...] = ()


def _check(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(f"{REPOSITORY_CONFIG}: {message}")


def load_repository_config(root: str | Path) -> RepositoryConfig | None:
    """
    Load `codex.yaml` from a repository root.

    <pre>Args:
        - root (str | Path): Repository root that may hold the file.

    Returns:
        RepositoryConfig | None: The declared identity, or None when the file is absent.

    Raises:
        RuntimeError: If the file is unreadable, incomplete or contradictory.
    </pre>
    """
    path = Path(root) / REPOSITORY_CONFIG
    _check(
        not path.with_suffix(".yml").exists(),
        "rename codex.yml to codex.yaml; the other name would be ignored",
    )
    if not path.exists() and not path.is_symlink():
        return None

    try:
        raw = load_yaml(path)
    except FrameworkContractError as exc:
        raise RuntimeError(f"{REPOSITORY_CONFIG}: cannot be read ({exc})") from exc

    missing = sorted(_REQUIRED_FIELDS - set(raw))
    _check(not missing, f"missing fields {missing}")
    unknown = sorted(map(str, set(raw) - _REQUIRED_FIELDS - {"company_packs"}))
    _check(not unknown, f"unknown fields {unknown}")
    _check(
        type(raw["contract_version"]) is int and raw["contract_version"] == 1,
        "contract_version must be 1",
    )
    _check(
        raw["kind"] == REPOSITORY_CONFIG_KIND, f"kind must be {REPOSITORY_CONFIG_KIND}"
    )

    repository = raw["repository"]
    _check(
        isinstance(repository, str) and _REPOSITORY.fullmatch(repository) is not None,
        "repository must be the full GitHub name, for example acme/architecture",
    )
    visibility = raw["visibility"]
    _check(
        isinstance(visibility, str) and visibility in VALID_REPOSITORY_VISIBILITIES,
        f"visibility must be one of {sorted(VALID_REPOSITORY_VISIBILITIES)}",
    )

    entries = raw["operators"]
    _check(isinstance(entries, list) and bool(entries), "operators must not be empty")
    operators: list[Operator] = []
    for entry in entries:
        _check(
            isinstance(entry, dict) and set(entry) == {"login", "id"},
            "each operator needs exactly login and id",
        )
        login, account_id = entry["login"], entry["id"]
        _check(
            isinstance(login, str) and _LOGIN.fullmatch(login) is not None,
            f"operator login {login!r} is not a GitHub login (an email is not a login)",
        )
        _check(
            type(account_id) is int and account_id > 0,
            f"operator {login} needs its numeric GitHub account id",
        )
        operators.append(Operator(login, account_id))
    logins = {operator.login.lower() for operator in operators}
    _check(len(logins) == len(operators), "operators repeats a login")
    _check(
        len({operator.id for operator in operators}) == len(operators),
        "operators repeats an account id",
    )
    owner = raw["owner"]
    _check(
        isinstance(owner, str) and owner.lower() in logins,
        "owner must be the login of one of the operators",
    )

    packs = raw.get("company_packs", [])
    _check(
        isinstance(packs, list) and all(isinstance(item, str) for item in packs),
        "company_packs must be a list of paths",
    )
    return RepositoryConfig(
        repository=repository,
        visibility=visibility,
        owner=owner,
        operators=tuple(operators),
        company_packs=tuple(packs),
    )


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
