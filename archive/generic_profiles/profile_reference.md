# Keycap Profile Reference

This is a practical reference for OPK experiments. It combines published
profile dimensions with approximate `opk.keycap()` parameters.

Important caveats:

- Keycap profiles are not strict public standards. Dimensions vary by vendor,
  tooling, material shrinkage, and row-label convention.
- OPK can now switch the top cutter through `topConfig`. Cylindrical profiles
  such as Cherry, OEM, and DCS are still approximations, but use a cylindrical
  top cutter instead of the original OPK spherical cutter.
- `height` below means the height value to pass to OPK unless explicitly
  labelled as a source-measured value.
- 1u switch pitch is 19.05 mm. Most 1u MX keycaps have an outside base around
  18.0-18.5 mm.

## Source Dimensions

| Profile | Row type | Top shape | Published size data | Source notes |
| --- | --- | --- | --- | --- |
| DSA | Uniform | Spherical | SP drawing: 0.291 in height reference = 7.39 mm; 0 deg all rows; 1u base 0.725 in = 18.42 mm; touch area 0.500 in = 12.70 mm | Signature Plastics DSA Family PDF |
| XDA | Uniform | Spherical | Common guide values: about 9.1 mm; some vendor docs list about 9.56 mm | Das Keyboard / Angry Miao overview values |
| Cherry / GMK | Sculpted | Cylindrical | Yuzu lists row heights: R1 9.4 mm, R2 9.0 mm, R3 8.75 mm, R4 8.1 mm; row layout R1-R1-R2-R3-R4-R4 | Yuzu Cherry profile guide |
| OEM | Sculpted | Cylindrical | Common guide value: about 11.9 mm overall / representative height | Das Keyboard / Angry Miao overview values |
| SA | Sculpted | Spherical | SP drawing: row angles R1 -13 deg, R2 -7 deg, R3 0 deg, R4 7 deg, R3 0 deg; 0.462 in height reference = 11.73 mm; 1u base 18.42 mm; touch area 12.70 mm. General guides often cite SA max height around 16.5 mm. | Signature Plastics SA Family PDF plus overview guides |
| DCS | Sculpted | Cylindrical | SP drawing: row angles Function/R5 -6 deg, R1 -1 deg, R2 3 deg, R3 7 deg, R4 16 deg; 0.248 in height reference = 6.30 mm; 1u base 0.715 in = 18.16 mm; touch area about 0.470 x 0.557 in = 11.94 x 14.15 mm | Signature Plastics DCS Family PDF |
| DSS | Sculpted | Spherical | SP drawing: row angles R1 -1 deg, R2 3 deg, R3 8 deg, R4 16 deg, R3 8 deg; 0.285 in height reference = 7.24 mm; 1u base 18.42 mm; touch area 12.70 mm | Signature Plastics DSS Family PDF |
| KAT | Sculpted | Spherical | Common guide value: about 13.5 mm; Keyreative describes KAT as spherical, Cherry-like inclined distribution with optimized tilting angles | Das Keyboard / Angry Miao overview plus Bigcat KAT notes |
| KAM | Uniform | Spherical | Bigcat: KAM is derived from KAT R2; height 9.05 mm; sidewall 1.65 mm; base frame is 0.1 mm larger than DSA, with top surface increased by 0.45 mm | Bigcat KAM design notes |

## OPK Approximation Presets

Use these values as starting points for previews. They are not exact clones of
the original profiles. The matching Python values live in `profile_presets.py`
and include the required `topConfig` for each profile.

| Preset | base | top | height | angle | depth | curv | tFillet | thickness | Notes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| dsa_uniform | 18.4 | 12.7 | 7.4 | 0 | 1.0 | 1.6 | 3.6 | 1.5 | Closest to SP DSA source dimensions. |
| xda_uniform | 18.2 | 14.0 | 9.1 | 0 | 1.0 | 1.4 | 4.0 | 1.5 | Wider top than DSA. |
| kam_uniform | 18.5 | 13.15 | 9.05 | 0 | 1.1 | 1.45 | 4.0 | 1.65 | Based on Bigcat KAM notes. |
| cherry_r1 | 18.2 | 11.8 x 14.4 | 9.175 | -2 | 0.35 | 1.2 | 1.2 | 1.4 | Cylindrical Cherry approximation; generated size is about 18.2 x 18.2 x 9.4 mm. |
| cherry_r2 | 18.2 | 11.8 x 14.4 | 9.01 | 0 | 0.25 | 1.2 | 1.0 | 1.4 | Cylindrical Cherry approximation; generated size is about 18.2 x 18.2 x 9.0 mm. |
| cherry_r3 | 18.2 | 11.8 x 14.4 | 8.4 | 3 | 0.3 | 1.2 | 1.2 | 1.4 | Cylindrical Cherry approximation; generated size is about 18.2 x 18.2 x 8.75 mm. |
| cherry_r4 | 18.2 | 11.8 x 14.0 | 7.4 | 6 | 0.25 | 1.2 | 0.6 | 1.4 | Cylindrical Cherry approximation; generated size is about 18.2 x 18.2 x 8.1 mm. |
| oem_mid | 18.2 | 13.2 | 11.9 | 5 | 1.4 | 1.35 | 4.0 | 1.4 | Representative OEM-ish medium height. |
| sa_r1 | 18.4 | 12.7 | 11.7 | -13 | 2.2 | 1.7 | 5.0 | 1.5 | SP SA row-angle source, OPK height is conservative. |
| sa_r2 | 18.4 | 12.7 | 11.7 | -7 | 2.2 | 1.7 | 5.0 | 1.5 | SP SA row-angle source, OPK height is conservative. |
| sa_r3 | 18.4 | 12.7 | 11.7 | 0 | 2.2 | 1.7 | 5.0 | 1.5 | SP SA row-angle source, OPK height is conservative. |
| sa_r4 | 18.4 | 12.7 | 11.7 | 7 | 2.2 | 1.7 | 5.0 | 1.5 | SP SA row-angle source, OPK height is conservative. |
| dcs_r1 | 18.16 | 11.94 | 6.3 | -1 | 0.9 | 1.2 | 3.0 | 1.3 | DCS is cylindrical; this is a rough spherical approximation. |
| dcs_r2 | 18.16 | 11.94 | 6.3 | 3 | 0.9 | 1.2 | 3.0 | 1.3 | DCS is cylindrical; this is a rough spherical approximation. |
| dcs_r3 | 18.16 | 11.94 | 6.3 | 7 | 0.9 | 1.2 | 3.0 | 1.3 | DCS is cylindrical; this is a rough spherical approximation. |
| dcs_r4 | 18.16 | 11.94 | 6.3 | 16 | 0.9 | 1.2 | 3.0 | 1.3 | DCS is cylindrical; this is a rough spherical approximation. |
| dss_r1 | 18.4 | 12.7 | 7.25 | -1 | 1.1 | 1.5 | 3.5 | 1.5 | SP DSS row-angle source. |
| dss_r2 | 18.4 | 12.7 | 7.25 | 3 | 1.1 | 1.5 | 3.5 | 1.5 | SP DSS row-angle source. |
| dss_r3 | 18.4 | 12.7 | 7.25 | 8 | 1.1 | 1.5 | 3.5 | 1.5 | SP DSS row-angle source. |
| dss_r4 | 18.4 | 12.7 | 7.25 | 16 | 1.1 | 1.5 | 3.5 | 1.5 | SP DSS row-angle source. |
| kat_mid | 18.3 | 13.0 | 13.5 | 3 | 2.0 | 1.7 | 5.0 | 1.7 | KAT-like high spherical preset; row angles need tuning. |

## Sources

- Keycaps.info: https://www.keycaps.info/
- Signature Plastics keycap family specs: https://spkeyboards.com/blogs/product-guides/keycap-family-specs
- Signature Plastics DSA Family PDF: https://cdn.shopify.com/s/files/1/0793/6996/1750/files/DSAFamily.pdf?v=1695018374
- Signature Plastics SA Family PDF: https://cdn.shopify.com/s/files/1/0793/6996/1750/files/SAFamily.pdf?v=1695018374
- Signature Plastics DCS Family PDF: https://cdn.shopify.com/s/files/1/0793/6996/1750/files/DCSFamily.pdf?v=1695018374
- Signature Plastics DSS Family PDF: https://cdn.shopify.com/s/files/1/0793/6996/1750/files/DSS_Family_Updated.pdf?v=1695018374
- Yuzu Cherry profile guide: https://yuzukeycaps.com/guides/keycap-profiles/cherry
- Das Keyboard profile overview: https://www.daskeyboard.com/blog/types-of-keycap-profiles
- Angry Miao profile overview: https://store.angrymiao.com/blogs/insider-stories/keycap-profiles-explained
- Bigcat KAM design notes: https://www.xbigcat.com/2024/06/27/design-and-information-of-kam-profile-keycaps/
- Bigcat KAT design notes: https://www.xbigcat.com/2024/06/28/kat-profile-design-and-information-2/
