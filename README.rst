==================
gfs-dynamical-core
==================

**gfs-dynamical-core** is home to the GFS dynamical core, which was previously a part of
CliMT_.

Installation
-------------

Python versions supported - 3.11 to 3.14

Install version 0.3.9 or newer. If ``pip index versions gfs-dynamical-core`` lists it, use::

    pip install gfs-dynamical-core

This also installs climt. There are wheels for Linux (x86_64) and for macOS 15 or newer on
Apple silicon. They are not optimised for your processor, so they may be slightly slower.

If 0.3.9 is not listed yet, install the current source, which needs gcc and gfortran and takes
some minutes to build::

    pip install git+https://github.com/CliMT/gfs_dynamical_core

Do not install v0.3.1 to v0.3.8 this way: their packages lack modules and cannot be imported.
Version 0.1.23 on the package index is for Python 3.8 to 3.10 and an old climt (0.17.12).

To optimise the package for your system architecture, build it from source. See the documentation_
for instructions.

.. _Cookiecutter: https://github.com/audreyr/cookiecutter
.. _`audreyr/cookiecutter-pypackage`: https://github.com/audreyr/cookiecutter-pypackage
.. _sympl: https://github.com/mcgibbon/sympl
.. _Pint: https://pint.readthedocs.io
.. _xarray: http://xarray.pydata.org
.. _documentation: https://gfs-dynamical-core.readthedocs.io
.. _CliMT: https://github.com/CliMT/climt