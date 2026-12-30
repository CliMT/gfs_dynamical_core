"""The release: which wheels are built, where, and for which processors."""

import os
import subprocess
from pathlib import Path

import pytest

yaml = pytest.importorskip("yaml")

REPOSITORY = Path(__file__).resolve().parent.parent
WORKFLOW = REPOSITORY / ".github" / "workflows" / "release_gfs.yml"
MAC_SCRIPT = REPOSITORY / "scripts" / "build_mac_wheels.sh"
LIBRARIES = REPOSITORY / "gfs_dynamical_core" / "_lib"

#: Every Python that gets a wheel.
PYTHON_TAGS = ["cp311", "cp312", "cp313", "cp314"]
BUILD = " ".join(tag + "-*" for tag in PYTHON_TAGS)


def jobs():
    return yaml.safe_load(WORKFLOW.read_text())["jobs"]


def test_no_release_job_needs_a_mac_runner():
    assert {job["runs-on"] for job in jobs().values()} == {"ubuntu-latest"}


def test_nothing_is_published_without_the_mac_wheels():
    release = jobs()
    assert set(release["publish-to-pypi"]["needs"]) == {
        "build_wheels", "collect_mac_wheels"}
    collect = release["collect_mac_wheels"]
    assert collect["env"]["PYTHON_TAGS"].split() == PYTHON_TAGS
    # a manual run has no release to take wheels from
    assert "github.event_name == 'release'" in collect["if"]


def test_both_platforms_build_and_test_the_same_wheels():
    linux = jobs()["build_wheels"]["env"]
    script = MAC_SCRIPT.read_text()
    check = "tests/check_installed_wheel.py"
    assert linux["CIBW_BUILD"] == BUILD
    assert 'export CIBW_BUILD="{}"'.format(BUILD) in script
    assert check in linux["CIBW_TEST_COMMAND"] and check in script
    pin = "cibuildwheel==4.4.0"
    assert pin in WORKFLOW.read_text() and pin in script


def test_wheels_are_built_for_a_fixed_processor():
    assert "GFS_ARCH_FLAGS=-march=x86-64-v3" in (
        jobs()["build_wheels"]["env"]["CIBW_ENVIRONMENT"])
    assert "GFS_ARCH_FLAGS=-mcpu=apple-m1" in MAC_SCRIPT.read_text()


def commands(folder, target, **environment):
    """The commands make would run for ``target``, without running them."""
    env = {k: v for k, v in os.environ.items() if k != "GFS_ARCH_FLAGS"}
    result = subprocess.run(
        ["make", "--dry-run", "--always-make", target, "CLIMT_ARCH=Linux"],
        cwd=LIBRARIES / folder, env={**env, **environment},
        capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    return result.stdout


@pytest.mark.parametrize("folder, target", [("", "sht_lib"), ("GFS", "python_lib")])
def test_libraries_follow_the_processor_flags(folder, target):
    assert "-march=native" in commands(folder, target)
    fixed = commands(folder, target, GFS_ARCH_FLAGS="-march=baseline")
    assert "-march=baseline" in fixed
    assert "-march=native" not in fixed


def test_shtns_does_not_choose_a_processor_itself():
    """Its configure script adds -march=native unless told that gcc refuses it."""
    text = commands("", "sht_lib")
    assert "ax_cv_check_cflags___march_native=no" in text
    assert "ax_cv_check_cflags___mtune_native=no" in text
