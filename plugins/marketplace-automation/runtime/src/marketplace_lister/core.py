from __future__ import annotations

import hashlib
import json
import os
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(os.environ.get("MARKETPLACE_ROOT", Path(__file__).resolve().parents[2])).resolve()
WORK = ROOT / "work"
OUTPUTS = ROOT / "outputs"


class ToolFailure(Exception):
    def __init__(self, code: str, message: str):
        self.code, self.message = code, message
        super().__init__(message)


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def slug(value: str) -> str:
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,79}", value):
        raise ToolFailure("invalid_product_id", "Use 1–80 lowercase letters, digits, hyphens or underscores.")
    if value.split('.')[0].upper() in {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1,10)), *(f"LPT{i}" for i in range(1,10))}:
        raise ToolFailure("invalid_product_id", "This name is reserved by Windows.")
    return value


def product_dir(product_id: str) -> Path:
    path = WORK / "products" / slug(product_id)
    path.mkdir(parents=True, exist_ok=True)
    return path


def digest(path: Path) -> str:
    with path.open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def read_json(path: Path, default=None):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + "." + uuid.uuid4().hex + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(path)


def result_error(exc: Exception) -> dict:
    if isinstance(exc, ToolFailure):
        return {"ok": False, "error": {"code": exc.code, "message": exc.message}}
    # Do not leak URLs containing auth data, browser state, or environment secrets.
    return {"ok": False, "error": {"code": "operation_failed", "message": f"{type(exc).__name__}: operation failed. Check inputs and session status."}}

