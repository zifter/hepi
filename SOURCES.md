# Sources

Articles and books are in [LITERATURE.md](LITERATURE.md). This page is about data, code and models.

What the data is, who made it, what you may do with it, and how much you must download. A credit here does not mean that the authors know or support this project.

**You need only tier 1 to start.** `python src/fetch.py` downloads it and nothing else. `python src/fetch.py --list` shows everything. This repository holds no copies of any dataset. The one thing taken over is [a list of known joins](known-joins/README.md): numbers of pieces, the kind of link and the address of the record, in one folder for each licence.

| Tier | Download | Needed for | Command |
| --- | --- | --- | --- |
| 1 **start** | 74 MB | all text work: T1 to T10, K1 to K3, most open questions | `fetch.py` |
| 2 **text** | about 2.4 GB | more texts (G1, I1), Hittite tablets (T13, K6, T14), and checking whether a pair is already known: P1, T11, T12 | `fetch.py text` |
| 3 **photos** | about 14 GB | reading signs from photos: R1 to R8 | `fetch.py photos` |
| 4 **3d** | 0.04 to 35 GB per item, more than 340 GB in all | wedges, relief, breaks: H6, H7, C4, S2, S3 | `fetch.py 3d --only ...` or `--parts ...` |

Checked on 2026-12-25 unless marked otherwise. **Licences below are our reading, not legal advice.** If a source says something else, the source is right.

## Tier 1: start

### eBL text snapshot, 2023

- Y. Cobanoglu, *Transliterated Fragments of the Electronic Babylonian Literature Project (eBL)*, [Zenodo 10018951](https://zenodo.org/records/10018951). Paper: Y. Cobanoglu, J. Laasonen, F. Simonjetz, I. Khait, S. Cohen, Z. Földi, A. Hätinen, A. Heinrich, T. Mitto, G. Rozzi, L. Sáenz, E. Jiménez, *Transliterated Cuneiform Tablets of the Electronic Babylonian Library Platform*, JOHD 2024, [doi:10.5334/johd.148](https://doi.org/10.5334/johd.148).
- `fragments.json`, 73,854,507 bytes, md5 `71538e2d86c8ba6d47f499892bb3e5d3`. 23,288 fragments with text and scholars' remarks.
- **Licence: the two sources disagree.** The Zenodo record says CC BY 4.0. The paper says CC BY-NC-SA 4.0 for the same file. We follow the stricter one: credit the authors, no commercial use, same licence for derived data.
- **The field `joins` is empty for all 23,288 pieces.** It does not mean that no join is known. Joins are named only in the remarks.
- Known joins and copies are extracted from the remarks by [labels.py](src/labels.py). These lists, with their halves for tests, stay on your computer. The joins named in the remarks, numbers only, are in [known-joins/ebl-2023/](known-joins/README.md) under CC BY-NC-SA 4.0.

### Newer eBL signs and joins: not available from us yet

Two later collections were used for R1, T5 to T12 and P2: the signs of 40,259 fragments (6.5 MB) and the joins shown on the eBL site for about 3,700 records. They come from the site itself, whose editions are CC BY-NC-SA 4.0 according to [a third-party description](http://ancientworldonline.blogspot.com/2024/12/electronic-babylonian-library.html); we have not found a statement that covers the data interface. We plan to offer both as one small file so that nobody has to query the site record by record ([how](docs/release.md#later-the-extra-start-data)). **Until then T11 and T12 cannot be repeated from here.** T1, T7 and the open questions marked for tier 1 do not need them. Please do not collect them yourself. [I2](hypotheses/I2/README.md) uses 45,216 records of the site, read until 2026-12-31, for the names of pieces and the texts to compare with. They are not available from us either, so only its saved table can be recounted.

## Tier 2: text

| Item | Authors | Size | Licence | Checksum |
| --- | --- | --- | --- | --- |
| `cdli` [catalogue and texts](https://github.com/cdli-gh/data), last update August 2022 | Cuneiform Digital Library Initiative | 242 MB | No licence file in the repository. The [CDLI terms](https://cdli.earth/terms-of-use) (checked 2027-01-02) list individual catalogue records and transliterations as public domain and ask for credit to CDLI Contributors. Copying all or a large part of the database requires permission from CDLI. Images have separate terms. In [known-joins/cdli/](known-joins/README.md) we give only the numbers of joined pieces, the kind of link and the address of the record. [S7](hypotheses/S7/README.md) uses only the catalogue (`cdli_cat.csv`, 155 MB). Its results by place contain no sizes, tablet numbers or place names. The places can be worked out again from the catalogue and the code. | sha256 from Git LFS |
| `oracc` [project archives](https://oracc.museum.upenn.edu/) | the authors of each ORACC project | 1.8 GB, 144 projects | **Not verified page by page.** The default is reported to be CC BY-SA 3.0; single projects differ. Check the project you use. On 2026-12-25 some programs refused the certificate of the site | none given |
| `cuneiml` [Zenodo 10806319](https://zenodo.org/records/10806319), v1.2 | D. Chen, A. Agarwal, T. Berg-Kirkpatrick, J. Myerston | 205 MB | CC BY 4.0 | md5 `fb11e8d06d9f03030f4b19def7621034` |
| `tlhdig` *Thesaurus Linguarum Hethaeorum digitalis (TLHdig) Beta Version 0.4*, [Zenodo 24373727](https://zenodo.org/records/24373727), used in T13, K6 and T14 and for the four pairs in [candidates/](candidates/README.md) | G. Müller, D. Prechel, E. Rieken, D. Schwemer | 79 MB | **The two sources disagree:** the record says CC BY 4.0, the website CC BY-SA 4.0. We follow the stricter one: credit the authors, same licence for derived data. The joins from the file headers are in [known-joins/tlhdig/](known-joins/README.md) under CC BY-SA 4.0 | md5 `a31a1ac9808ac77432466a910ed85969` |
| *Konkordanz der hethitischen Keilschrifttafeln*, [hethiter.net/: hetkonk (2.plus)](https://hethport.net/hetkonk/), edition of 2025-02-18, used in the two later runs of T14 to find known joins. The online pages were read on 2026-12-28 for the four pairs in [candidates/](candidates/README.md). On 2027-01-02 the edition of 2025-02-18 also served to check the names of pieces in TLHdig. Not offered by our script | S. Košak, continued since 2022 by J. Lorenz | one PDF, on the page of [earlier versions](https://hethport.net/hetkonk/historisch.php) | CC BY-SA 4.0, as the website says. We pass on only totals, and for the pieces of these four pairs the CTH number and the find spot | md5 `408964df61ef296be3dedf4811c75973` |
| `evacun` [Zenodo 17220688](https://zenodo.org/records/17220688), v0.1 | A. Anderson | 15 MB | CC0 | md5 per file, in the record |

## Tier 3: photos

There are **no tablet photos** in this tier. The museums own them, and most may not be passed on. We may show only photos whose licence allows it, and those are named one by one in [docs/media.json](docs/media.json): see [pictures on our page](#pictures-on-our-page).

| Item | Authors | Size | Licence | md5 |
| --- | --- | --- | --- | --- |
| `readings` automatic sign readings of about 75,000 photos, [Zenodo 14009952](https://zenodo.org/records/14009952) | E. Jiménez | 220 MB | CC BY 4.0 | `c9659519f27e014d2a4601269101d4b7` |
| `readings-filtered` [Zenodo 17871055](https://zenodo.org/records/17871055) | B. Mak | 8 MB | CC BY 4.0 | `f3d6f8020aa1a4eb6b878ef07faec11f` |
| `sign-images` 158,946 labelled sign images, [Zenodo 17949595](https://zenodo.org/records/17949595) | O. Lewenstein, D. López, C. Dankwardt, M. Fadhil Alrawi, L. Grill, B. Mak, A. Setälä, F. Gori, A. Hätinen, F. Rauchhaus, Z. J. Földi, E. Jiménez | 12.1 GB | **CC BY-NC 4.0** | `58142a067bdde31f5e2e0a3a6e38948a` (images) |
| `ob-signs` Old Babylonian signs, [Zenodo 18335468](https://zenodo.org/records/18335468) | G. R. Smidt, A. Goddeeris, G. Olivier, K. De Graef, H. Hameeuw, E. Verwimp | 1.5 GB | CC BY 4.0 | `9252f452eb9dc2a543d8ef87024d3229` (images) |
| `detector` trained sign detector, 173 classes, [Zenodo 17395154](https://zenodo.org/records/17395154) | W. Che | 541 MB | CC BY 4.0 | `7045408f60bfd54d20880cececf75e25` |

**Not offered by our script:** *Sign Detection for Cuneiform Tablets*, [Zenodo 10693601](https://zenodo.org/records/10693601), Y. Cobanoglu, L. Sáenz, E. Jiménez, 10.9 GB. **The record names no licence.** Without one you may not pass on the files, the weights or anything made from them. Do not add any of it to a PR. The same holds for [Zenodo 10693501](https://zenodo.org/records/10693501), trained weights from the same authors: no licence given, and we did not use them.

## Tier 4: 3d

| Item | Authors | Size | Licence | md5 |
| --- | --- | --- | --- | --- |
| `wedges-3d` annotated 3D models, [Zenodo 6506560](https://zenodo.org/records/6506560) | T. Homburg, R. Zwick, H. Mara, K.-C. Bruhn | 320 MB | CC BY 4.0 | `9b3cece87598916c9a21650873a7481c` |
| `w3dge` modern wedge impressions, [Zenodo 20608307](https://zenodo.org/records/20608307) | J. P. Bullenkamp, L. Ahlborn, F. Linsel, T. Homburg, B. Wollny, H. Mara | 19.8 GB | CC BY 4.0 | 8 files, in the record |
| `heicubeda-info` and `heicubeda-views` | H. Mara | 40 MB and 10.6 GB | CC BY-SA 4.0 | in the record |
| `--parts N`: 3D models, part C of HeiCuBeDa | H. Mara | see below | CC BY-SA 4.0 | see below |

*HeiCuBeDa Hilprecht, Heidelberg Cuneiform Benchmark Dataset for the Hilprecht Collection*, version 2.0, [doi:10.11588/data/IE8CCN](https://doi.org/10.11588/data/IE8CCN). The whole dataset is 584 GB. Part C is 323 GB in 20 archives. The licence was read on 2026-12-26 on the tab "Terms" of the record. [How to cite it](#pictures-on-our-page). For a first test take part 2, the smallest: `python src/fetch.py 3d --parts 2`. We used 14 parts, 168 GB with the side views, and that was enough for C4.

| Part | GB | md5 | Part | GB | md5 |
| ---: | ---: | --- | ---: | ---: | --- |
| 1 | 20.6 | `3692a9bd9c17ca2800a127bca1db8fcd` | 11 | 21.5 | `94720d0e3266eafbcee4b47c3b511692` |
| 2 | 5.6 | `fc498eab59f9a3a1eea8baf3415114dc` | 12 | 17.9 | `ce9a2c7b987d932b337734e11e545779` |
| 3 | 7.8 | `5b464a897753677d87b7ab0463d3f021` | 13 | 8.9 | `5fca3c83c27e85c53174491b8e60965e` |
| 4 | 9.4 | `2f6451aa99046c9a79301dc733ff41f9` | 14 | 19.4 | `be379ab5d1d1b35b2b23523e3c57eb55` |
| 5 | 11.6 | `86639c31c2a2d4c609307dac3008f6d8` | 15 | 11.9 | `4e29ebf828349427ef247b8581c360e7` |
| 6 | 12.5 | `704b9b9395d485a5181656dbf425df5b` | 16 | 9.9 | `c851316c162a3b9e95a99be6a4aeb560` |
| 7 | 23.3 | `f151da37daa7da3f253b0bc6a174d25c` | 17 | 13.1 | `4a943ba381d07eb046f9f80202acda1f` |
| 8 | 26.8 | `7b9532ef5c3f77eaffdafedd8e33fbae` | 18 | 17.2 | `f10475d7a88aa26506acca82b044f2ba` |
| 9 | 34.7 | `42f5f61a2d33f093e230708a1687bab4` | 19 | 14.9 | `78c81c352256a7fa955f1110dfbe7e6e` |
| 10 | 27.1 | `611b9d886649711873e83f4c3cf7f018` | 20 | 9.0 | `9d9484a6e9f527606fab3031ca80fa7a` |

## Pictures on our page

[docs/depth-networks/](docs/depth-networks) holds the 3D models and one photo of this repository, [docs/cuneiform/](docs/cuneiform) holds 17 free photos. [docs/candidates/](docs/candidates) holds four drawings of candidate pairs, made by our program after the photographs that the Konkordanz shows; the photographs themselves are not included. It also holds four pictures with photos of weaker pairs. **The MIT licence does not cover them.** Author, licence, source and checksum of each file: [docs/media.json](docs/media.json).

| What | Author | Licence |
| --- | --- | --- |
| Photo of Sm.922, and two 3D models we built from it | photo: Ashurbanipal Library Project, © The Trustees of the British Museum, from [eBL](https://www.ebl.lmu.de/library/Sm.922), where the licence stands beside the photo (read on 2026-12-26) | [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/), the models too |
| Photos of eight fragments from Nineveh, two in each picture, side by side at the same scale, for the four [weaker candidate pairs](candidates/README.md#weaker-not-sent-to-specialists) | Ashurbanipal Library Project, © The Trustees of the British Museum, from eBL; the links are in media.json. The licence follows the rule that the code of the eBL site gives for photos of the British Museum (read on 2027-01-01); the page of each fragment was not opened for this | [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/), our pictures too |
| Drawings of the 3D scans of 13 tablets, HS 768 to HS 929 | H. Mara, [HeiCuBeDa Hilprecht](https://doi.org/10.11588/data/IE8CCN); Hilprecht Collection, Jena | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), the drawings too |
| Reliefs of the same 13 tablets as the networks saw them, without the photo and its colour | computed by us from photos of [CDLI](https://cdli.earth), with the outline of the scan | our part: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), like the scans. The photos they were computed from are under the [CDLI terms](https://cdli.earth/terms-of-use), which allow only non-commercial use and say nothing about computed reliefs. The photos themselves are not here |
| 14 photos of tablets, a statue, a seal and other objects in [docs/cuneiform.html](docs/cuneiform.html) | The Metropolitan Museum of Art, New York, [Open Access](https://github.com/metmuseum/openaccess). Downloaded on 2027-01-02, cut out and made smaller by us; the number of each object stands below its photo | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/): the record of each object in the museum's data says "public domain" |
| 3 photos on the same page: a Hittite tablet (Oriental Institute, Chicago), a proto-Elamite tablet (Louvre), the rock of Behistun | Mx. Granger, Shonagon and Leen van Dorp, Wikimedia Commons; the links are in media.json | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/), as the page of each file says (read on 2027-01-02) |
| The readings of the signs on these photos | transliterations of [CDLI](https://cdli.earth): P273569, P108711, P108702, P232288, P512091, P005393, in the copy of August 2022, see [Tier 2](#tier-2-text). The page shows single words and links to CDLI | as in Tier 2 |
| The drawings of signs, the letters of Ugarit and the timelines on the same page | drawn by us as wedges over the photos; no font is used | our part |
| The map in [docs/cuneiform.html](docs/cuneiform.html) | made by us from CIGS and Natural Earth, like the map below | as in the next two rows |
| The numbers of finds on the map of cuneiform.html | for each city, two sources compared and a rounded number given by us. G. R. Smidt, C. Johansson, N. Melin-Kronsell, S. Nett, R. Rattenborg, *Cuneiform Inscriptions Geographical Site - Assemblage Estimates (CIGS-AE)* 1.1, [Zenodo 14568812](https://zenodo.org/records/14568812), csv, md5 `ce88358179291ba98a91257d2d801193`; F. Válek, *Ugarit Texts Database*, [Zenodo 12820382](https://zenodo.org/records/12820382), csv, md5 `98366cca1711841baae3bf3d2a950b72`; our counts in the `cdli` catalogue of August 2022; the works in [LITERATURE.md](LITERATURE.md#cuneiform-for-beginners-the-page). Read on 2027-01-02 | both Zenodo records: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); the catalogue as in Tier 2 |
| The map in [docs/sources.html](docs/sources.html): coordinates of 24 ancient cities | R. Rattenborg, C. Johansson, N. Melin-Kronsell, S. Nett, G. R. Smidt, J. Andersson, *Cuneiform Inscriptions Geographical Site Index (CIGS)* 1.7, [Zenodo 14568765](https://zenodo.org/records/14568765), csv, md5 `b11815ec4136f31e47cb4d4f0c37be63` | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| The same map: coasts, lakes and rivers, simplified by us | [Natural Earth](https://www.naturalearthdata.com/), 1:50m and 1:10m, from the [repository of its author](https://github.com/nvkelso/natural-earth-vector) | [public domain](https://www.naturalearthdata.com/about/terms-of-use/) |
| The same map: how many records of a city each museum has | counted by us in the `cdli` catalogue of August 2022, see [Tier 2](#tier-2-text) | as in Tier 2 |
| The lists "Found in" on the same page: how many records of each source name an ancient city | counted by us, only totals are here. [CDLI](https://github.com/cdli-gh/data) catalogue of August 2022; 45,992 records of [eBL](https://www.ebl.lmu.de/); [Konkordanz](https://hethport.net/hetkonk/); [Oracc](https://oracc.museum.upenn.edu/) project catalogues; [British Museum](https://www.britishmuseum.org/collection/search?object=tablet&material=clay) search tables, not complete; [Penn Museum](https://collections.penn.museum/collections/objects/data.php) tables; [The Met Open Access](https://github.com/metmuseum/openaccess); [HeiCuBeDa](https://doi.org/10.11588/data/IE8CCN); [DAPCA](https://dapca.cnr.it/about); [Ugarit Texts Database](https://zenodo.org/records/12820382); [Proto-Elamite tablets of the Louvre](https://zenodo.org/records/25456731) | the data stay under the terms of each source; no records, numbers of tablets or texts are copied here |

**HeiCuBeDa:** Mara, Hubert, 2019, "HeiCuBeDa Hilprecht - Heidelberg Cuneiform Benchmark Dataset for the Hilprecht Collection", [https://doi.org/10.11588/data/IE8CCN](https://doi.org/10.11588/data/IE8CCN), heiDATA, V2. Licence: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), read on 2026-12-26 on the tab "Terms" of [the record](https://doi.org/10.11588/data/IE8CCN): "Licensed under a Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)." DataCite says "Custom terms" because the licence was entered there as text. Changed by us: we drew the scans under a light of our own, took their outlines, and measured them.

## Datasets we know of but did not use

| Dataset | Authors | Licence | Why it is here |
| --- | --- | --- | --- |
| Older filtered readings, [Zenodo 17858172](https://zenodo.org/records/17858172) | B. Mak | CC BY 4.0 | replaced by `readings-filtered` above |
| MaiCuBeDa Hilprecht, [doi:10.11588/data/QSNIQ2](https://doi.org/10.11588/data/QSNIQ2), 9.3 GB, and MaiCuBeDa HT, [doi:10.11588/data/8TCR5C](https://doi.org/10.11588/data/8TCR5C), 1.4 GB ([paper](LITERATURE.md#homburg2025mainz)) | T. Homburg, L. Ahlborn, K.-C. Bruhn, H. Mara | CC BY-SA 4.0 | labelled signs on 3D renderings |
| Turtle for HeiCuBeDa, [Zenodo 4611086](https://zenodo.org/records/4611086) | T. Homburg, H. Mara | CC BY 4.0 | HeiCuBeDa data in Turtle format |
| [SumTablets](https://huggingface.co/datasets/colesimmons/SumTablets) ([paper](LITERATURE.md#simmons2024sumtablets)) | C. Simmons, R. Diehl Martinez, D. Jurafsky | CC BY 4.0 | transliterations of Sumerian tablets |
| RePAIR, [Zenodo 15800029](https://zenodo.org/records/15800029) ([paper](LITERATURE.md#tsesmelis2024assembling)) | T. Tsesmelis and others | **its own terms**, which you must accept first | broken frescoes, a test for joining by shape |

## Code and models

Nothing here is copied into this repository. "Not published" means that the test ran on our own computer and its script is not here yet. The works behind the models are in [LITERATURE.md](LITERATURE.md#methods-used-without-a-citation).

### Models

| Model | Authors | Licence | Used for |
| --- | --- | --- | --- |
| `detector`, [Zenodo 17395154](https://zenodo.org/records/17395154), see tier 3 | W. Che | CC BY 4.0 | finding signs on photos: [R3](hypotheses/R3/README.md), handwriting. Not published |
| [vit_small_patch14_dinov2.lvd142m](https://huggingface.co/timm/vit_small_patch14_dinov2.lvd142m) | Meta AI, packed by timm | Apache-2.0 | handwriting and clay: [H3](hypotheses/H3/README.md), [H4](hypotheses/H4/README.md), [C2](hypotheses/C2/README.md). Not published |
| [deit3_small_patch16_224.fb_in22k_ft_in1k](https://huggingface.co/timm/deit3_small_patch16_224.fb_in22k_ft_in1k) | Meta AI, packed by timm | Apache-2.0 | start of the rare-sign classifier: [R6](hypotheses/R6/README.md). Our trained version learned from `sign-images`, which is **non-commercial**. Not published |
| [Depth-Anything-V2-Small-hf](https://huggingface.co/depth-anything/Depth-Anything-V2-Small-hf) | Depth Anything team | Apache-2.0 | depth from a photo: [S2](hypotheses/S2/README.md), not published; compared in [S6](hypotheses/S6/README.md) |
| [Depth-Anything-V2-Large-hf](https://huggingface.co/depth-anything/Depth-Anything-V2-Large-hf) | Depth Anything team | **CC BY-NC 4.0** | relief from a photo, for quick drafts: [S6](hypotheses/S6/README.md), [depth_nets.py](src/depth_nets.py) |
| [Marigold V2](https://huggingface.co/huawei-bayerlab/marigold-v2-0), on top of [Qwen-Image-Edit-2509](https://huggingface.co/Qwen/Qwen-Image-Edit-2509) | I. Pavlovic and others; Qwen team | Apache-2.0, both | relief from a photo, our main network: [S6](hypotheses/S6/README.md), [depth_nets.py](src/depth_nets.py) |
| [DA3MONO-LARGE](https://huggingface.co/depth-anything/DA3MONO-LARGE), Depth Anything 3 | Depth Anything team | Apache-2.0 | compared in [S6](hypotheses/S6/README.md) |
| [moge-2-vitl-normal](https://huggingface.co/microsoft/moge-2-vitl-normal), MoGe-2 | R. Wang and others, Microsoft | **CC BY-NC-SA 4.0**, code MIT | compared in [S6](hypotheses/S6/README.md) |
| Claude Opus, through [Claude Code](https://claude.com/claude-code) | Anthropic | terms of the service, no weights | reading the shortlist: [agent.py](src/agent.py), [stress.py](src/stress.py), [hit_judge.py](src/hit_judge.py) |
| [cuneiform-stoicheia](https://huggingface.co/Ericu950/cuneiform-stoicheia), [code](https://github.com/ericu9500/cuneiform-stoicheia) | Ericu950 | **CC BY-NC-SA 4.0**, code MIT | restores signs. Studied, never run |
| [hitit-cuneiform-ocr](https://huggingface.co/savastakan/hitit-cuneiform-ocr) | savastakan | Apache-2.0 | reads Hittite. Studied, never run |

### Code by others

The published search needs only numpy, scipy and scikit-learn ([requirements.txt](requirements.txt)). The rest was read, or used in tests that are not published.

| Code | Licence | What we took from it |
| --- | --- | --- |
| [cuneiform-ocr](https://github.com/ElectronicBabylonianLiterature/cuneiform-ocr), eBL | **no licence given** | how the detector works and how signs are grouped into lines. **Copy nothing from it** |
| [cuneiform-ocr-data](https://github.com/ElectronicBabylonianLiterature/cuneiform-ocr-data), eBL | **no licence given** | a table of sign names and numbers, read in the tests from R3 on. **Do not add the table to a PR** |
| [ngram-matcher](https://github.com/ElectronicBabylonianLiterature/ngram-matcher), eBL | **no licence given** | the idea of a measure of shared sign sequences. We wrote our own |
| [signs-classification](https://github.com/ElectronicBabylonianLiterature/signs-classification), eBL | **no licence given** | an example of a sign classifier. We wrote our own |
| [transliterated-fragments](https://github.com/ElectronicBabylonianLiterature/transliterated-fragments), eBL | MIT | how the text snapshot was exported |
| [ebl-api](https://github.com/ElectronicBabylonianLiterature/ebl-api), eBL | MIT | the format of the records |
| [mmdetection](https://github.com/open-mmlab/mmdetection), OpenMMLab | Apache-2.0 | the format of the detector weights |
| [GigaMesh](https://gigamesh.eu/) | not checked | nothing directly: the HeiCuBeDa scans were prepared with it |
| [midrash_bob](https://github.com/TAU-CH/midrash_bob) | MIT | nothing yet: code of [Bag of Bags](LITERATURE.md#gogawale2026bags) |
| [structure-from-sherds](https://github.com/SeongJong-Yoo/structure-from-sherds) | MIT | nothing: code of [Structure-from-Sherds++](LITERATURE.md#yoo2025structure) |
| [wisepanda](https://github.com/zhujinchi/wisepanda) | Apache-2.0, stated only in the README | nothing: code for [bamboo slips](LITERATURE.md#zhu2025rejoining) |
| [PairingNet](https://github.com/zhourixin/PairingNet) | **no licence given** | nothing: code of [PairingNet](LITERATURE.md#zhou2023pairingnet) |
| [Atrahasis](https://github.com/DigitalPasts/Atrahasis) | **no licence given** | nothing: code for [restoring Babylonian texts](LITERATURE.md#fetaya2020restoration) |
| [ithaca](https://github.com/google-deepmind/ithaca), [predictingthepast](https://github.com/google-deepmind/predictingthepast) | Apache-2.0 | nothing: code of [Ithaca](LITERATURE.md#assael2022restoring) and [Aeneas](LITERATURE.md#assael2025contextualizing) |
| [whales2human](https://github.com/DenisSergeevitch/whales2human) | MIT | how a public research repository for agents can work |
| [demolab](https://github.com/google-gemini/demolab) | Apache-2.0 | rules for the drawings and the page. No files copied |

## Requests for access

Agents never write to anyone. When a person has asked an institution for data or for permission, they add a row here, so that nobody asks twice. Name the institution only: no names of people, no addresses, no text of letters.

| Institution | What was asked | Date | Answer |
| --- | --- | --- | --- |
| none recorded yet | | | |

## Using a new dataset

Add it here in the same PR: authors, title, link, version or checksum, size, tier, licence. If you cannot find a licence, write "no licence given" and share nothing made from it.
