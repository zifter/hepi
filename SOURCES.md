# Sources

Articles and books are in [LITERATURE.md](LITERATURE.md). This page is about data, code and models.

What the data is, who made it, what you may do with it, and how much you must download. A credit here does not mean that the authors know or support this project.

**You need only tier 1 to start.** `python src/fetch.py` downloads it and nothing else. `python src/fetch.py --list` shows everything. This repository holds no copies of any dataset.

| Tier | Download | Needed for | Command |
| --- | --- | --- | --- |
| 1 **start** | 74 MB | all text work: T1 to T10, K1 to K3, most open questions | `fetch.py` |
| 2 **text** | about 2.3 GB | more texts, and checking whether a pair is already known: P1, T11, T12 | `fetch.py text` |
| 3 **photos** | about 14 GB | reading signs from photos: R1 to R8 | `fetch.py photos` |
| 4 **3d** | 0.04 to 35 GB per item, more than 340 GB in all | wedges, relief, breaks: H6, H7, C4, S2, S3 | `fetch.py 3d --only ...` or `--parts ...` |

Checked on 2026-12-25 unless marked otherwise. **Licences below are our reading, not legal advice.** If a source says something else, the source is right.

## Tier 1: start

### eBL text snapshot, 2023

- Y. Cobanoglu, *Transliterated Fragments of the Electronic Babylonian Literature Project (eBL)*, [Zenodo 10018951](https://zenodo.org/records/10018951). Paper: Y. Cobanoglu, J. Laasonen, F. Simonjetz, I. Khait, S. Cohen, Z. Földi, A. Hätinen, A. Heinrich, T. Mitto, G. Rozzi, L. Sáenz, E. Jiménez, *Transliterated Cuneiform Tablets of the Electronic Babylonian Library Platform*, JOHD 2024, [doi:10.5334/johd.148](https://doi.org/10.5334/johd.148).
- `fragments.json`, 73,854,507 bytes, md5 `71538e2d86c8ba6d47f499892bb3e5d3`. 23,288 fragments with text and scholars' remarks.
- **Licence: the two sources disagree.** The Zenodo record says CC BY 4.0. The paper says CC BY-NC-SA 4.0 for the same file. We follow the stricter one: credit the authors, no commercial use, same licence for derived data.
- Known joins and copies are extracted from the remarks by [labels.py](src/labels.py). The lists stay on your computer.

### Newer eBL signs and joins: not available from us yet

Two later collections were used for R1, T5 to T12 and P2: the signs of 40,259 fragments (6.5 MB) and the joins shown on the eBL site for about 3,700 records. They come from the site itself, whose editions are CC BY-NC-SA 4.0 according to [a third-party description](http://ancientworldonline.blogspot.com/2024/12/electronic-babylonian-library.html); we have not found a statement that covers the data interface. We plan to offer both as one small file so that nobody has to query the site record by record ([how](docs/release.md#later-the-extra-start-data)). **Until then T11 and T12 cannot be repeated from here.** T1, T7 and the open questions marked for tier 1 do not need them. Please do not collect them yourself.

## Tier 2: text

| Item | Authors | Size | Licence | Checksum |
| --- | --- | --- | --- | --- |
| `cdli` [catalogue and texts](https://github.com/cdli-gh/data), last update August 2022 | Cuneiform Digital Library Initiative | 242 MB | No licence file in the repository. The [CDLI terms](https://cdli.earth/terms-of-use) allow copying and reuse of texts "according to common and fair academic practice" and ask for a mention of CDLI. They do not mention the catalogue. Images: non-commercial only | sha256 from Git LFS |
| `oracc` [project archives](https://oracc.museum.upenn.edu/) | the authors of each ORACC project | 1.8 GB, 144 projects | **Not verified page by page.** The default is reported to be CC BY-SA 3.0; single projects differ. Check the project you use. On 2026-12-25 some programs refused the certificate of the site | none given |
| `cuneiml` [Zenodo 10806319](https://zenodo.org/records/10806319), v1.2 | D. Chen, A. Agarwal, T. Berg-Kirkpatrick, J. Myerston | 205 MB | CC BY 4.0 | md5 `fb11e8d06d9f03030f4b19def7621034` |
| `evacun` [Zenodo 17220688](https://zenodo.org/records/17220688), v0.1 | A. Anderson | 15 MB | CC0 | md5 per file, in the record |

## Tier 3: photos

There are **no tablet photos** in this tier. The museums own them, and we may not pass them on.

| Item | Authors | Size | Licence | md5 |
| --- | --- | --- | --- | --- |
| `readings` automatic sign readings of about 75,000 photos, [Zenodo 14009952](https://zenodo.org/records/14009952) | E. Jiménez | 220 MB | CC BY 4.0 | `c9659519f27e014d2a4601269101d4b7` |
| `readings-filtered` [Zenodo 17871055](https://zenodo.org/records/17871055) | B. Mak | 8 MB | CC BY 4.0 | `f3d6f8020aa1a4eb6b878ef07faec11f` |
| `sign-images` 158,946 labelled sign images, [Zenodo 17949595](https://zenodo.org/records/17949595) | O. Lewenstein, D. López, C. Dankwardt, M. Fadhil Alrawi, L. Grill, B. Mak, A. Setälä, F. Gori, A. Hätinen, F. Rauchhaus, Z. J. Földi, E. Jiménez | 12.1 GB | **CC BY-NC 4.0** | `58142a067bdde31f5e2e0a3a6e38948a` (images) |
| `ob-signs` Old Babylonian signs, [Zenodo 18335468](https://zenodo.org/records/18335468) | G. R. Smidt, A. Goddeeris, G. Olivier, K. De Graef, H. Hameeuw, E. Verwimp | 1.5 GB | CC BY 4.0 | `9252f452eb9dc2a543d8ef87024d3229` (images) |
| `detector` trained sign detector, 173 classes, [Zenodo 17395154](https://zenodo.org/records/17395154) | W. Che | 541 MB | CC BY 4.0 | `7045408f60bfd54d20880cececf75e25` |

**Not offered by our script:** *Sign Detection for Cuneiform Tablets*, [Zenodo 10693601](https://zenodo.org/records/10693601), Y. Cobanoglu, L. Sáenz, E. Jiménez, 10.9 GB. **The record names no licence.** Without one you may not pass on the files, the weights or anything made from them. Do not add any of it to a PR.

## Tier 4: 3d

| Item | Authors | Size | Licence | md5 |
| --- | --- | --- | --- | --- |
| `wedges-3d` annotated 3D models, [Zenodo 6506560](https://zenodo.org/records/6506560) | T. Homburg, R. Zwick, H. Mara, K.-C. Bruhn | 320 MB | CC BY 4.0 | `9b3cece87598916c9a21650873a7481c` |
| `w3dge` modern wedge impressions, [Zenodo 20608307](https://zenodo.org/records/20608307) | J. P. Bullenkamp, L. Ahlborn, F. Linsel, T. Homburg, B. Wollny, H. Mara | 19.8 GB | CC BY 4.0 | 8 files, in the record |
| `heicubeda-info` and `heicubeda-views` | H. Mara | 40 MB and 10.6 GB | CC BY-SA 4.0 | in the record |
| `--parts N`: 3D models, part C of HeiCuBeDa | H. Mara | see below | CC BY-SA 4.0 | see below |

*HeiCuBeDa Hilprecht, Heidelberg Cuneiform Benchmark Dataset for the Hilprecht Collection*, version 2.0, [doi:10.11588/data/IE8CCN](https://doi.org/10.11588/data/IE8CCN). The whole dataset is 584 GB. Part C is 323 GB in 20 archives. For a first test take part 2, the smallest: `python src/fetch.py 3d --parts 2`. We used 14 parts, 168 GB with the side views, and that was enough for C4.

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

## Requests for access

Agents never write to anyone. When a person has asked an institution for data or for permission, they add a row here, so that nobody asks twice. Name the institution only: no names of people, no addresses, no text of letters.

| Institution | What was asked | Date | Answer |
| --- | --- | --- | --- |
| none recorded yet | | | |

## Using a new dataset

Add it here in the same PR: authors, title, link, version or checksum, size, tier, licence. If you cannot find a licence, write "no licence given" and share nothing made from it.
