# Links that we doubt

The lines of the sources stay as they are. [contradicted.csv](contradicted.csv) stands beside them and says which links should not be used as known joins without another look. `python known.py A B` prints the mark, and so does the search on the page.

A program found these places and an AI agent read them. No specialist has checked them, and nobody has compared the clay. If you know better, please [write to us](../CONTRIBUTING.md).

## The surviving text contradicts the link

If the same place of the same text survives on both pieces, they are two copies, not one tablet. Only signs that are whole on both pieces are counted; restored signs are not. `1=5'` means: line 1 of A has the same text as line 5' of B.

| A | B | Lines with the same surviving text | Whole signs on both | Where the link comes from |
| --- | --- | --- | ---: | --- |
| K.1289 | K.2351 | 9=1' 11=3' 12=4' 13=5' 14=6' 15=7' 16=8' | 25 | our reading of the remark on K.1289 |
| K.1289 | Rm-II.314 | 1=5' 2=6' 3=7' 4=8' 5=9' 6=11' 7=12' | 42 | our reading of the remark on K.1289 |
| K.2351 | Rm-II.314 | 6'=2' 7'=3' 8'=4' 9'=5' 10'=6' 11'=7' 13'=9' | 17 | both are linked to K.1289 by that remark |
| K.3207 | K.20721 | 33=4 34=6 | 10 | a remark on K.3207, with a question mark |
| K.3242 | K.9735 | 1'=8' 3'=10' 4'=11' 6'=12' 8'=14' 9'=15' 10'=16' | 55 | both are linked to K.14480, by remarks on different pieces |
| K.4741 | Rm.272 | 16'=1' 17'=2' 18'=3' 19'=4' 20'=5' 21'=6' 23'=8' 25'=10' 26'=11' 27'a=12' 27'b=13' | 34 | a chain through K.8728 and K.17891; the middle link is our reading of the remark on K.18655 |
| K.5040 | K.16821 | 6=1' 7=2' 8=3' 9=4' 10=5' 11=6' | 16 | both are linked to K.17400, K.5040 through CDLI and K.16821 by our reading of its remark |
| K.8105 | K.12938 | 9'=2' 10'=3' 11'=4' 12'=5' 13'=6' 14'=7' 15'=8' | 21 | our reading of the remark on K.16934 |
| 1879,0708.30 | 1879,0708.37 | 10'=1' and so on to 19'=10' | not counted | CDLI P365412, accession number |
| 1882,0522.565 | K.19682 | 13=2' 14=3' 16=4' 18=5' 20=6' 21=7' 22=8' | 11 | our reading of the remark on K.5161, already marked `suggested` |

Only 1879,0708.30 + 1879,0708.37 stands in a catalogue as one tablet. The other nine rest on remarks in the eBL snapshot as our program read them: four on one remark, five on a chain through other pieces (one chain also passes through a CDLI record). For a chain the text shows that the two ends are different tablets. It does not show which link of the chain is wrong.

We could compare 843 of 22,028 linked pairs: both pieces need a text in which restored signs are marked, and pieces kept for tests were left out. **A pair without a mark has not been cleared.** The pair from CDLI was noticed earlier, by hand, and is not one of the 843.

## A source disagrees with itself

| A | B | What stands there |
| --- | --- | --- |
| K.4639 | K.16958 | The remarks on both pieces call them a non-contiguous join. A later line in the remark on K.16958 says "Not same tablet as K.4639". The transcriptions of lines 1–9 and 11 share surviving signs, so either these are two copies, or one text was entered in both records. We cannot tell which |

## Our reading of a remark is in doubt

A remark such as `+ A, B, C + D. See under …` or `Dup. … Joins A, B, C+, D+ E` can list the pieces of several tablets. Our program read every number in such a list as a piece of the same tablet. For the remarks on **K.1289** and **K.16934** the surviving text shows that this cannot be right for the whole list, so all their lines are marked. The remark on **K.18655** begins a list of duplicates, `Dup. K.5168+ K.6099+ K.8728+ K.17891(+)?`, and the program took neighbours in it for joins.

These lines may still contain real joins. Please read the remark at its source.
