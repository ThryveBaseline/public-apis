# ORGANON: a discovery engine built from different kinds of reasoning

**Status: ORGANON-01 is finished. Results are in `RESULTS.md`.** Five of
ten predictions failed, three held and two could not be tested. The engine
without a language model solved little and claimed nothing. A
language-model agent with a code sandbox solved 22 of 24 deliveries, and
its two runs shared their one failure. `PREREG.md` holds the predictions
as registered.

## The question

TEAM-01 (`../team01/`) found that adding members of the same kind to a
strong team mostly repeats the team's shared errors. Voting cannot fix an
error that every voter makes.

Discovery differs from voting in one way that matters: a claim about a
mechanism can be **checked by experiment**. So this program asks whether
the limit can be passed by three things together.

1. Reasoning of **different kinds**, whose failures need not coincide.
2. An **executable checker**: experiments on the world itself.
3. A **detector of insufficiency** that says when the current kind of
   reasoning is not enough, and what kind of failure it is.

## The bench

A world is a black box (`CONTRACT.md`). A discoverer gets controls it may
set within a lab range, noisy readings, a budget of experiments, free logs
recorded under the world's own policy, a story and some claims from earlier
investigators. Some claims are false. Some logs are confounded.

It must hand in a predictor, answers about structure, a control plan and a
declaration. Half the test lies in a wider deployment range where no
experiment was allowed. A mechanism should hold there. A fitted curve need
not.

## The engine

`organon.py` contains no language model. It assembles these parts.

| Kind of reasoning | What it does here |
|---|---|
| Experimental design | Three sorts of run: away from the edges deployment will cross, into those edges, and anywhere. Replicates measure the noise. A reserve is kept for verification on runs no fit has seen. |
| Symbolic and mathematical | Laws are sums of products of simple shapes with fitted parameters, selected under four different biases and compared by a criterion that charges for every parameter. Product laws, rational laws and an evolutionary search over term structures are added on demand. |
| State and memory | History features of the controls with fitted rates. |
| Feedback | The step from one reading to the next as a law, tuned on free runs from a history. |
| Hidden causes | A gain or an offset drawn per episode, inferred from the first half of a run. |
| Causal | Logs are pooled only if a law fitted to experiments also explains them and knowing the source does not help. |
| Criticism | Honest residuals against the noise floor, with the floor's own uncertainty. The misfit's signature: does it follow the controls, the history, or the episode? |
| Evolutionary search | Over term structures, when greedy selection stalls. |
| Verification | The two claims of contract section 8, from cautious error estimates. |
| Transferable knowledge | A class and a form, kept only when they passed their own checks, reused on a related world and judged again there. |

**How it notices that its thinking is insufficient.** Three alarms, each
with a different meaning.

- *Misfit beyond noise.* The model disagrees with experiments. The
  signature of the disagreement picks the next kind: misfit that follows
  history calls for state, misfit that persists through an episode calls
  for a hidden cause, misfit that follows the controls calls for a richer
  form.
- *Edge failure.* A law fitted away from the edge of the lab range fails on
  runs into it. The form is wrong even though the fit is good.
- *Refits part ways.* Laws fitted to different parts of the data agree in
  the lab and disagree in the deployment range. The data do not identify
  the answer there. The engine then withholds the outside claim as
  `not_identified`. The other lab asked for this distinction in review.

## Run it

```
python3 -s -P bench.py validate examples/example_static.py
python3 -s -P run_arms.py examples/example_static.py full 0
python3 -s -P run_arms.py examples/example_dynamic.py random_ops 0
python3 -s -P transfer.py examples/example_static.py 0.25
```

Numpy and the standard library only. No provider is called.

## Files

| File | What it is |
|---|---|
| `CONTRACT.md` | The world contract, version 1.1. |
| `bench.py` | The budgeted lab, the scoring and the world validator. |
| `organon.py`, `sr.py` | The engine and its symbolic kinds. |
| `run_arms.py` | Runs an arm on a world and scores it. Agents are scored by the same routine. |
| `transfer.py` | The transfer test on a world's variant. |
| `hybrid_prepare.py` | The engine's half of the hybrid arm. |
| `server.py`, `client.py`, `AGENT_BRIEF.md` | How a language-model agent meets a world it cannot read. |
| `PREREG.md`, `FREEZE.sha256` | The registration and the frozen hashes. |
| `dev/` | The author's development worlds and their record. |
| `examples/` | Two dull worlds that show the interface. |

## What is already known, and what this adds

Much of the engine is assembled from published ideas.

- Searching over model structures with a critic in the loop is Box's loop
  and the Automatic Statistician. Statistical model criticism goes back to
  posterior predictive checks.
- Sparse selection of terms is in the line of SINDy. Evolutionary search
  for equations goes back to Schmidt and Lipson and is mature in PySR.
- Testing logs before pooling them with experiments follows work on
  combining observational and experimental data.
- Interactive discovery benchmarks exist. Several report that language-model
  agents design experiments poorly and that structure, not data, is the
  bottleneck.
- A recent preprint reports that adaptive, model-driven experiment choice
  can hide a model's own error, and that an adequacy test fired far more
  often under random designs. That is why the engine's runs are random
  sequences and never chosen to suit its current model. Only the share of
  runs sent to the edge of the lab range changes when an alarm fires.

A literature search for this program found no measurement of the following.
The search read search records, not full texts, and several 2026 items are
known from one summary only. "Not found" is the claim, not "does not exist".

1. How well a sufficiency flag from a non-language engine is calibrated on
   worlds written by authors who never saw the engine.
2. Whether such an engine and a language-model agent fail on different
   worlds more than two language-model agents do.
3. A language model called only when a detector fires, compared at equal
   budget with either alone.
4. How often a misfit signature points to the right kind of repair.

`PREREG.md` registers predictions on the first, second and fourth, and
reports the third without one.

## Rules of the program

- No provider is called and nothing is spent.
- Worlds used for confirmation are written by authors who have not seen
  the engine. The engine is frozen by hash before any such world is opened.
- Expectations are written before a run. Failures are kept.
- Development worlds prove nothing and are labelled as such.

## Sources

Search records only; see the caveat above.

- [BoxingGym](https://arxiv.org/abs/2501.01540), [NewtonBench](https://arxiv.org/abs/2510.07172), [DiscoveryWorld](https://neurips.cc/virtual/2024/poster/97607), [Gravity-Bench](https://proceedings.mlr.press/v267/koblischke25a.html), [LLM-SRBench](https://proceedings.mlr.press/v267/shojaee25a.html)
- [Automatic Statistician, structure search](https://proceedings.mlr.press/v28/duvenaud13.html), [statistical model criticism](https://proceedings.neurips.cc/paper/2015/hash/0fcbc61acd0479dc77e3cccc0f5ffca7-Abstract.html), [Box's loop](https://ui.adsabs.harvard.edu/abs/2014AnRSA...1..203B), [posterior predictive assessment](https://www.cs.columbia.edu/~blei/fogm/2023F/readings/GelmanMengStern1996.pdf), [automated model discovery with language models](https://proceedings.mlr.press/v235/li24v.html), [CriticAL](https://arxiv.org/abs/2411.06590v1)
- [Schmidt and Lipson 2009](https://faculty.washington.edu/morgansn/pmwiki/uploads/Site/schmidt-science2009.pdf), [SINDy](https://pmc.ncbi.nlm.nih.gov/articles/PMC4839439), [AI Feynman](https://pmc.ncbi.nlm.nih.gov/articles/PMC7159912), [Bayesian machine scientist](https://arxiv.org/pdf/2004.12157), [PySR](https://arxiv.org/abs/2305.01582), [AI Descartes](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10097814/), [BACON](https://ijcai.org/proceedings/1977/77)
- [Robot scientist Adam](https://research.aber.ac.uk/en/publications/the-automation-of-science/), [AutoRA](https://joss.theoj.org/papers/10.21105/joss.06839), [FunSearch](https://pmc.ncbi.nlm.nih.gov/articles/PMC10794145), [AlphaEvolve](https://arxiv.org/abs/2506.13131), [Model Discovery Agent (single-source preprint)](https://arxiv.org/pdf/2608.09696)
- [Algorithm selection, Rice 1976](https://docs.lib.purdue.edu/cstech/99), [DreamCoder](https://dspace.mit.edu/handle/1721.1/145949), [Hybrid-SINDy](https://pmc.ncbi.nlm.nih.gov/articles/PMC6451978), [model discrepancy, Kennedy and O'Hagan](https://ideas.repec.org/a/bla/jorssb/v63y2001i3p425-464.html), [Adaptive Experimentation Can Hide Model Error (single-source preprint)](https://arxiv.org/pdf/2611.07529v1), [correlated errors across language models](https://proceedings.mlr.press/v267/kim25e.html)
- [Causal inference and data fusion](https://pmc.ncbi.nlm.nih.gov/articles/PMC4941504), [removing hidden confounding with experimental grounding](https://papers.nips.cc/paper/2018/hash/566f0ea4f6c2e947f36795c8f58ba901-Abstract.html), [falsification before extrapolation](https://neurips.cc/virtual/2022/poster/54677), [test-then-pool](https://academic.oup.com/jrsssb/article/85/3/575/7109328)
