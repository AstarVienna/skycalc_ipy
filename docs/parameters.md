# Parameters
These are all parameters of a {class}`~skycalc_ipy.ui.SkyCalc` object.
See [](usage.md#changing-parameters) for how to change them.
More details can be found in the [ESO documentation](https://www.eso.org/observing/etc/doc/skycalc/helpskycalccli.html) and the publications about the [model](index.md#citation).

:::{note}
Some default values are different from those of ESO's `skycalc_cli`, which covers 300 nm to 2000 nm with a constant step of 0.1 nm.
:::

## Observatory and target

| Name | Default | Allowed values | Description |
| --- | --- | --- | --- |
| `observatory` | `"paranal"` | `"paranal"`, `"lasilla"`, `"armazones"`, `"3060m"` | Observatory. `"armazones"` and `"3060m"` give the same spectrum. |
| `airmass` | 1.0 | 1.0 to 3.0 | Airmass of the target. |

The model was developed for Paranal.
For the other sites, only the altitude is different.

:::{warning}
`"5000m"` is listed in `allowed`, but no longer supported by the ESO server.
:::

## Atmosphere

| Name | Default | Allowed values | Description |
| --- | --- | --- | --- |
| `pwv` | 3.5 | 0.05, 0.1, 0.25, 0.5, 1.0, 1.5, 2.5, 3.5, 5.0, 7.5, 10.0, 20.0 | Precipitable water vapour in mm. Other values are not possible. |
| `season` | 0 | 0 to 6 | Two-month period: 1 is December/January, 2 is February/March etc., 0 is the whole year. |
| `time` | 0 | 0 to 3 | Third of the night, 0 is the whole night. |
| `pwv_mode` | `"pwv"` | `"pwv"`, `"season"` | Currently has no effect, `pwv`, `season` and `time` are always used. |
| `msolflux` | 130.0 | at least 0 | Monthly average of the solar radio flux at 10.7 cm in sfu (1 sfu = 0.01 MJy). Affects the airglow. |

## Moon

| Name | Default | Allowed values | Description |
| --- | --- | --- | --- |
| `moon_sun_sep` | 90.0 | 0 to 360 | Angle between Sun and Moon in degrees, i.e. the phase: 0 is new moon, 180 is full moon. |
| `moon_target_sep` | 45.0 | 0 to 180 | Angle between Moon and target in degrees. |
| `moon_alt` | 45.0 | -90 to 90 | Altitude of the Moon above the horizon in degrees. |
| `moon_earth_dist` | 1.0 | 0.91 to 1.08 | Distance of the Moon relative to its mean. |

Not all combinations are possible.
If *z* is the zenith distance of the target and *z*<sub>Moon</sub> that of the Moon, `moon_target_sep` must be between |*z* - *z*<sub>Moon</sub>| and |*z* + *z*<sub>Moon</sub>|.
For example, a target in the zenith (`airmass` 1.0) requires `moon_target_sep` = 90 - `moon_alt`.
Use the {doc}`almanac <almanac>` to get matching values.

## Zodiacal light

| Name | Default | Allowed values | Description |
| --- | --- | --- | --- |
| `ecl_lon` | 135.0 | -180 to 180 | Heliocentric ecliptic longitude of the target in degrees. |
| `ecl_lat` | 90.0 | -90 to 90 | Ecliptic latitude of the target in degrees. |

## Components of the emission
Each of these can be `"Y"` or `"N"`:

| Name | Default | Description |
| --- | --- | --- |
| `incl_moon` | `"Y"` | Scattered moonlight. |
| `incl_starlight` | `"Y"` | Scattered starlight. |
| `incl_zodiacal` | `"Y"` | Zodiacal light. |
| `incl_loweratm` | `"Y"` | Molecular emission of the lower atmosphere. |
| `incl_upperatm` | `"Y"` | Emission lines of the upper atmosphere. |
| `incl_airglow` | `"Y"` | Airglow continuum. |
| `incl_therm` | `"N"` | Thermal emission of the telescope and instrument, see below. |

See [](usage.md#individual-components) for how to get them separately.

## Thermal emission of the telescope and instrument
Up to three components can be defined by their temperature and emissivity.
They are only used if `incl_therm` is `"Y"`.

| Name | Default | Allowed values | Description |
| --- | --- | --- | --- |
| `therm_t1`, `therm_t2`, `therm_t3` | 0.0 | at least 0 | Temperature in K. |
| `therm_e1`, `therm_e2`, `therm_e3` | 0.0 | 0 to 1 | Emissivity. |

## Wavelength

| Name | Default | Allowed values | Description |
| --- | --- | --- | --- |
| `wmin` | 300.0 | 300 to 30000 | Minimum wavelength in nm. |
| `wmax` | 30000.0 | 300 to 30000 | Maximum wavelength in nm, must be larger than `wmin`. |
| `wgrid_mode` | `"fixed_spectral_resolution"` | `"fixed_spectral_resolution"`, `"fixed_wavelength_step"` | Use a constant λ/Δλ (`wres`) or a constant step (`wdelta`). |
| `wres` | 1000.0 | 0 to 1000000 | λ/Δλ, where Δλ is the step between two data points. This is not the resolution of a spectrograph. |
| `wdelta` | 1 | 0 to 30000 | Step between two data points in nm. |
| `vacair` | `"vac"` | `"vac"`, `"air"` | Wavelengths in vacuum or air. |

## Line spread function
The spectrum can be convolved with a line spread function, e.g. to match the resolution of a spectrograph.

| Name | Default | Allowed values | Description |
| --- | --- | --- | --- |
| `lsf_type` | `"none"` | `"none"`, `"Gaussian"`, `"Boxcar"` | Shape of the line spread function. |
| `lsf_gauss_fwhm` | 5.0 | at least 0 | Width (FWHM) of the Gaussian in data points. |
| `lsf_boxcar_fwhm` | 5.0 | at least 0 | Width of the boxcar in data points. |

## Almanac
These are only used for the {doc}`almanac <almanac>`, and set by {meth}`~skycalc_ipy.ui.SkyCalc.get_almanac_data`.
They have no direct effect on the spectrum.

| Name | Default | Allowed values | Description |
| --- | --- | --- | --- |
| `ra` | `None` | 0 to 360 | Right ascension in degrees. |
| `dec` | `None` | -90 to 90 | Declination in degrees. |
| `date` | `None` | `"YYYY-MM-DDThh:mm:ss"` | Date and time in UT. |
| `mjd` | `None` | | Modified Julian date, alternative to `date`. |
