"""Check an installed gfs_dynamical_core: every module imports, the core steps.

The release workflow runs this on each wheel, in a fresh environment and outside
the repository. pytest does not collect it: in a development install it would
test the source tree and show nothing about a wheel.
"""

import importlib
from datetime import timedelta
from pathlib import Path

import climt
import numpy as np

import gfs_dynamical_core

SOURCE = Path(__file__).resolve().parent.parent / "gfs_dynamical_core"
installed = Path(gfs_dynamical_core.__file__).resolve().parent
assert installed != SOURCE, "this imports the source tree, not a wheel"

for path in sorted(SOURCE.rglob("*.py")):
    parts = path.relative_to(SOURCE).with_suffix("").parts
    if "_lib" not in parts and parts[-1] != "__init__":
        importlib.import_module(".".join(("gfs_dynamical_core",) + parts))

assert not (installed / "_lib").exists(), "the wheel holds the library sources"

core = gfs_dynamical_core.GFSDynamicalCore([climt.HeldSuarez()])
state = climt.get_default_state(
    [core], grid_state=climt.get_grid(nx=64, ny=32, nz=10)
)
start = state["air_temperature"].values.copy()
for _ in range(3):
    diagnostics, new_state = core(state, timedelta(minutes=20))
    state.update(diagnostics)
    state.update(new_state)

temperature = state["air_temperature"].values
assert np.isfinite(temperature).all()
assert np.isfinite(state["eastward_wind"].values).all()
assert 150.0 < temperature.min() and temperature.max() < 350.0
assert not np.array_equal(temperature, start), "the core did not step"

print(
    "gfs_dynamical_core", gfs_dynamical_core.__version__,
    "with climt", climt.__version__,
    "took 3 steps; temperature between %.2f and %.2f K"
    % (temperature.min(), temperature.max()),
)
