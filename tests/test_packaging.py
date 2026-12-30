"""A normal install must contain every module of the package.

An editable install imports from the source tree, so it cannot show that a
module is left out of the wheel: v0.3.8's wheels held only ``__init__``,
``component`` and the compiled extension, and could not be imported.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parent.parent
PACKAGE = REPOSITORY / "gfs_dynamical_core"

# Reads setup.py and pyproject.toml as a build does, but builds nothing. It runs
# in its own process because setup.py changes the environment (CC, FC, CFLAGS).
LIST_PACKAGED_FILES = """
import json, os, sys
from distutils.core import run_setup

distribution = run_setup("setup.py", stop_after="config")
distribution.get_command_obj("egg_info").egg_base = sys.argv[1]
build_py = distribution.get_command_obj("build_py")
build_py.ensure_finalized()
modules = [path for _, _, path in build_py.find_all_modules()]
data = [
    os.path.join(folder, name)
    for _, folder, _, names in build_py.data_files
    for name in names
]
print(json.dumps({"modules": modules, "data": data}))
"""


def packaged_files(tmp_path):
    result = subprocess.run(
        [sys.executable, "-W", "ignore", "-c",
         "import setuptools\n" + LIST_PACKAGED_FILES, str(tmp_path)],
        cwd=REPOSITORY,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    listed = json.loads(result.stdout.splitlines()[-1])
    return {
        kind: {Path(os.path.normpath(path)).as_posix() for path in paths}
        for kind, paths in listed.items()
    }


def test_every_module_is_packaged(tmp_path):
    on_disk = {
        path.relative_to(REPOSITORY).as_posix()
        for path in PACKAGE.rglob("*.py")
        if "_lib" not in path.relative_to(PACKAGE).parts
    }
    assert "gfs_dynamical_core/jax/stepper.py" in on_disk
    assert packaged_files(tmp_path)["modules"] == on_disk


def test_library_sources_are_not_packaged(tmp_path):
    """``_lib`` holds the Fortran sources, the OpenBLAS, FFTW and SHTns archives
    and the static libraries: all linked into the extension, none needed later."""
    files = packaged_files(tmp_path)
    assert not [
        path
        for path in files["modules"] | files["data"]
        if path.startswith("gfs_dynamical_core/_lib/")
    ]
