# A clean brass control

For bare 70% copper, 30% zinc brass, the calculated normal-incidence reflectance is **(0.910, 0.778, 0.423) in linear sRGB**. Use these values directly for the clean conductor in a linear sRGB shader at full metalness. For an sRGB texture with automatic decoding, the equivalent 8-bit values are (245, 228, 174).

This estimate describes a smooth, uncoated interface viewed head-on in air. The alloy of the historical hardware is unknown. A photograph also includes the reflected room, surface roughness, deposits, exposure and display rendering. Matching a pixel of that photograph to the control would conflate those effects.

## Independent calculation

1. Linearly interpolate the refractive index `n` and extinction coefficient `k` separately from [M. R. Querry’s 1985 optical constants for Cu70Zn30](https://raw.githubusercontent.com/polyanskiy/refractiveindex.info-database/master/database/data/other/alloys/Cu-Zn/nk/Querry-Cu70Zn30.yml). Use 1 nm steps from 360 to 830 nm inclusive.
2. At each wavelength use the [conductor Fresnel equations](https://pbr-book.org/4ed/Reflection_Models/Specular_Reflection_and_Transmission) at normal incidence with air index 1. Both polarizations give `R = ((n − 1)² + k²) / ((n + 1)² + k²)`.
3. Sum `R × D65 × (x̄, ȳ, z̄)` using the [CIE D65 spectral distribution](https://cie.co.at/datatable/cie-standard-illuminant-d65) and [CIE 1931 2° observer](https://cie.co.at/datatable/cie-1931-colour-matching-functions-2-degree-observer). Divide all components by the sum of `D65 × ȳ`. This yields XYZ (0.729770, 0.780544, 0.512164).
4. The [D65 XYZ to linear sRGB matrix](https://www.w3.org/TR/css-color-4/#color-conversion-code) gives (0.909797, 0.778233, 0.422727). A perfect reflector returns (1.000162, 0.999976, 0.999759). Dividing componentwise by that check leaves the three-decimal brass estimate unchanged.

Run `node .work/reflectance/calculate.cjs` from the studio directory to repeat this offline. The script checks the published CIE file checksums and the saved Querry table before integrating. The two CIE source files are [CIE_xyz_1931_2deg.csv](https://files.cie.co.at/Publications-datasets/CIE_xyz_1931_2deg.csv) and [CIE_std_illum_D65.csv](https://files.cie.co.at/Publications-datasets/CIE_std_illum_D65.csv).
