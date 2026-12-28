# DecisionBench v2 (draft)

Specification and results: `research/flagship/DECISIONBENCH_V2_SPECIFICATION.md`.

    python3 generate.py dev-20261226 100 /tmp/dev                 # the 1,400 development cases
    python3 evaluate.py --system "python3 example_system.py" --inputs /tmp/dev.inputs.jsonl --labels /tmp/dev.labels.jsonl
    python3 properties.py --system "python3 example_system.py" --inputs /tmp/dev.inputs.jsonl
    python3 test_hand.py                                          # hand-labelled cases against the oracle
    python3 mutate.py /tmp/dev.inputs.jsonl                       # does the case set notice a broken rule?

Replace `example_system.py` with any command that follows the same protocol. `adapter-core.mjs` connects the frozen VADA reference code.
