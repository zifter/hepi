<!-- Built by tools/build_site.py from hypotheses/*/card.json. Do not edit: change the card and run the program. -->
# Summary of all hypotheses

What the words mean: [how to read an entry](../HYPOTHESES.md#how-to-read-this-page). The last column says how far `python verify.py <ID>` can check the numbers here.

<table>
<tr><th>ID</th><th>Question</th><th>Evidence</th><th>Key result</th><th>Verdict</th><th>Can be recounted</th></tr>
<!-- T1 -->
<tr>
<td><a id="t1" href="T1/README.md">T1</a></td>
<td>Can an agent pick the join from 50 candidates?</td>
<td>Held-out</td>
<td>33/55 first, simple model 16/55</td>
<td>holds</td>
<td>from a saved table</td>
</tr>
<!-- T2 -->
<tr>
<td><a id="t2" href="T2/README.md">T2</a></td>
<td>Can an agent also say "no join here"?</td>
<td>Tuning</td>
<td>16/28 right, 5/28 false alarms</td>
<td>not proven</td>
<td>from a saved table</td>
</tr>
<!-- T3 -->
<tr>
<td><a id="t3" href="T3/README.md">T3</a></td>
<td>Do combined text signals and a neural encoder improve search?</td>
<td>Tuning</td>
<td>top-50 +0.135, and +0.232 without restorations; the encoder adds nothing there</td>
<td>holds</td>
<td>from the open data</td>
</tr>
<!-- T4 -->
<tr>
<td><a id="t4" href="T4/README.md">T4</a></td>
<td>Does line layout help?</td>
<td>Tuning</td>
<td>+0.056, then +0.007 without restorations</td>
<td>fails</td>
<td>from the open data</td>
</tr>
<!-- T5 -->
<tr>
<td><a id="t5" href="T5/README.md">T5</a></td>
<td>Does it help if two pieces rank each other highly?</td>
<td>Tuning, then held-out side number</td>
<td>+0.056 on tuning, +0.046 held-out</td>
<td>not proven</td>
<td>from the open data</td>
</tr>
<!-- T6 -->
<tr>
<td><a id="t6" href="T6/README.md">T6</a></td>
<td>Does the place in the composition identify the partner?</td>
<td>Tuning</td>
<td>right shift 0.33, older method 0.38</td>
<td>fails</td>
<td>from the open data</td>
</tr>
<!-- T7 -->
<tr>
<td><a id="t7" href="T7/README.md">T7</a></td>
<td>Do seven more groups of clues beat the earlier search program?</td>
<td>Held-out</td>
<td>top-10 +0.124 [0.078; 0.168]</td>
<td>holds</td>
<td>from the open data</td>
</tr>
<!-- T8 -->
<tr>
<td><a id="t8" href="T8/README.md">T8</a></td>
<td>Does retraining on more known joins help?</td>
<td>Tuning</td>
<td>+0.046 [0.009; 0.088]</td>
<td>not proven</td>
<td>from a saved table</td>
</tr>
<!-- T9 -->
<tr>
<td><a id="t9" href="T9/README.md">T9</a></td>
<td>Does a whole-database search find new joins?</td>
<td>Fresh check</td>
<td>3 confirmed, all already known</td>
<td>not proven</td>
<td>from a saved table</td>
</tr>
<!-- T10 -->
<tr>
<td><a id="t10" href="T10/README.md">T10</a></td>
<td>Is any of four other ways to pick pairs better?</td>
<td>Fresh check</td>
<td>1 confirmed of 159, already known</td>
<td>fails</td>
<td>from a saved table</td>
</tr>
<!-- T11 -->
<tr>
<td><a id="t11" href="T11/README.md">T11</a></td>
<td>Do newly published fragments join older ones?</td>
<td>Case work</td>
<td>17 pairs passed, 0 joins</td>
<td>closed</td>
<td>not yet</td>
</tr>
<!-- T12 -->
<tr>
<td><a id="t12" href="T12/README.md">T12</a></td>
<td>Do newly published fragments join each other?</td>
<td>Case work</td>
<td>619 pairs in three lists, 0 confirmed joins</td>
<td>not proven</td>
<td>from a saved table</td>
</tr>
<!-- T13 -->
<tr>
<td><a id="t13" href="T13/README.md">T13</a></td>
<td>Does a search trained on Babylonian joins find joins in another language?</td>
<td>Held-out</td>
<td>top-10 0.374 against 0.303; a control fails by the first rule</td>
<td>not proven</td>
<td>from the open data</td>
</tr>
<!-- T14 -->
<tr>
<td><a id="t14" href="T14/README.md">T14</a></td>
<td>Does a language model pick the right Hittite piece from 50 better than our search?</td>
<td>Tuning and held-out together</td>
<td>144/284 first, best variant of K6 71/284, if the piece is in the list</td>
<td>holds</td>
<td>from a saved table</td>
</tr>
<!-- R1 -->
<tr>
<td><a id="r1" href="R1/README.md">R1</a></td>
<td>Can we search with automatic sign readings from photos?</td>
<td>Tuning</td>
<td>top-10 0.146, wrong reading 0.009</td>
<td>holds</td>
<td>from a saved table</td>
</tr>
<!-- R2 -->
<tr>
<td><a id="r2" href="R2/README.md">R2</a></td>
<td>Does training on automatic readings help?</td>
<td>Tuning</td>
<td>+0.021 [−0.011; 0.054]</td>
<td>not proven</td>
<td>from a saved table</td>
</tr>
<!-- R3 -->
<tr>
<td><a id="r3" href="R3/README.md">R3</a></td>
<td>Does a more accurate reading improve search?</td>
<td>Fresh check</td>
<td>+0.005 [−0.052; 0.064]</td>
<td>not proven</td>
<td>from a saved table</td>
</tr>
<!-- R4 -->
<tr>
<td><a id="r4" href="R4/README.md">R4</a></td>
<td>Can a language model repair readings without the photo?</td>
<td>Fresh check</td>
<td>+0.011 [−0.019; 0.040]</td>
<td>fails</td>
<td>from a saved table</td>
</tr>
<!-- R5 -->
<tr>
<td><a id="r5" href="R5/README.md">R5</a></td>
<td>Are two readings better than one?</td>
<td>Fresh check</td>
<td>+0.062 exploratory, then +0.004</td>
<td>fails</td>
<td>from a saved table</td>
</tr>
<!-- R6 -->
<tr>
<td><a id="r6" href="R6/README.md">R6</a></td>
<td>Does a rare-sign classifier help find copies?</td>
<td>Tuning</td>
<td>top-10 0.553 → 0.641</td>
<td>holds</td>
<td>from a saved table</td>
</tr>
<!-- R7 -->
<tr>
<td><a id="r7" href="R7/README.md">R7</a></td>
<td>Does the same classifier help find joins?</td>
<td>Fresh check</td>
<td>+0.135, then 0.000 without the leak</td>
<td>closed</td>
<td>from a saved table</td>
</tr>
<!-- R8 -->
<tr>
<td><a id="r8" href="R8/README.md">R8</a></td>
<td>Can we mass-search fragments that have no text?</td>
<td>Tuning</td>
<td>about 7% right in the top 1%</td>
<td>closed</td>
<td>not yet</td>
</tr>
<!-- H1 -->
<tr>
<td><a id="h1" href="H1/README.md">H1</a></td>
<td>Do letter size and handwriting separate joins from ordinary copies?</td>
<td>Tuning</td>
<td>0.694 [0.62; 0.76]</td>
<td>holds</td>
<td>from a saved table</td>
</tr>
<!-- H2 -->
<tr>
<td><a id="h2" href="H2/README.md">H2</a></td>
<td>Can a large difference in sign width rule out a join?</td>
<td>Tuning</td>
<td>rejects 7.7% of real joins</td>
<td>not proven</td>
<td>from a saved table</td>
</tr>
<!-- H3 -->
<tr>
<td><a id="h3" href="H3/README.md">H3</a></td>
<td>Does handwriting separate joins from hard copies well enough to use?</td>
<td>Tuning</td>
<td>0.704 [0.63; 0.77]: a real difference, target 0.80 missed</td>
<td>fails</td>
<td>from a saved table</td>
</tr>
<!-- H4 -->
<tr>
<td><a id="h4" href="H4/README.md">H4</a></td>
<td>Can a network learn the scribe's hand?</td>
<td>Tuning</td>
<td>0.732, shuffled labels 0.731</td>
<td>not proven</td>
<td>from a saved table</td>
</tr>
<!-- H5 -->
<tr>
<td><a id="h5" href="H5/README.md">H5</a></td>
<td>Does the width of identical words filter out copies?</td>
<td>Held-out</td>
<td>loses 7.0% of joins, limit 5%</td>
<td>not proven</td>
<td>from a saved table</td>
</tr>
<!-- H6 -->
<tr>
<td><a id="h6" href="H6/README.md">H6</a></td>
<td>Do wedge shapes identify a tablet in modern clay?</td>
<td>Tuning</td>
<td>0.876 [0.82; 0.93]</td>
<td>holds</td>
<td>from a saved table</td>
</tr>
<!-- H7 -->
<tr>
<td><a id="h7" href="H7/README.md">H7</a></td>
<td>Do wedge shapes identify an ancient tablet?</td>
<td>Tuning</td>
<td>0.820, rejected marks 0.717</td>
<td>not proven</td>
<td>from a saved table</td>
</tr>
<!-- C1 -->
<tr>
<td><a id="c1" href="C1/README.md">C1</a></td>
<td>Does clay colour help?</td>
<td>Tuning</td>
<td>nothing added; joins can differ in colour</td>
<td>fails</td>
<td>from a saved table</td>
</tr>
<!-- C2 -->
<tr>
<td><a id="c2" href="C2/README.md">C2</a></td>
<td>Does the material of the break help?</td>
<td>Tuning</td>
<td>+0.016 [−0.009; 0.041]</td>
<td>not proven</td>
<td>from a saved table</td>
</tr>
<!-- C3 -->
<tr>
<td><a id="c3" href="C3/README.md">C3</a></td>
<td>Does grey clay texture on photos help?</td>
<td>Held-out</td>
<td>on one photo 0.629, noise and sharpness alone 0.722</td>
<td>closed</td>
<td>from a saved table</td>
</tr>
<!-- C4 -->
<tr>
<td><a id="c4" href="C4/README.md">C4</a></td>
<td>Does 3D surface relief identify a tablet?</td>
<td>Held-out</td>
<td>0.715, scanner noise 0.523</td>
<td>holds</td>
<td>from a saved table</td>
</tr>
<!-- S1 -->
<tr>
<td><a id="s1" href="S1/README.md">S1</a></td>
<td>Can broken edges be matched on photos?</td>
<td>Tuning</td>
<td>0.483 [0.33; 0.63]</td>
<td>not proven</td>
<td>from a saved table</td>
</tr>
<!-- S2 -->
<tr>
<td><a id="s2" href="S2/README.md">S2</a></td>
<td>Do six photo views give enough 3D shape?</td>
<td>Tuning</td>
<td>error 0.66–0.73 mm on broken edges, 0.2–0.3 needed</td>
<td>fails</td>
<td>from a saved table</td>
</tr>
<!-- S3 -->
<tr>
<td><a id="s3" href="S3/README.md">S3</a></td>
<td>Would a precise scan settle a break?</td>
<td>Simulation</td>
<td>0.904 at 0.3 mm error</td>
<td>not proven</td>
<td>from a saved table</td>
</tr>
<!-- S4 -->
<tr>
<td><a id="s4" href="S4/README.md">S4</a></td>
<td>Do approximate 3D models settle single pairs?</td>
<td>Tuning</td>
<td>0.53 [0.38; 0.69]</td>
<td>not proven</td>
<td>needs data</td>
</tr>
<!-- S5 -->
<tr>
<td><a id="s5" href="S5/README.md">S5</a></td>
<td>Do reed fibres of the stylus show whose tablet it is, on the 3D scans we have?</td>
<td>Held-out</td>
<td>left face 0.627, right face 0.619</td>
<td>fails</td>
<td>from a saved table</td>
</tr>
<!-- S6 -->
<tr>
<td><a id="s6" href="S6/README.md">S6</a></td>
<td>Which depth network restores the relief of a tablet best?</td>
<td>Fresh check</td>
<td>signs +0.048 [0.035; 0.062] against the next best, MoGe-2</td>
<td>holds</td>
<td>from a saved table</td>
</tr>
<!-- S7 -->
<tr>
<td><a id="s7" href="S7/README.md">S7</a></td>
<td>Are tablets from one spot of a dig alike in size?</td>
<td>Held-out</td>
<td>0.576 [0.543; 0.610], a weak link, not enough to name the place</td>
<td>holds</td>
<td>from the open data</td>
</tr>
<!-- S8 -->
<tr>
<td><a id="s8" href="S8/README.md">S8</a></td>
<td>Can one piece tell how large its tablet was?</td>
<td>Held-out</td>
<td>on exact scans the volume cuts the size error by 13.3% [10.9; 15.7]; too little on scans spoiled like photo models</td>
<td>holds</td>
<td>from a saved table</td>
</tr>
<!-- K1 -->
<tr>
<td><a id="k1" href="K1/README.md">K1</a></td>
<td>Does text search rank joins above copies?</td>
<td>Held-out</td>
<td>copy ranked higher in 53.5%</td>
<td>not proven</td>
<td>from the open data</td>
</tr>
<!-- K2 -->
<tr>
<td><a id="k2" href="K2/README.md">K2</a></td>
<td>Does shared surviving text reveal a copy?</td>
<td>Tuning</td>
<td>0.858; 0.577 when nothing is shared</td>
<td>holds</td>
<td>from the open data</td>
</tr>
<!-- K3 -->
<tr>
<td><a id="k3" href="K3/README.md">K3</a></td>
<td>Can "the lines continue each other" be automated?</td>
<td>Tuning</td>
<td>soft rule keeps 42% of touching joins, strict rule 9.5%</td>
<td>fails</td>
<td>from the open data</td>
</tr>
<!-- K4 -->
<tr>
<td><a id="k4" href="K4/README.md">K4</a></td>
<td>Do our tools agree with scholars' "not a join"?</td>
<td>Tuning</td>
<td>0.651, piece size alone 0.650</td>
<td>not proven</td>
<td>from a saved table</td>
</tr>
<!-- K5 -->
<tr>
<td><a id="k5" href="K5/README.md">K5</a></td>
<td>Does a full dossier separate joins from hard copies?</td>
<td>Case work</td>
<td>handwriting found 2 of 4 joins</td>
<td>not proven</td>
<td>needs data</td>
</tr>
<!-- K6 -->
<tr>
<td><a id="k6" href="K6/README.md">K6</a></td>
<td>Join, or another piece of the same composition?</td>
<td>Tuning</td>
<td>0.718 right, a coin toss is 0.5, we needed 0.80</td>
<td>fails</td>
<td>from the open data</td>
</tr>
<!-- P1 -->
<tr>
<td><a id="p1" href="P1/README.md">P1</a></td>
<td>Are foreign museum numbers on photos unrecorded joins?</td>
<td>Case work</td>
<td>62 numbers, no new join</td>
<td>closed</td>
<td>not yet</td>
</tr>
<!-- P2 -->
<tr>
<td><a id="p2" href="P2/README.md">P2</a></td>
<td>Does a scholar's "possibly a join" predict one?</td>
<td>Tuning</td>
<td>69 of 249 are joined today</td>
<td>not proven</td>
<td>from a saved table</td>
</tr>
<!-- P3 -->
<tr>
<td><a id="p3" href="P3/README.md">P3</a></td>
<td>Four promising pairs</td>
<td>Case work</td>
<td>all four rejected</td>
<td>closed</td>
<td>needs data</td>
</tr>
<!-- P4 -->
<tr>
<td><a id="p4" href="P4/README.md">P4</a></td>
<td>Are our own candidates joins?</td>
<td>Case work</td>
<td>None of 21 proven, at most 19 open</td>
<td>not proven</td>
<td>needs data</td>
</tr>
<!-- G1 -->
<tr>
<td><a id="g1" href="G1/README.md">G1</a></td>
<td>Can copies of a text fill a gap, and can the program tell when it is right?</td>
<td>Held-out</td>
<td>32.5% right; the sure ninth of the answers 95.9%</td>
<td>holds</td>
<td>from the open data</td>
</tr>
<!-- I1 -->
<tr>
<td><a id="i1" href="I1/README.md">I1</a></td>
<td>Can a program name the text and the line of a small literary piece?</td>
<td>Held-out</td>
<td>CDLI 90.3%, older measure 82.8%; eBL fell short</td>
<td>holds</td>
<td>from the open data</td>
</tr>
<!-- I2 -->
<tr>
<td><a id="i2" href="I2/README.md">I2</a></td>
<td>Can a program tell which series an unnamed piece belongs to?</td>
<td>Fresh check</td>
<td>sure names: 53 of 58 right (91.4% [81.0; 97.1], limit 80), with nothing to spare; right series first in 46.2%, we asked for more than half</td>
<td>not proven</td>
<td>from a saved table</td>
</tr>
</table>
