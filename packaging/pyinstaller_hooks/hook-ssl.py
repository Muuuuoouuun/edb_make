"""Collect certificate-policy data required by the build interpreter's ssl module."""

import ssl
from pathlib import Path


policy_file = Path(ssl.__file__).with_name("codex-rejected-cas.pem")
datas = [(str(policy_file), ".")] if policy_file.is_file() else []
