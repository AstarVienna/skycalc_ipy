---
file_format: mystnb
kernelspec:
  name: python3
---

```{image} _static/logos/logo_skycalc_ipy_t.png
:align: center
:alt: SkyCalc-iPy logo
:width: 500 px
```

# SkyCalc-iPy
SkyCalc-iPy ("SkyCalc for interactive Python") gets model spectra of the night sky from [ESO's SkyCalc](https://www.eso.org/observing/etc/bin/gen/form?INS.MODE=swspectr+INS.NAME=SKYCALC) directly into Python.
For given observing conditions, it returns the **transmission** of the atmosphere and the **emission** of the sky between 0.3 µm and 30 µm:

```{code-cell} ipython3
:tags: [remove-cell]

# Avoid failed docs builds if the server is slow
from skycalc_ipy.core import ESOQueryBase
ESOQueryBase.REQUEST_TIMEOUT = 60
```

```{code-cell} ipython3
:tags: [remove-input]

import matplotlib.pyplot as plt
from skycalc_ipy import SkyCalc

tbl = SkyCalc().get_sky_spectrum()
wave = tbl["lam"] / 1000  # nm -> µm

fig, axes = plt.subplots(2, 1, figsize=(7, 6), sharex=True, layout="constrained")
axes[0].plot(wave, tbl["trans"], color="tab:blue", lw=0.7)
axes[0].set(ylabel="transmission", ylim=(0, 1))
axes[1].plot(wave, tbl["flux"], color="maroon", lw=0.7)
axes[1].set(xlabel="wavelength [µm]", xscale="log", yscale="log", xlim=(0.3, 30),
            ylabel="emission\n[ph s$^{-1}$ m$^{-2}$ µm$^{-1}$ arcsec$^{-2}$]")
ticks = [0.3, 0.5, 1, 2, 5, 10, 20, 30]
axes[1].set_xticks(ticks, labels=ticks)
axes[1].minorticks_off()
```

:::{tip}
Do you want to simulate observations with a telescope and instrument?
Have a look at our package [ScopeSim](https://scopesim.readthedocs.io/en/latest/), which uses SkyCalc-iPy for the atmosphere.
:::

## Getting started
### Installation
Recommended way to install the package is to simply use `pip`:

```bash
pip install skycalc-ipy
```

To get spectra as [`synphot`](https://synphot.readthedocs.io/) objects, install the optional `syn` dependencies as well:

```bash
pip install "skycalc-ipy[syn]"
```

### Basic usage
Create a {class}`~skycalc_ipy.ui.SkyCalc` object, change any parameters, and get the spectrum from the ESO server:

```{code-cell} ipython3
from skycalc_ipy import SkyCalc

skycalc = SkyCalc()
skycalc["airmass"] = 1.2
skycalc["wmin"] = 1000  # nm
skycalc["wmax"] = 2500  # nm

tbl = skycalc.get_sky_spectrum()
tbl[:5]
```

This requires an internet connection, unless the same spectrum was requested before (see [](usage.md#where-the-data-is-stored)).

See {doc}`usage` for the available output formats, {doc}`parameters` for everything that can be changed, and {doc}`almanac` for how to get the conditions at a specific date and time.

## Contents

```{toctree}
:maxdepth: 2

usage.md
parameters.md
almanac.md
troubleshooting.md
changelog.md
```

## Citation
SkyCalc-iPy only provides access to the model, which was developed at the University of Innsbruck for ESO.
If you use the spectra in your work, please cite the publications about the model:

* [Noll et al. (2012), A&A 543, A92](https://doi.org/10.1051/0004-6361/201219040)
* [Jones et al. (2013), A&A 560, A91](https://doi.org/10.1051/0004-6361/201322433)

To cite SkyCalc-iPy itself, use its entry in the [Astrophysics Source Code Library](https://ascl.net/2109.007).

## Contact
If you find any bugs or have suggestions for improvements, please [open an issue on GitHub](https://github.com/AstarVienna/skycalc_ipy/issues).
Pull requests are welcome too.

SkyCalc-iPy was originally written by [Kieran Leschinski](https://github.com/astronomyk), based on ESO's [`skycalc_cli`](https://www.eso.org/observing/etc/doc/skycalc/helpskycalccli.html), and is maintained by the [A* Vienna software team](https://astarvienna.github.io/).

## API reference

```{eval-rst}
.. autosummary::
   :toctree: _autosummary
   :template: custom-module-template.rst
   :recursive:
   :caption: Package Contents

   skycalc_ipy.ui
   skycalc_ipy.core
```
