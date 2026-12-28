# DecisionBench RC1
python3 generate.py 20261224 1200 > cases.jsonl     # labels from oracle.py
python3 handcases.py > hand.jsonl                   # 24 hand-labelled cases (labels under "hand")
node adapter-core.mjs < cases.jsonl > pred.jsonl    # reference code
python3 score.py cases.jsonl pred.jsonl             # or: python3 score.py hand.jsonl pred.jsonl hand
node metamorphic.mjs < cases.jsonl                  # order and duplicate invariants
node --max-old-space-size=6000 scaling.mjs
See research/flagship/DECISIONBENCH_SPECIFICATION.md.
