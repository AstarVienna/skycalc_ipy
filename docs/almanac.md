---
file_format: mystnb
kernelspec:
  name: python3
---

# Conditions at a specific date
Many {doc}`parameters <parameters>` depend on when and where you observe, for example the airmass and the position of the Moon.
ESO's SkyCalc Almanac calculates them for a given target and time.

```{code-cell} ipython3
:tags: [remove-cell]

# Avoid failed docs builds if the server is slow
from skycalc_ipy.core import ESOQueryBase
ESOQueryBase.REQUEST_TIMEOUT = 60
```

## Getting the conditions
Use {meth}`~skycalc_ipy.ui.SkyCalc.get_almanac_data` with the coordinates in degrees, and the date and time in UT:

```{code-cell} ipython3
from skycalc_ipy import SkyCalc

skycalc = SkyCalc()
conditions = skycalc.get_almanac_data(
    ra=83.8221, dec=-5.3911, date="2017-12-04T04:00:00")
conditions
```

This uses the `observatory` set in `skycalc`.
To use another one, pass it as `observatory="lasilla"`.
Instead of `date`, you can also pass the modified Julian date as `mjd`.

:::{tip}
With `astropy`, you can use the name of the target and other time formats:

```python
from astropy.coordinates import SkyCoord
from astropy.time import Time

target = SkyCoord.from_name("M42")
time = Time("2017-12-04 04:00")
skycalc.get_almanac_data(
    ra=target.ra.deg, dec=target.dec.deg, mjd=time.mjd)
```
:::

## Using them for a spectrum
By default, the airmass, Moon etc. in `skycalc` are not changed, so you can check the result first.
To use it, pass it to {meth}`~skycalc_ipy.ui.SkyCalc.update`:

```{code-cell} ipython3
skycalc.update(conditions)
skycalc["airmass"]
```

Or do both in one step with `update_values=True`.
For example, to compare the sky at the position of the Orion Nebula around full moon and new moon:

```{code-cell} ipython3
import matplotlib.pyplot as plt

skycalc = SkyCalc()
skycalc.update({"wmin": 300, "wmax": 1000})

fig, ax = plt.subplots(layout="constrained")
dates = {"full moon": "2017-12-04T04:00:00", "new moon": "2017-12-18T04:00:00"}
for label, date in dates.items():
    skycalc.get_almanac_data(
        ra=83.8221, dec=-5.3911, date=date, update_values=True)
    tbl = skycalc.get_sky_spectrum()
    ax.plot(tbl["lam"], tbl["flux"], lw=1, label=label)
ax.set(xlabel="wavelength [nm]", yscale="log",
       ylabel=f"emission [{tbl['flux'].unit:unicode}]")
ax.legend();
```

The Almanac does not provide any information about the weather, so set `pwv` yourself if you know it.

## Missing or invalid values
The Almanac returns -1 for values that are not available.
These are not valid for a spectrum, so {meth}`~skycalc_ipy.ui.SkyCalc.get_sky_spectrum` raises a `ValueError` if you use them:

`airmass`
: The target is below the horizon.
  Choose a different time.
  This is also necessary if the airmass is above 3, which is not supported by the model.

`msolflux`
: The solar flux is only available for some dates, in December 2026 this was from about October 2004 to March 2025.
  For all other dates, set it yourself:

  ```python
  skycalc["msolflux"] = 130  # default value
  ```
