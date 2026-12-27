# Changelog
The changes since version 0.1.4 are listed in the [releases on GitHub](https://github.com/AstarVienna/skycalc_ipy/releases).

## Version 0.1.3
* Changed the default values of `wmax` to 30000 nm, `wgrid_mode` to `"fixed_spectral_resolution"` and `wres` to 1000.
  This covers the full available wavelength range with a logarithmic sampling.
* The returned FITS file is no longer saved to disk, but stored in the `last_skycalc_response` attribute.

## Version 0.1.2
* Support PyYAML 6.0 and above.
  Versions 0.1.0 and 0.1.1 only work with PyYAML 5.4 and below.
