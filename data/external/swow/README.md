# Small World of Words (SWOW): download manually

SWOW data are licensed CC BY-NC-ND 3.0 and are not included in this repository. Request/download them from https://smallworldofwords.org/en/project/research and place the two zip files here, without unzipping:

| File | Version | SHA-256 |
| --- | --- | --- |
| `SWOW-EN18.zip` | SWOW-EN18 v1.0 (files dated 20180827) | `69ee1f4f19c657bb2f6e1bc27abd2becbcd01d83d1fdade94a0455b4e66eb093` |
| `SWOW-RP22.zip` | SWOW-RP22 v1.0 (Rioplatense Spanish; files dated 20220426) | `f78e18a46253f73eaf7b144a5c5d20f15fab798c62fded06ff759132d2e6211f` |

`analysis/redes/swow.py` checks the SHA-256 and reads the zips directly. There is no published SWOW norm for Peninsular Spanish; the Rioplatense one is used and the dialect difference is discussed in the article.

References: De Deyne, S., Navarro, D. J., Perfors, A., Brysbaert, M., & Storms, G. (2019). The "Small World of Words" English word association norms for over 12,000 cue words. *Behavior Research Methods, 51*, 987–1006. https://doi.org/10.3758/s13428-018-1115-7 · Cabana, Á., Zugarramurdi, C., Valle-Lisboa, J. C., & De Deyne, S. (2024). The "Small World of Words" free association norms for Rioplatense Spanish. *Behavior Research Methods*. https://doi.org/10.3758/s13428-023-02070-z
