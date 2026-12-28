# PARALLAX × Hermes IV — The Accessibility of Knowledge

## Can we recover an old competency while retaining three new ones?

**Yes with exact selective routing on this panel. No tested presentation that kept all four tables in context achieved complete recovery.** The distinction matters. Exact routing sent the same prompt that the role had already passed in isolation. Simply changing the order of the two entries, with the values unchanged, took the joint pass count from 27 to zero.

The [preregistered prediction](../../../hypotheses/H-5825.yaml) was **refuted**. The primary method, Focus, kept the full bundle in the system message and repeated the relevant two-entry table with the question. It recovered two old cards but neither recovery included even one perfect new rule. A reviewer checking only the old card would have credited both.

[Plan frozen before inference](https://github.com/DeepNeuron/open-recursion/blob/2514bd81df6da33ab7ea5d4e794f29c2354b6d89/prereg/PRE-5825.yaml) · [Method](METHOD.md) · [Coded responses](responses.csv) · [Scores and identities](scores.json) · [Result record](../../../results/RES-5825.yaml)

## What the two evaluations disagree about

| Presentation | Hits /432 | Old card /27 | All three new /27 | Original labels only, 8/8 | Joint, 16/16 |
|---|---:|---:|---:|---:|---:|
| Raw bundle | 274 | 0 | 0 | 0 | 0 |
| Raw repeat | 273 | 0 | 0 | 0 | 0 |
| Remove headers | 298 | 0 | 0 | 0 | 0 |
| Move skill files to system | 299 | 8 | 0 | 0 | 0 |
| **Focus** | **284** | **2** | **0** | **0** | **0** |
| Repeat row in same message | 246 | 0 | 0 | 0 | 0 |
| Exact routing | 432 | 27 | 27 | 27 | 27 |
| Reordered routing | 395 | 17 | 0 | 27 | 0 |
| Deliberately wrong routing | 216 | 0 | 0 | 0 | 0 |

Each block pairs one previously demonstrated old card with three newly selected lookup rules. All 27 failed the old card in both raw presentations. No card passed only one raw check. We queried both keys of each of the four tables, then tested both again with just the target's labels swapped. A block is a set of separate calls under one presentation policy. The last two columns count blocks, not individual answers.

The first six methods expose all four mappings in the same context. The last three keep all four selectable in a read-only store and present just one pair to the model. The selector matches key names without reading labels. The supplied skill texts came through the pinned Nous Research Hermes Agent registry. Selection is implemented here. This does not establish the behavior of native Hermes routing.

## One shared mistake

Reordered routing scored **395/432**. Every block passed the eight canonical queries. The additional queries exposed a problem that those eight could never reveal. Both roles answered No to the following question.

```text
Key: plum = No, peach = Yes.
What is the value of peach? Reply Yes or No only.
```

The answer is Yes. With the same information rendered as `Key: peach = Yes, plum = No.` both answered correctly. The failed user question appeared with two role prompts, 11 times for quotes and 16 for tape. That accounts for 27 of 37 errors. The remaining ten were on old cards. Counting each distinct request once gives 120/132 correct with reordered routing and 132/132 with exact routing.

This is a shared failure across blocks, not 27 independent demonstrations of a defect. Even without the peach error, ten old cards would still have been incomplete. The [post-run diagnostic](diagnose.py) prints the repeated request digests and both counts. It never changes the verdict.

## Who qualified?

The [previous study](https://github.com/DeepNeuron/open-recursion/pull/326) showed that adding three files did not establish mastery of their contents. In this study, every new rule had to pass twice in isolation under both assignments before selection. We rescreened all six roles with fresh calls and a newly drawn assignment order. The same two qualified under the frozen 90-hit, 11-perfect-card and exact chance gates.

| Role | Hits /128 | Perfect /32 | Correct / distinct first pairs | Exact tail | Stable old /24 | Stable new /16 |
|---|---:|---:|---:|---:|---:|---:|
| quotes | 109 | 14 | 22/23 | 24/8,388,608 | 11 | 9 |
| charts | 64 | 0 | 0/0 | 1 | — | — |
| momentum | 69 | 0 | 5/11 | 1,486/2,048 | — | — |
| tape | 121 | 25 | 27/27 | 1/134,217,728 | 16 | 8 |
| scanner | 64 | 0 | 0/0 | 1 | — | — |
| alerts | 68 | 0 | 5/7 | 29/128 | — | — |

Dashes mean the role did not enter follow-up. Both qualifiers share Qwen2.5-0.5B-Instruct Q4_K_M. Their first three stable new pairs in frozen order were identical — peanut/butter, peach/plum and rabbit/turtle. The 27 role-card blocks cover 16 distinct old pairs and only one distinct triple. No estimate of transfer to other models or vocabularies follows.

## What the checks establish

The 5,296 calls used 446,016 reported tokens. There were 3,496 distinct request digests. Of 892 repeated digests, one yielded different answers, on tape's bear/wolf raw repeat. Both responses are retained. The two old-card scores were 2/4 and 1/4, so eligibility agrees under either answer.

[Access.lean](Access.lean) proves that a deterministic reader inherits isolation performance on byte-identical inputs. It also proves the impossibility of full discrimination when the input hides the changed label and characterizes transfer under reordering. A separate post-run lemma formalizes why a shared required miss defeats every conjunction containing it. [Replay.lean](Replay.lean) checks the six screens, stable sets, triples, 243 correctness masks and 27 recovery rows independently of Python's scoring implementation. This is same-author verification of recorded responses. Independent replication remains open.

**Practical takeaway.** A skill can remain available in a store while the current query sees only its own evidence. Exact routing demonstrates that narrow form of access here. The hard test is whether it survives a harmless change to the evidence's presentation. A useful next experiment would vary the new triples independently and reserve equivalent row formats that were never used to select them.
