---
file_format: mystnb
kernelspec:
  name: python3
---

# Using SkyCalc-iPy

```{code-cell} ipython3
:tags: [remove-cell]

# Avoid failed docs builds if the server is slow
from skycalc_ipy.core import ESOQueryBase
ESOQueryBase.REQUEST_TIMEOUT = 60
```

## Getting a spectrum
A {class}`~skycalc_ipy.ui.SkyCalc` object contains all parameters of the model, initially with their default values.
The spectrum for these parameters is returned by {meth}`~skycalc_ipy.ui.SkyCalc.get_sky_spectrum`:

```{code-cell} ipython3
from skycalc_ipy import SkyCalc

skycalc = SkyCalc()
tbl = skycalc.get_sky_spectrum()
tbl[:5]
```

`lam`
: Wavelength in nm, in vacuum by default.

`trans`
: Transmission of the atmosphere, from 0 to 1.

`flux`
: Emission of the sky in photons s<sup>-1</sup> m<sup>-2</sup> µm<sup>-1</sup> arcsec<sup>-2</sup>.

## Changing parameters
Parameters are accessed by their name:

```{code-cell} ipython3
skycalc["airmass"] = 1.5
skycalc["airmass"]
```

To set several parameters at once, use {meth}`~skycalc_ipy.ui.SkyCalc.update`:

```{code-cell} ipython3
skycalc.update({"airmass": 1.2, "observatory": "lasilla"})
```

All parameters are listed in {doc}`parameters`.
The same information is also available in Python:

```{code-cell} ipython3
skycalc.print_comments("airmass", "observatory", "wgrid_mode")
```

Without any names, `print_comments()` prints all parameters.
These attributes contain further details:

`keys`
: List of all parameter names.

`values`
: Current values.

`defaults`
: Default values.

`allowed`
: Allowed values, either as a list of choices, a range or a lower limit.

`comments`
: Short descriptions.

All except `keys` are dictionaries, for example:

```{code-cell} ipython3
skycalc.defaults["airmass"], skycalc.allowed["airmass"]
```

To go back to the default values, create a new {class}`~skycalc_ipy.ui.SkyCalc` object.

## Wavelength range and sampling
By default, the spectrum covers the full range from 300 nm to 30 µm with a sampling of λ/Δλ = 1000.
For a higher sampling, limit the wavelength range, otherwise the request may take too long (see [](troubleshooting.md#request-timed-out)):

```{code-cell} ipython3
skycalc = SkyCalc()
skycalc.update({"wmin": 2100, "wmax": 2200, "wres": 20000})
len(skycalc.get_sky_spectrum())
```

To use a constant step in nm instead, set `wgrid_mode` to `"fixed_wavelength_step"` and `wdelta` to the step size.

## Example: precipitable water vapour
The amount of water vapour in the atmosphere (`pwv`, in mm) determines the transmission between the near-infrared bands:

```{code-cell} ipython3
import matplotlib.pyplot as plt

skycalc = SkyCalc()
skycalc.update({"wmin": 1000, "wmax": 2500, "wres": 500})

fig, ax = plt.subplots(layout="constrained")
for pwv in (1.0, 2.5, 10.0):
    skycalc["pwv"] = pwv
    tbl = skycalc.get_sky_spectrum()
    ax.plot(tbl["lam"], tbl["trans"], lw=1, label=f"{pwv} mm")
ax.set(xlabel="wavelength [nm]", ylabel="transmission", ylim=(0, 1))
ax.legend(title="PWV", loc="lower right");
```

## Output formats
The `return_type` defines the format of the returned spectrum:

`"table"` (default)
: An {class}`astropy.table.Table` with the columns `lam`, `trans` and `flux`.

`"table-extended"`
: The same with all 18 columns, see [](#individual-components).

`"array"`
: A tuple `(wavelength, transmission, flux)`.
  The transmission is a {class}`numpy.ndarray`, the others are {class}`astropy.units.Quantity`.

`"synphot"`
: A tuple `(transmission, flux)` of {class}`synphot.spectrum.SpectralElement` and {class}`synphot.spectrum.SourceSpectrum`.
  This requires the [optional dependencies](index.md#installation).

`"fits"`
: An {class}`astropy.io.fits.HDUList` with all columns in the first extension, and the parameters in the primary header.

For example:

```{code-cell} ipython3
wave, trans, flux = skycalc.get_sky_spectrum(return_type="array")
flux[:3]
```

:::{note}
`synphot` does not support surface brightness.
The returned `flux` is that of an area of 1 arcsec<sup>2</sup>, so multiply it by the area you need.
:::

## Individual components
The table returned with `return_type="table-extended"` also contains the contributions to the emission and transmission.
The sum of all `flux_*` columns is `flux`, and the product of all `trans_*` columns is `trans`.

| Column | Contents |
| --- | --- |
| `flux_sml` | scattered moonlight |
| `flux_ssl` | scattered starlight |
| `flux_zl` | zodiacal light |
| `flux_tme` | molecular emission of the lower atmosphere |
| `flux_ael` | emission lines of the upper atmosphere (airglow) |
| `flux_arc` | airglow continuum |
| `flux_tie` | thermal emission of the telescope and instrument, but always 0 (see below) |
| `trans_ma` | molecular absorption |
| `trans_o3` | ozone absorption in the ultraviolet and optical |
| `trans_rs` | Rayleigh scattering |
| `trans_ms` | Mie scattering |
| `dflux1`, `dflux2` | uncertainty of `flux` (-1σ and +1σ) |
| `dtrans1`, `dtrans2` | uncertainty of `trans` (-1σ and +1σ) |

:::{note}
If `incl_therm` is `"Y"`, the server only adds the thermal emission of the telescope and instrument to `flux`, but not to `flux_tie`.
To get this component, subtract all other `flux_*` columns from `flux`.
:::

```{code-cell} ipython3
labels = {
    "flux_ael": "airglow lines",
    "flux_arc": "airglow continuum",
    "flux_tme": "lower atmosphere",
    "flux_sml": "moonlight",
    "flux_ssl": "starlight",
    "flux_zl": "zodiacal light",
}
colors = ["lightgray", "tab:green", "tab:red", "tab:blue", "tab:orange", "tab:purple"]
tbl = SkyCalc().get_sky_spectrum(return_type="table-extended")

fig, ax = plt.subplots(figsize=(7, 5), layout="constrained")
for (column, label), color in zip(labels.items(), colors):
    ax.plot(tbl["lam"], tbl[column], lw=1, color=color, label=label)
ax.set(xlabel="wavelength [nm]", yscale="log",
       ylabel=f"emission [{tbl['flux'].unit:unicode}]",
       xlim=(300, 2500), ylim=(1e-1, 1e7))
ax.legend(ncols=2);
```

## Saving to a file
To save the original FITS file from the ESO server, pass a file name:

```python
skycalc.get_sky_spectrum(filename="my_sky.fits")
```

:::{warning}
Existing files are not overwritten.
There is no exception in this case, only a [log message](troubleshooting.md#show-log-messages).
:::

The original file of the last request is also available as {class}`astropy.io.fits.HDUList` in the `last_skycalc_response` attribute, and all of its columns in `table`.

## Where the data is stored
All responses of the server are stored in `~/.astar/skycalc_ipy`.
If the same parameters are requested again, the stored file is used, which is much faster and works without an internet connection.
If the `scopesim_data` package is installed, its files are used as well.

To use a different folder, set the environment variable `SKYCALC_IPY_CACHE_DIR`.
To get a new response from the server, delete the files in this folder.
