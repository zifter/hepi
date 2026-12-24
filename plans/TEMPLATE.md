# <short name>

Status: plan | counting | done

The same rule goes into a card, where a script can check it: [how](../hypotheses/README.md#add-one). Why these steps: [METHOD.md](../METHOD.md).

## Rule, written before counting

- **Card:** `hypotheses/<ID>/card.json`
- **Hypothesis:** one statement that a number could prove wrong. **H0:** what would be true if it is wrong.
- **Track:** joins | identify | restore | reassemble | undeciphered.
- **Question:** one sentence.
- **Closest earlier test:** ID from HYPOTHESES.md, and what is different here.
- **Data:** which tier, which half, how many queries and tablets you expect. What have you already seen of it?
- **The number that decides:** one number, and what it is compared with.
- **Success if:** for example, the lower end of the 95% interval of the gain is above 0.
- **Failure if:** what result would count against the idea. Anything between success and failure is *not proven*.
- **Who counts:** every rule and constant that decides which queries qualify and how a case is scored. A reader with this plan and the data, without your code, should reach your counts.
- **What this test can detect:** the smallest gain that would matter, and the chance that this test succeeds if the true gain is the size you expect, half of it, and a third of it. Say how you worked it out. If the chance is low, use more data or ask a narrower question.
- **Controls:** for joins: strangers; copies, including hard copies. For other tracks: the simplest rule, shuffled answers. Also anything else that could explain the signal.
- **Leaks:** how the answer could slip in, and how you check it.
- **Variants:** how many you will try, and how you choose one.

## Changes to the rule

Date, change, reason, and whether you had seen any result. Write "none" if there were none.

## Result

- Number, 95% interval by tablet, queries, tablets, removed queries.
- Controls.
- Variants tried.
- Verdict: holds | fails | not proven | exploratory. If the test could hardly have seen the effect, a miss is *not proven*, not *fails*.
- Weak points.
- Commands to repeat it: `python verify.py <ID>`, and what else is needed.

## Sources used

Data, code, models, articles, books. Write "none" if there were none.
