import os
import shutil
import subprocess
from pathlib import Path

SCRIPT = Path(__file__).parent.parent / "scripts" / "vps_bootstrap"


def test_requires_admin_ssh_cidr_before_touching_the_machine(tmp_path: Path) -> None:
  calls = tmp_path / "calls"
  for name in ("sudo", "apt", "ufw"):
    stub = tmp_path / name
    stub.write_text(f'#!/bin/sh\necho {name} >>"{calls}"\nexit 1\n')
    stub.chmod(0o755)

  env = {"PATH": f"{tmp_path}{os.pathsep}{os.environ['PATH']}"}
  bash = shutil.which("bash")
  assert bash
  result = subprocess.run(  # noqa: S603
    [bash, str(SCRIPT)], env=env, capture_output=True, text=True, check=False
  )

  assert result.returncode != 0
  assert "ADMIN_SSH_CIDR" in result.stderr
  assert not calls.exists()
