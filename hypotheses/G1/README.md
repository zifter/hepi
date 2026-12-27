# G1. Can copies fill a gap, and does the program know when it is right?

- **Compared:** 21,271 hidden places of 1 to 10 surviving signs on 5,494 tablets. The program sees lines like this one on other tablets and a language model. Rivals: the same model without copies, and the closest copy alone. Restored signs are never used.
- **Result (held-out):** every hidden sign right in 0.325 [0.318; 0.333]. Without copies 0.255, closest copy 0.222, commonest sign after this neighbour 0.065. Gain +0.070 [0.065; 0.075] over the model and +0.104 [0.099; 0.109] over the closest copy.
- **Sure answers (stated chance 0.9 or more):** 11.2% of the places, right in **0.959** [0.951; 0.967]. That is +0.038 [0.035; 0.042] more places than without copies. The stated chance is off by 0.008 on average.
- **Control:** known pieces of the same tablet and near-identical records are never used as copies. With a stricter filter: 0.322 [0.314; 0.330].
- **Repeated:** the numbers come from the published code and two open files. The first count (21,108 places, 0.322, sure answers 0.966) also knew joins from the eBL website and texts from ORACC. Without them some tablets are divided differently between the halves.
- **Recounted on 2026-12-25** after [an error in reading the text](../../traps/16-bar.md). Was: 0.324 [0.316; 0.332]; 10.2% of the places with a sure answer, right in 0.968 [0.960; 0.975]. The program now says "sure" a little more often and is right a little less often.
- **Verdict: holds** for the sure ninth. The other eight ninths need a person.
- **Weak point:** tested on signs that survive, with their number given. Real losses may be harder. On real losses the program is sure about roughly 5–6% of the places (the sign nearest to a break, or a gap of 1 to 3 signs, in a line where at least two signs survive), and whether it is right there has not been tested. Three quarters of the sure answers are phrases found on five or more tablets; with a single tablet behind the answer 0.930 are right. Editors may have read worn signs with the copies in hand.
- **An error:** in K.5246 the program was sure of *lip-pa-liš*, because the only copy, K.2451, has it. The tablet has *ip-pa-lis*. Copies differ, and the difference is what a scholar wants to know.
- **Code:** [manuscripts.py](../../src/manuscripts.py), [gaps.py](../../src/gaps.py), [fill.py](../../src/fill.py).
