# CGF stage-1 card, part B: structure at HEAD (provisional kind prototype)

Outcome-free. Kinds from the PROVISIONAL classifier in `tools/cgf_card_strata.py` (gitgalaxy#11136 is the real instrument). Edges: `fcall_data`, kind=call, cross-file, confident steps (`tools/laws_net.py:34`). A stratum = a callee function with >= 2 confident cross-file callers whose sites are all one kind; it is **informative** for a contrast when its callers hold both kinds.

## Join and kinds

| repo | lang | unit files | conf. cross-file edges | join rate (edges) | static | object | chained | inherited | test-file share of joined sites | merge share | bot merges |
|---|---|---|---|---|---|---|---|---|---|---|---|
| dev-commons-lang | java | 264 | 9054 | 0.973 | 58.4% | 23.6% | 4.4% | 13.7% | 97.7% | 0.021 | 0 |
| kafka | java | 3616 | 169896 | 0.91 | 15.0% | 69.3% | 10.5% | 5.2% | 80.2% | 0.0 | 0 |
| selenium | java | 994 | 24325 | 0.643 | 34.9% | 53.8% | 7.3% | 4.0% | 64.4% | 0.0 | 0 |
| alphafold_2018 | python | 391 | 1258 | 0.79 | 82.0% | 13.9% | 0.1% | 4.1% | 26.5% | 0.0 | 0 |
| dev-sphinx | python | 246 | 4979 | 0.901 | 41.6% | 38.1% | 0.6% | 19.6% | 53.8% | 0.03 | 0 |
| scikit-learn | python | 269 | 17566 | 0.932 | 86.6% | 5.3% | 1.5% | 6.6% | 81.2% | 0.0 | 0 |
| cypress | typescript | 1955 | 4317 | 0.574 | 58.3% | 38.0% | 1.4% | 2.3% | 5.9% | 0.016 | 0 |
| dev-effect | typescript | 1018 | 5714 | 0.771 | 95.2% | 4.1% | 0.5% | 0.3% | 16.3% | 0.003 | 0 |
| vscode | typescript | 5287 | 70896 | 0.753 | 52.3% | 35.0% | 0.9% | 11.7% | 10.6% | 0.16 | 0 |
| jellyfin | csharp | 1788 | 2482 | 0.996 | 34.7% | 53.2% | 1.1% | 11.0% | 21.6% | 0.342 | 0 |
| roslyn | csharp | 11022 | 147877 | 0.99 | 53.5% | 34.1% | 1.1% | 11.3% | 74.3% | 0.498 | 177 |
| dev-ripgrep | rust | 84 | 2109 | 0.898 | 41.0% | 36.7% | 22.0% | 0.3% | 1.4% | 0.0 | 0 |
| rust | rust | 6106 | 154220 | 0.911 | 35.2% | 47.2% | 10.4% | 7.1% | 16.1% | 1.0 | 10415 |
| zellij | rust | 293 | 9080 | 0.9 | 48.3% | 47.5% | 3.9% | 0.3% | 5.5% | 0.001 | 0 |
| cakephp | php | 711 | 2790 | 0.998 | 21.6% | 38.1% | 8.5% | 31.8% | 0.2% | 0.679 | 0 |
| yii2 | php | 527 | 6135 | 1.0 | 42.2% | 13.8% | 5.7% | 38.3% | 76.1% | 0.062 | 0 |

## Informative strata per contrast

| repo | lang | strata (>= 2 single-kind callers) | object vs static | chained vs object | inherited vs object | object callers in a descendant class | mixed-kind pairs |
|---|---|---|---|---|---|---|---|
| dev-commons-lang | java | 171 | 4 (2.3%) | 1 (0.6%) | 1 (0.6%) | 3 | 13 of 900 |
| kafka | java | 4926 | 20 (0.4%) | 486 (9.9%) | 123 (2.5%) | 351 | 397 of 34912 |
| selenium | java | 661 | 3 (0.5%) | 61 (9.2%) | 16 (2.4%) | 69 | 64 of 5367 |
| alphafold_2018 | python | 140 | 2 (1.4%) | 1 (0.7%) | 0 (0.0%) | 4 | 3 of 761 |
| dev-sphinx | python | 266 | 4 (1.5%) | 3 (1.1%) | 7 (2.6%) | 0 | 4 of 2311 |
| scikit-learn | python | 306 | 2 (0.7%) | 4 (1.3%) | 11 (3.6%) | 10 | 65 of 3784 |
| cypress | typescript | 387 | 35 (9.0%) | 13 (3.4%) | 4 (1.0%) | 0 | 16 of 2384 |
| dev-effect | typescript | 448 | 8 (1.8%) | 0 (0.0%) | 3 (0.7%) | 1 | 39 of 4083 |
| vscode | typescript | 4406 | 61 (1.4%) | 90 (2.0%) | 141 (3.2%) | 172 | 604 of 48783 |
| jellyfin | csharp | 337 | 7 (2.1%) | 2 (0.6%) | 24 (7.1%) | 13 | 18 of 1936 |
| roslyn | csharp | 5535 | 520 (9.4%) | 190 (3.4%) | 226 (4.1%) | 443 | 487 of 54502 |
| dev-ripgrep | rust | 239 | 0 (0.0%) | 31 (13.0%) | 0 (0.0%) | 0 | 16 of 1855 |
| rust | rust | 10739 | 373 (3.5%) | 1340 (12.5%) | 808 (7.5%) | 0 | 2431 of 120630 |
| zellij | rust | 743 | 3 (0.4%) | 31 (4.2%) | 6 (0.8%) | 0 | 41 of 7697 |
| cakephp | php | 387 | 9 (2.3%) | 42 (10.9%) | 24 (6.2%) | 26 | 33 of 2780 |
| yii2 | php | 255 | 7 (2.7%) | 6 (2.4%) | 8 (3.1%) | 18 | 11 of 1980 |

## Fresh candidates pooled per language

| lang | strata | object vs static | chained vs object | inherited vs object |
|---|---|---|---|---|
| java | 5587 | 23 (0.4%) | 547 (9.8%) | 139 (2.5%) |
| python | 446 | 4 (0.9%) | 5 (1.1%) | 11 (2.5%) |
| typescript | 4793 | 96 (2.0%) | 103 (2.1%) | 145 (3.0%) |
| csharp | 5872 | 527 (9.0%) | 192 (3.3%) | 250 (4.3%) |
| rust | 11482 | 376 (3.3%) | 1371 (11.9%) | 814 (7.1%) |
| php | 642 | 16 (2.5%) | 48 (7.5%) | 32 (5.0%) |

## Resolution step by kind (single-kind function pairs, all part-B repos)

| step | static | object | chained | inherited |
|---|---|---|---|---|
| class | 2628 | 26 | 1 | 21217 |
| file | 0 | 0 | 0 | 0 |
| import | 55519 | 36481 | 10497 | 1509 |
| qualified | 59998 | 425 | 7 | 0 |
| typed | 961 | 85432 | 6093 | 0 |
| unique | 144 | 6 | 0 | 4 |

## Same directory and descent by kind (single-kind function pairs, all part-B repos)

| kind | same directory | other directory | descendant | not descendant |
|---|---|---|---|---|
| static | 21258 | 97992 | 174 | 119076 |
| object | 25696 | 96674 | 1110 | 121260 |
| chained | 2835 | 13763 | 53 | 16545 |
| inherited | 9634 | 13096 | 13575 | 9155 |
