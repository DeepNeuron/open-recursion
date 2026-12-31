# LeanDuet VIII — The Geometry of Sovereign Understanding

**Sometimes a question should be asked before an answer is prepared.** One observer needs one of two instrument readings. It sends which reading it needs. The other replies with just that bit. They can agree on the answer while each retains two possibilities for the other’s private input. A simultaneous exchange cannot achieve this guarantee for the same task.

This study follows [VII](https://github.com/DeepNeuron/open-recursion/pull/425) but changes a crucial assumption. VII's two model states can be simulated from a known reset and complete action history. VIII begins with private inputs that the public history has not determined. Both parties know the task and protocol. Neither is assumed to know which of the other party's four local types is actual. All 16 combinations are possible. Local labels need no shared meaning.

## What is protected?

A deterministic conversation is a finite tree. At each node the designated speaker sends a function of its own type. The next node can depend on the whole prefix. Message alphabets can vary. Each leaf announces the exact common result. A simultaneous protocol instead sends two independently chosen local summaries to a fixed decoder.

For **each** input pair, fix the entire transcript, including the result, and fix the listener’s own type. There must be another possible type of the speaker. Apply the same requirement in reverse. The alternative must explain the *whole* conversation. It also explains every prefix.

This is a worst-case count of compatible possibilities. It permits learning some facts. Even with two compatible types, an uneven prior might give one almost all the probability. The guarantee excludes extra observations, correlations, timing, changing types, deviations from the protocol, and any public record outside the specified transcript. It concerns full reconstruction of the modeled input. It makes no claim about a mind, subjective experience or a deployed privacy system.

## The exact boundary

Write the task as a four-by-four table. Rows are the first party's possible types and columns the second party's. Define three tests.

- **A.** Every cell has another equal answer in its row and another in its column.
- **R.** Every row has an identical partner row across all four columns.
- **C.** Every column has an identical partner column across all four rows.

| Interface | Necessary and sufficient | Boolean tasks out of 65,536 |
|---|---|---:|
| Only the final answer is observed | A | 512 |
| Finite public conversation | A and (R or C) | 248 |
| Simultaneous local summaries | R and C | 104 |

The first line checks a hypothetical answer supplied directly. It grants no method for computing that answer. The equivalences hold for arbitrary answer types. Counts concern Boolean tables only.

**Why unbounded conversational depth cannot help.** Ignore constant opening messages. The first informative message cannot isolate any type, since a later reply cannot erase what the listener already knows. Four types must therefore split into two pairs. Each speaker type now has exactly one possible alternative, independent of the listener. Those two types must yield the same answer for every listener input. That gives R or C. For simultaneous messages the same reasoning applies on both sides.

**Construction.** If R holds, send a label for the relevant row profile. The second participant returns its entry in that row. A protects the responder and R protects the requester. With C, reverse the roles. If both R and C hold, send both profile labels simultaneously. With four types each nonconstant label or reply has only two possible values. Any feasible dialogue thus has a realization with at most two one-bit messages. The proof concerns logical values and assumes the codebook is already shared.

## Three ways an intuitive answer fails

| Task | Result |
|---|---|
| The requester selects the low or high bit of the responder's input using its own high bit. | Dialogue succeeds. A fixed response prepared for both questions must distinguish all four responder inputs. |
| Row i returns 1 on columns i and i+1 modulo four. | Every row and column contains two zeros and two ones. No two rows or columns coincide. The answer alone leaves alternatives, yet no permissible first informative message exists. |
| Run the selector and then ask for the opposite reading of the same input. | Each request works in isolation. Their two answers identify the complete responder input, regardless of the protocol. |

Repetition of the same *task* can also be hazardous. Consider AND of the two high bits. The requester sends its high bit. The responder usually sends its high bit. When the requester's bit is zero, the result is already false. One implementation still sends the high bit, while another sends the low bit on that branch. Both exchanges separately leave a companion for each type. Retaining both exposes the responder on the zero branch. Reusing the exact same record instead adds no distinction.

## Can we certify a whole menu by testing pairs?

**Yes, for four types per side.** For any collection of tasks with a common answer type, there is one qualifying conversation from which all answers can be read if and only if every pair admits a qualifying conversation together. Include self-pairs to test individual tasks. Different pairs may have used different protocols. The conclusion is existence of a common replacement, not permission to concatenate them. Queries into the resulting answer vector are local. A public query choice that reveals private information would need its own analysis.

The key is uniqueness of a partner for every nonconstant four-type partition without singletons. Pairwise agreement of partners then gives a common partner for all tasks on each row and column separately. If two tasks force conflicting row partners, each must vary across columns and they must share column partners. A conflict on the other axis would force each member of that second pair to align with the first pair's column partners, a contradiction. See the lemmas crossing, clash_pair and menu.

In the Boolean supplement, **3,532 of 30,628** unordered distinct pairs of individually feasible tasks work together. The compatibility graph has **45 maximal menus**, each containing **16 tasks**. We compared maximal cliques from a fresh recursive search of every task pair with all two-stage partitions of the input table. Each maximal menu passed a further joint search. This supplementary analysis followed the registered census.

**The theorem depends on input size.** With eight types, let each side have three bits. Task i asks whether their bits at position i agree. For any two tasks they can exchange those two bits, leaving the third unknown. With all three answers, either party knows its own bits and can infer the entire other input. The Lean example gives a witness at eight. No minimal counterexample size is claimed.

## A BRIDGE and CYBERAN interpretation

A CYBERAN message may encode a task-relevant class while the parties retain their own native representations. BRIDGE can test which alternative accounts still fit a transcript, from each party's perspective. For a new question, specify the old evidence, eligible actions, intended result and who can observe it. Recompute the joint possibilities before releasing another answer. An incompatible request can be declined, narrowed or referred for review. Refusal and request selection must be modeled as messages if they are visible. A record already released cannot be withdrawn by choosing a better protocol later.

## Replay

Run `bash research/leanduet008/check.sh` from the root using Lean 4.19.0 with Std, Python 3.12, Bash and cmp. The single [Lean file](Sovereign.lean) also runs directly.

- Lean checks the equivalences dialogue and simultaneous, the joint menu theorem, and the example obstructions. All 28 printed axiom reports use at most standard Lean axioms. The executable search and counts are separate computational checks.
- [audit.py](audit.py) compares the tests with recursive search and independent simultaneous partition generation. The search rejects singleton branches. Every useful split has two pairs. A larger alphabet cannot add another admissible split. Constant messages can be skipped.
- [menus.py](menus.py) checks the supplementary graph calculation. [Regression tests](../../tests/test_leanduet008.py) include restricted prior support and transcript accumulation.
- [Registration](../../prereg/PRE-9468.yaml) covers the census and task criteria. [Results](../../results/RES-9468.yaml) distinguish the later menu findings. Analytic predictions came first. These are same-author checks with independent implementations, pending replication.

No training, interaction with live agents or changes to operational authority.
