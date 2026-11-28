import os
from pathlib import Path

_QUOTES = ("'", '"')


def _load_env_file(path: Path) -> None:
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return

    for raw_line in lines:
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        if key.startswith("export "):
            key = key[len("export ") :].strip()

        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in _QUOTES:
            value = value[1:-1]

        if key and key not in os.environ:
            os.environ[key] = value


def _env_file_candidates() -> list[Path]:
    config_path = Path(__file__).resolve()
    backend_dir = config_path.parents[1]
    project_root = config_path.parents[2]

    candidates = []
    explicit = os.getenv("ENV_FILE")
    if explicit:
        candidates.append(Path(explicit))

    candidates.extend(
        [
            backend_dir / ".env",
            project_root / ".env",
            Path.cwd() / ".env",
        ]
    )
    return candidates


for _candidate in _env_file_candidates():
    if _candidate.is_file():
        _load_env_file(_candidate)
        break

DOCS_USERNAME = os.getenv("DOCS_USERNAME", "")
DOCS_PASSWORD = os.getenv("DOCS_PASSWORD", "")


def docs_protection_enabled() -> bool:
    return bool(DOCS_USERNAME and DOCS_PASSWORD)
