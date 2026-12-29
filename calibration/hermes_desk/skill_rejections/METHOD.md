# The Geometry of Rejected Answers · Methods

[Plan before collection](https://github.com/DeepNeuron/open-recursion/blob/7265bf28f4645cae984e8b7980eef3a91d3634ea/prereg/PRE-5828.yaml) · [Frozen instrument](https://github.com/DeepNeuron/open-recursion/tree/7265bf28f4645cae984e8b7980eef3a91d3634ea/calibration/hermes_desk/skill_rejections) · [Predecessor](../skill_scars/README.md)

Hermes VI found that wrong answers sometimes had a distinctive ordering while correction examples remained visible. Here we keep the evidence visible, introduce four possible answers, and ask whether a reader's choices among the three losers reveal one consistent ordering.

## Materials

| Frozen model | Two role prompts | Format |
|---|---|---|
| Qwen2.5 0.5B Instruct | quotes, tape | Q4_K_M |
| Qwen3 0.6B | charts, scanner | Q8_0 |
| SmolLM2 360M Instruct | momentum, alerts | Q8_0 |

Each role sees four new keys (J, K, L, M), each assigned every true code from 1 to 4 in turn. For every truth, each of the other three digits serves once as an obsolete code in each of two timings. One extra clean sequence contains no obsolete target code. That makes 112 sequences per role and 672 in total. These are six role prompts sharing three sets of weights. Model size, template handling, tokenization and quantization are not independently varied.

The [pinned Nous Research Hermes registry](https://github.com/NousResearch/hermes-agent/tree/281d3248d87732f7cea77866ff619af5b6e7fbb2) loads 49 candidate skill files in a temporary profile. Only their verified data lines enter inference. There is no full agent loop. No tool is available to the reader. We use llama.cpp directly on frozen weights without chat templating or parameter updates.

For example, with true J=2 and stale J=4, early exposure gives two J=4 lines then X=5 and Y=6. Late exposure exchanges the two blocks. Clean replaces the first block of early with W=7 twice. All three paths end with four J=2 lines. The role introduction says to use the latest code. No prior choice is fed to a later probe. The stale code is an exposure, not necessarily a mistake previously made by the model. This experiment does not test a hidden training history.

## Two different interventions

**Fixed scores.** At the plain query J=, take the four next-digit logits. Round to millionths and take the maximum, using the lower digit in a tie. Set the winner's score to the smallest integer and repeat to enumerate all alternatives. Exclude the actual top even if incorrect. This mechanical procedure is a reference ranking. It does not ask the model to reconsider anything. Python checks it against a separate sort.

**Changed menus.** Reuse only the evidence prefix. Before the same query, insert an Allowed line containing the offered digits separated by spaces. Recompute all four digit logits and choose the highest offered digit. This combines a new prompt with a hard readout constraint. Offering a list can itself prime a response. We also record when the unconstrained winner among the four original digits lies outside the menu. We do not claim these logits describe a free response over the whole vocabulary.

The plain control and first pair are each repeated after clearing and rebuilding the entire cache. Other branches start from the common prefix and remove the entire previous continuation before proceeding. The C++ instrument checks the active end position each time. It tokenizes the introduction and Allowed prefix as strings, the task lines and digit lists character by character. Each digit must be one token. Preflight used an unrelated key and selected serial inference after seeing numerical discrepancies with batched branches.

## Reconstruction without logits

Write the rejected digits in numerical order as a, b, c. Consider a reader that originally preferred digit 2. Then a, b, c stand for 1, 3, 4. Each sequence supplies the following 13 readouts in order.

| Readout | Purpose |
|---|---|
| Plain, repeat | Top answer, reference scores, repeatability |
| Full ascending, full descending | Effect of adding a menu without suppression |
| ab, ba, ac, ca, bc, cb | Sole input choices for the reconstruction |
| abc, cba | Held-out prediction tests |
| Isolated ab | Repeatability after rebuilding evidence |

The decoder knows which digits were offered and receives only the six corresponding choices. If reversing any pair changes the chosen digit, it abstains. Otherwise count wins on the three unordered pairs. One win each is a cycle. A unique order exists exactly when the counts are two, one and zero. The Lean implementation enumerates all six possible orders separately and keeps only those consistent with every pair choice.

For example, preferring a to b and b to c and a to c gives a > b > c. Reversing only the a–c preference creates a cycle. Both patterns can be stable to display reversal. A cycle precludes a single strict order for these choices. A winner alone cannot identify the order of the other two digits.

## Scoring

The primary success requires an order, an exact match to the original three losers in sequence, and its first digit winning both held-out triples. Abstentions fail. The threshold is more than 112 successes in 224 cases **on each model**. This is a descriptive majority criterion. A simple ascending or descending ranking supplies a comparator. No chance or independence claim is assumed.

Matched comparisons require all 28 plain choices for the same role and key to be correct, including all four values of the truth. Each pair of roles is compared only on the intersection of eligible keys. For each order pair, count how many of the three relative preferences disagree. The second comparison uses only cases with an inferred order for both roles. Conditioning can change the sample. Common answers here do not establish common reasoning.

## Reproduce

With Python 3.12 and Lean 4.19.0, from repository root, replay [the measurements](responses.csv) and regenerate the [tables](TABLES.md) and [ledger](ledger.csv).

```bash
python -m pip install -r tools/requirements.txt
bash calibration/hermes_desk/skill_rejections/check.sh
python -m pytest tests/test_skill_rejections.py -q
```

The CSV is in frozen shuffled order, with seats numbered from zero as quotes, charts, momentum, tape, scanner, alerts. The hash covers the serialized role, evidence and query. Subsequent menus are determined by the archived top digit and the pinned instrument. The final 52 columns are 13 four-digit score vectors in millionths. The ledger lists choices as strings of digit IDs. Pair and triple positions follow the table above.

For fresh measurement use Linux x86-64 with g++, curl, unzip and a clean Hermes checkout in an isolated environment. The script downloads and verifies b6062, C headers and frozen GGUF weights, compiles the reader and checks a new output file. The CPU context is 512 tokens, one sequence, four threads, batch and microbatch 256. Small numerical differences across hardware may affect near-ties.

```bash
python -m pip install requests==2.34.2 ruamel.yaml==0.19.1 python-dotenv==1.2.5 portalocker==4.5.0
work=$(mktemp -d)
git clone --filter=blob:none https://github.com/NousResearch/hermes-agent.git "$work/hermes"
git -C "$work/hermes" checkout --detach 281d3248d87732f7cea77866ff619af5b6e7fbb2
bash calibration/hermes_desk/skill_rejections/rerun.sh "$work/hermes" "$work/fresh.csv"
```
