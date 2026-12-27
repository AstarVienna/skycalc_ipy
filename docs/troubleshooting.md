# If a query fails

## Show log messages
The reason for a failed query is often only given in a log message, which is not visible by default.
To show these messages, run this first:

```python
import logging

logging.basicConfig()
```

Then repeat the query.

## Object contains invalid parameters
This `ValueError` means that a parameter is outside its allowed range, so nothing was sent to the server.
The log message says which one:

```
WARNING:astar.skycalc_ipy.ui:The following entries are invalid:
WARNING:astar.skycalc_ipy.ui:'airmass' : 9.0 : airmass in range [1.0, 3.0]
```

You can also check the parameters without a query, using {meth}`~skycalc_ipy.ui.SkyCalc.validate_params`.
If you used the almanac, see [](almanac.md#missing-or-invalid-values).

## Format could not be identified
This `IORegistryError` means that the ESO server did not accept the parameters, even though each of them is in its allowed range.
The log message contains the answer of the server, for example:

```
ERROR:astar.skycalc_ipy.core:Parameter validation error: invalid input:  pwv = 4.0   violates restrictions:  float grid [-1.0, 0.05, 0.1, 0.25, 0.5, 1.0, 1.5, 2.5, 3.5, 5.0, 7.5, 10.0, 20.0, 30.0]
```

Common reasons are:

* `pwv` is not one of the [possible values](parameters.md#atmosphere).
* The position of the Moon does not match the airmass, see [](parameters.md#moon).
* `wmin` is larger than `wmax`.
* `observatory` is `"5000m"`, which is no longer supported.

## Request timed out
The server must respond within 60 seconds, which is normally enough even for large spectra.
If it takes longer, the server may be overloaded, so try again later.
You can also request fewer data points, i.e. a smaller wavelength range or a lower sampling, or increase the limit before the query:

```python
from skycalc_ipy.core import ESOQueryBase

ESOQueryBase.REQUEST_TIMEOUT = (5, 300)  # seconds to connect, and to wait for a response
```

## Server not available
If there are other connection errors, check if [SkyCalc's website](https://www.eso.org/observing/etc/bin/gen/form?INS.MODE=swspectr+INS.NAME=SKYCALC) works.
If it does, make sure that you use the latest version of SkyCalc-iPy, because ESO sometimes changes the address of the server:

```bash
pip install --upgrade skycalc-ipy
```

If this doesn't help, please [open an issue on GitHub](https://github.com/AstarVienna/skycalc_ipy/issues).
