# skycalc_ipy

[![Build Status](https://github.com/AstarVienna/skycalc_ipy/actions/workflows/tests.yml/badge.svg)](https://github.com/AstarVienna/skycalc_ipy/actions/workflows/tests.yml)
[![Poetry](https://img.shields.io/endpoint?url=https://python-poetry.org/badge/v0.json)](https://python-poetry.org/)
![dev version](https://img.shields.io/badge/dynamic/toml?url=https%3A%2F%2Fraw.githubusercontent.com%2FAstarVienna%2Fskycalc_ipy%2Fmain%2Fpyproject.toml&query=%24.project.version&label=dev%20version&color=teal)
![Server Status](https://img.shields.io/website?url=https%3A%2F%2Fetimecalret-002.eso.org%2Fobserving%2Fetc%2F&label=ESO%20ETC%20server)
![GitHub Release Date](https://img.shields.io/github/release-date/AstarVienna/skycalc_ipy)

[![Documentation Status](https://readthedocs.org/projects/skycalc-ipy/badge/?version=latest)](https://skycalc-ipy.readthedocs.io/en/latest)
[![codecov](https://codecov.io/gh/AstarVienna/skycalc_ipy/graph/badge.svg)](https://codecov.io/gh/AstarVienna/skycalc_ipy)
[![PyPI - Version](https://img.shields.io/pypi/v/skycalc-ipy)](https://pypi.org/project/skycalc-ipy/)
![PyPI - Python Version](https://img.shields.io/pypi/pyversions/skycalc-ipy)

[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](https://www.gnu.org/licenses/gpl-3.0)
[![Citation](https://img.shields.io/badge/ascl-2109.007-blue.svg?colorB=262255)](https://ascl.net/2109.007)

Get model spectra of the atmospheric transmission and sky emission from [ESO's SkyCalc](https://www.eso.org/observing/etc/bin/gen/form?INS.MODE=swspectr+INS.NAME=SKYCALC) directly into Python.

This package provides the functionality of ESO's [`skycalc_cli`](https://www.eso.org/observing/etc/doc/skycalc/helpskycalccli.html), but can be used from within an IPython session, Jupyter notebook or script.

## Installation
```bash
pip install skycalc-ipy
```

## Basic usage
```python
from skycalc_ipy import SkyCalc

skycalc = SkyCalc()
skycalc["airmass"] = 1.2
tbl = skycalc.get_sky_spectrum()
```

Documentation can be found at [Read the Docs](https://skycalc-ipy.readthedocs.io/en/latest/).

## Building the docs
To build the documentation locally, install the required dependencies using [Poetry](https://python-poetry.org/) and run Sphinx from the root folder of the repository:

```bash
poetry install --with docs --all-extras
poetry run sphinx-build -M html docs docs/_build
```

Then open `docs/_build/html/index.html` in a browser.
The examples in the docs are executed during the build, which requires access to the ESO server.
