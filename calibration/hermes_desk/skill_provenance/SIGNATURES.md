# What would count as a training-history signature?

A model can give the same answer today after two different learning histories. A more discriminating question is whether those histories predict *what changes next*. This note uses “trace” for a measurable dependence on prior exposure. A “scar” in the narrower sense would also require a persistent impairment relative to a matched control. Neither term implies subjective experience.

## Evidence from controlled studies

| Mechanism and evidence | What it can tell us | What remains open |
|---|---|---|
| **Early impairment.** [Achille, Rovere & Soatto, Critical Learning Periods in Deep Neural Networks](https://arxiv.org/abs/1711.08856) temporarily degraded visual inputs. The timing and duration of the deficit affected later performance. A vertical-flip control recovered. | An early intervention can leave a selective, measurable cost after the intervention ends. | These are vision experiments. The result does not establish an equivalent critical period for language. |
| **A negative result.** [Constantinescu et al., TACL 2025](https://aclanthology.org/2025.tacl-1.5/) delayed exposure to a second language. In their language models the predicted critical period did not appear automatically. A regularizer that reduced plasticity could induce it. | Timing alone need not create an enduring disadvantage. | Other learning settings or mechanisms can behave differently. |
| **Pretraining trajectories.** [Lesci et al., ACL 2024](https://aclanthology.org/2024.acl-long.834/) used difference-in-differences to estimate the effect of seeing specific examples across Pythia checkpoints. Data order and learning rate mattered. | Exposure profiles across model sizes can have predictive value. | The counterfactual is estimated under assumptions. Predicting memorization strength is a different task from decoding a hidden order. |
| **Forgetting.** [H. Chang et al., NeurIPS 2024](https://proceedings.neurips.cc/paper_files/paper/2024/hash/6fdf57c71bc1f1ee29014b8dc52e723f-Abstract-Conference.html) reported faster forgetting in language models trained with duplicated data. They measured memorization and generalization of facts. | A later loss can be a measurable cost of how data was presented. | Repetition and schedule need to be controlled before attributing a cost specifically to exposure timing. |
| **Pretraining order.** [Fabre et al., ICML 2026](https://proceedings.mlr.press/v306/fabre26a.html) compared temporally ordered and shuffled pretraining of 6B models. The temporal distribution of factual performance differed even where general evaluation looked similar. | A time-stratified probe can reveal information that a general score misses. | Recency and repetition are candidate mechanisms. A temporal profile alone does not uniquely identify a corpus. |
| **Resistance to later change.** [Feng et al., 2026 preprint](https://arxiv.org/abs/2605.12705) compared pretraining, capability acquisition and later fine-tuning. In 135M and 1B models, similar initial performance could precede different retention. Early exposure improved the retention tradeoff in the settings studied. | Match present performance and compare responses to the same later intervention. A useful trace can be protective. | The tested exposure ranges and scales are limited. This is not evidence that early exposure always helps. |
| **Relearning savings.** [Zhou, 2026 preprint](https://arxiv.org/abs/2610.22381) compared correct, control and competing bindings in Qwen2.5-1.5B. After partial forgetting, the previously learned bindings returned faster than controls under renewed exposure. | The response curve can preserve information about a specific association beyond current accuracy or vocabulary familiarity. | One model and synthetic associations under partial forgetting. The study does not show complete erasure followed by recovery. |
| **Difficulty of removal.** [Ebrahimpour Boroojeny, Wang & Chandrasekaran, 2026 preprint](https://arxiv.org/abs/2612.29954) found that knowledge introduced earlier and maintained during training resisted removal more strongly, even with comparable fit before removal. | Perturbation response can distinguish histories that appear similar at the endpoint. | The empirical protocol varied cumulative exposure across stages. The authors distinguish this from their idealized timing analysis. |

A simpler explanation needs its own control. [Lu et al., ACL 2022](https://aclanthology.org/2022.acl-long.556/) observed substantial effects of example order in the current prompt and limited portability of good orders across models. That phenomenon requires no hypothesis about persistent weight changes. It is the closest direct precedent for the visible-order part of Hermes V.

## A falsifiable standard

For a fixed probe family, let S be a score where higher is better. Compare histories H₁ and H₀ at baseline and after the same later challenge C. A useful contrast is

    Δ = (S after C − S before C) under H₁
      − (S after C − S before C) under H₀.

If baseline scores match, a negative Δ measures greater impairment on that challenge. A positive Δ may measure resilience. A single endpoint difference cannot distinguish those explanations. For relearning, compare recovery curves or the time to a fixed criterion, with a prespecified rule for cases that never reach it.

For a credible claim about *training* history, require all of the following.

1. **Known different histories.** Use documented matched checkpoints or randomized histories. Balance data volume, number of exposures, update budget, evaluation timing, initialization and optimizer conditions where relevant. State any remaining confounds. A decoder on unrelated models cannot isolate what they experienced.
2. **Removal of the cue.** Evaluate in a clean session with no previous transcript, external notes, retrieved examples, cache-dependent state or history-specific instructions. Match the immediate score or report the entire baseline distribution. Swapping external state between histories can locate a trace in that state.
3. **A common challenge and time horizon.** Check retention under interference, sensitivity to a later update, or relearning of a previously seen binding. Include several delays or later checkpoints. Report the horizon of the effect. Finite persistence cannot establish irreversibility.
4. **Specificity.** Include previously learned, equally familiar but never bound, and competing associations. Check unrelated competencies, alternate phrasings, held-out topics, repeat variation and model seeds. Match the probe family and look for effects that replicate beyond a single phrase.
5. **A limited claim.** A repeatable gap under a controlled exposure establishes a history effect for that intervention. Blind prediction alone supports discrimination among candidate histories. Many histories can be observationally equivalent. Neither result licenses recovery of an exact private training example or a claim of suffering.

## Where Hermes V sits

The original prompt is hidden from the decoder throughout. It is still visible to the responding model in the direct condition. Carry removes the original prompt but transmits a two-answer record. Reset also replaces that record with the same true row for every history. This isolates a route for apparent persistence outside the weights.

The six roles use frozen models. They have no randomized pretraining histories, training updates or common downstream learning challenge. Even a perfect reconstruction score here could not establish a training scar. A more direct follow-up would compare already released, controlled checkpoints at matched initial fit and use independently specified later evaluations. No training machinery is included here.

## A concrete test for selective impairment

Consider matched runs from a shared initialization. One group encounters an initially misleading association early, the other encounters it late. Exchange the order of two equal-sized blocks, keep the complete data multiset fixed, then give both the same correction block and the same subsequent interference. Include a clean reference with no misleading association to measure harm in absolute terms. The clean reference alone cannot isolate order because its data differ.

Predeclare an acceptable baseline gap, the post-interference checkpoints and a smallest meaningful loss. Report all seeds, including runs outside the baseline tolerance. Do not select matching runs after observing their recovery. Compare the change on the corrected bindings with the change on unrelated bindings in each run, then compare that contrast between schedules. Count the reappearance of the specific old error separately from all other wrong answers. Use paired seeds as the replication unit.

If the earlier exposure group selectively returns to the old error at later checkpoints, exceeds the loss threshold relative to both controls, and replicates across seeds after the cue is gone, that would support a scar over the measured interval. Equal deterioration everywhere points to general instability. Faster recovery points to retained information. A difference that follows a swapped notebook locates the trace in the notebook. This is a proposed follow-up, outside PRE-5826.
