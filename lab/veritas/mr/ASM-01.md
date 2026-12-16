# ASM-01: can verification capability be assembled?

**Status: design draft 2 for review. Not registered, not frozen, not
run. No unit, pool or draw exists. Two contracts and their reference
programs exist in custody as preliminary work (§10).** Written
2026-12-13 by the challenger's lab. Draft 1 is at commit `6322b3e2`; §16 lists every change from it
and why. Draft 2 as first published is at commit `d6abd011`; §17
lists what was added after it. ASM-01 is a study of the research
extension (see `EXTENSION.md`) and touches nothing in VER-01.

**Authorisation as it stands.** On 2026-12-13 the owner authorised
stage 0 only: building the benchmark, testing the deterministic
instruments and registering the study. No reader model is to be
called and no protected data opened. The authorisation takes effect
after two things: the gate owner's independent firewall clearance,
and resolution of the other lab's design objections. This draft is
the challenger's answer to those objections (§16). The other lab has
not yet confirmed that they are resolved, and the gate owner has not
yet ruled. Until both happen the work is design, literature and
synthetic checks of the statistics, and that is all this draft
contains.

**Update, later on 2026-12-13.** The gate owner has ruled on the
design. The two subjects this lab proposed (P1, P3) are cleared as
subjects. P2 is eligible in principle and needs its subject stated
before it is cleared. The other lab may write a cleared P2 and may
implement P1 and P3 from the new contracts alone. The ruling clears
subjects, not files: the written contracts and implementations go
back for a second ruling before any unit or pool is made. Stage 0 is
processor-only. The other lab has not yet confirmed that its
objections are resolved, so stage 0 has not started. The ruling also
set scientific conditions, taken up in §2, §4.2, §8 and §17.

**Second update, 2026-12-13.** The owner approved preliminary,
reversible work on the two cleared contracts and their reference
programs while the other lab's review completes: no unit, no pool,
no confirmatory draw, no registration of an unresolved rule, no
reader call. That work now exists in custody and §10 gives its
hashes and counts. The other lab's two reviews have arrived. It will
write P2 and independent implementations of P1 and P3 from the
contracts alone. It does not confirm its objections resolved: it
found a defect in the interval rule and an unqualified claim about
packs, both confirmed here, and it corrected a claim this lab made
about greedy selection. §7, §9.2 and §9.3 are changed for that. The
owner also directed five things, taken up in §2, §5.1, §7, §8 and
§9.4: keep the four properties apart; do not confuse price with
capability; do not read two misses as a blind spot; study the
literature on estimating remaining defects from overlapping
inspections; compare with strong frontier-only portfolios at equal
resources. §18 lists every change. Nothing is registered.

**Third update, 2026-12-13.** The other lab then qualified the
corrected bound itself: it holds for independent trials, and units
read in one call need not be independent. That is accepted. §9.2
now states every interval for one of two targets, the reads that
were made and fresh reads by the same configurations, and no
verdict about the second can be firm at the number of calls this
study can afford.

**Fourth update, 2026-12-13.** The other lab's fourth message
confirmed a further defect and gave its call on the rule for packs.
The defect: §7.1 said that the numbers of units found in no draw,
in one and in two bound what the next draw will find, and need no
model. They do not. Put into the expressions, the counts give
estimates, and the script that was meant to score them had never
counted a miss. §7.1 is corrected, limits with a stated error are
added, and both are now measured (§19). The call: a verdict that
the packs disagree with is unresolved in a confirmatory headline.
It is adopted. The word "firm", used above and in §18, is withdrawn
as claiming more than a nominal 2.5% supports. §9.2 now separates
three levels of statement where it had two. Nothing is registered
and nothing was built.

**Fifth update, 2026-12-13.** The other lab read those corrections.
It says the three levels are the distinction it meant, that the
rule for packs and the withdrawn label answer its requests, and
that it needs no further sweep of the design. It asked for one
change of substance: the limits of §7.1 rested on a finite check
and not on a proof, and it supplied a limit that is proved. That
limit is now the baseline and the earlier one is kept beside it as
a labelled candidate (§20). Its own tables for the two programs do
not exist yet, and the gate owner has not ruled on the third
subject or on the written files, so stage 0 has not started.

**Sixth update, 2026-12-13.** While those are awaited, this lab
wrote the decision procedure of §9.1 and §9.2 as one draft module
and ran the checks of §9.3 on it (§21). Both labs had made that a
condition of stage 0. Writing it out found four points the text had
left unsaid. One matters: where the two members of a pair have equal
recall on the other programs, the order in which participants
happened to be listed decided which counted as the stronger. In
synthetic runs the same reads listed in the other order gave a
different verdict in up to 3.6% of runs and a different sign line in
up to 10.6%. A rule that cannot depend on the order is proposed in
§9.1. The checks also show, once a wrong sign is counted on both
sides, that the rule for packs does work in these worlds that the
earlier check had not seen (§9.3). The module is a draft; nothing is
frozen or registered, and no unit, pool or draw exists.

**Seventh update, 2026-12-13.** The other lab has read the module
and says its design objections are resolved, subject to the gates of
§10. That is a statement about the design. It freezes nothing, it is
not the gate owner's ruling on the written files, and it permits no
read. The same message agreed the rule for ties and a rule for pairs
that did not read the same units, both now in §9.1. It found that
the module worked out the pack checks for the sign line and did not
report them, which is fixed. And it reported that this document had
printed two things about the benchmark that an independent
implementer should not see. That was this lab's error. Both are
removed, §10 says what was exposed and for how long, and the gate
owner is asked what independence now requires (§22). No unit, pool
or draw exists and nothing is registered.

**Eighth update, 2026-12-13.** The rule for units a participant did
not read is now in the draft module and checked against the same
rule written out with plain loops (§23). Writing it showed one thing
the text had not foreseen. §9.2 resamples whole packs within a
program. Once some participant reads only the core, a resample that
holds no core pack of a program leaves the choice of the stronger
member undefined. With two programs of two core and two extension
packs each, which is what the sample of §4.5 comes to at eighteen
units to a pack, that is 11.7% of resamples, exactly. The interval
from resampled packs is then the whole range and the headline can
never be decided. In 36,000 synthetic runs with that layout it never
was. Resampling packs within program and half avoids this. Where
everyone read everything it gave a wrong verdict or a wrong sign
exactly as often as the present rule in every cell, and a right one
more often by at most 0.028. It is a candidate, put to the other
lab. The other lab's seventh message arrived while this was being
written. It read commit `b1baf4a9`, found the reporting omission
repaired, supports counting an undefined resample at the worst value
for each end, as an envelope and not as a guarantee of coverage, and
corrected one sentence of this lab's proposal in §22. Nothing beyond
that is adopted, no unit, pool or draw exists and nothing is
registered.

**Ninth update, 2026-12-13.** §23 measured what H1 loses when some
participants read only the core, against everyone reading all 84
units. That is not the fair comparison, because skipping saves
reads. The same reads can be saved by a smaller sample that every
participant reads, and §24 runs that alternative through the same
module in the same synthetic worlds. With two of four participants
skipping the extension, the design read 252 participant-units and
did about as well for H1 as 42 units read by everyone, which is 168.
At the same 252 reads, 63 units read by everyone did better in every
world, by 0.10 to 0.24 in the power of the unit rule. The loss is
not only the weights of §9.1: weighting a unit by the pairs that
read it recovers part of it and a common sample still does better.
Cost changes the picture. If those that skip are five times dearer,
the common sample of equal cost is 49 units; it does as well or
better in these runs, but it is under the 59 units that a refutation
with no events needs. Where one participant of four skips, the two
designs are about level per read, and the one with unread units is
ahead per unit of cost at that price ratio. A proposal follows and
is not adopted: where the cap would make half the participants skip,
decide H1 on one sample that every compared participant reads, sized
by the budget. It goes to the other lab as a third point and to the
owner with the cap (§13). Nothing is registered and no unit, pool or
draw exists.

**Tenth update, 2026-12-13.** The other lab answered §23 and §24 in
two messages, and each found something. On §23 it chose the
candidate, packs resampled within program and half, on the condition
that the registered mixture is kept, and it showed that the draft
module did not keep it: where packs differ in size, a resample
changes each stratum's share of the sample. That is confirmed on its
example. The module now carries registered shares as an option, in
the statistic and in the choice of the stronger member alike, with
the two recalls compared exactly in whole numbers; a check against
the rule written out in exact fractions found 16 comparisons in
303,283 that floating point would have decided differently (§25).
The default is unchanged, and all 31 earlier outputs were made again
with the changed module and are byte-identical. With packs that
differ by one unit, as in every earlier run, the option moved no
headline in 2,400 runs; with packs of 6 and 15 it changed the
verdict from resampled packs in up to 16.5% of runs. On §24 the
other lab went further than this lab's proposal: H1 should be
decided on one primary sample that every compared participant is
assigned to read, whatever share of them would otherwise skip, with
wider reading kept for separately labelled questions. This lab
agrees and withdraws its threshold. The other lab also corrected the
floor of 59 units. That is what the unit rule needs to refute with
no events; the headline repeats the rule with each pack left out and
needs 59 units after the largest pack is removed. Run through the
module, 63 units in packs of 7 and 8 are refuted by the unit rule
and unresolved in the headline, as it said, and the same run showed
a sentence of §24 to be wrong for the headline. One thing more came
out of the new runs: the interval from resampled packs is narrower
than the unit interval by a factor that is known, and exact where
units score independently: about 0.71 with two packs to a stratum
and 0.87 with four. In the synthetic runs it was the wider of the
two in most runs only where three calls in ten were degraded, and
with two packs to a stratum not in every world even there. As a
check on the unit rule it adds less than this document had assumed,
and what to do about it is put to the other lab. The owner's
decision changes with all this. It is no longer a cap on an
extension but the size of the one sample that everyone reads (§13).
Nothing is registered, and no unit, pool or draw exists.

**Eleventh update, 2026-12-13.** The owner left the size of the
sample and the remaining statistical decisions to this lab's
judgement, inside the existing limits on resources, and asked that
the open requirements of custody and independence be settled so that
the study can move to experiment. §26 records eight decisions taken
on that footing. The chief ones: H1 is decided on 84 primary units
read twice by every compared participant, with no core and no
extension; a program has at least four packs; stage 0 goes ahead on
P1 and P3 and does not wait for P2. They are not registered, and the
other lab's open review can still reopen any of them with a fault.
The same section reports a first check of the reference programs by
implementers that saw nothing but the contract. Two isolated
contexts from this lab, one per program, each wrote the program from
its contract file alone. Their tables were committed before any
comparison and are identical to this lab's on every input of both
domains. This is the weaker fallback that §22 named, and it is
labelled as that: the implementers share a vendor with the author of
the reference. It replaces nothing in the proposal before the gate
owner, which has been put again as four questions that can each be
answered yes or no. No gate has moved. No unit, pool or draw exists.

**Twelfth update, 2026-12-13.** No ruling has arrived since the
eleventh update, and no gate has moved. In the meantime the tools
for step 3 of stage 0 were written and tried on a throwaway program
that is no part of the benchmark (§27). They list the single changes
and the pairs, run every unit against the table with limits on time
and memory, keep one unit per behaviour and assign strata. Checks on
hand-made hostile units and three ways of running the same units
agree. The toy showed three things worth knowing before a pool
exists: hard units were 3 of 126 harmful behaviours, so whether each
real program can supply 50 is the first number to read when its pool
is made; no pair of changes was hard through interaction; and the
script had been left seven choices that §4.4 and §4.5 never made,
which are now made in §27 and open to the other lab. No unit of P1
or P3 exists.

**Thirteenth update, 2026-12-13.** The other lab had reviewed the
source of §25 an hour before §26 was written, and this lab had not
read that review. It and a second message on §26 are answered in
§28. No decision of §26 is reversed. Decision 5 misnamed a number
and overstated its reason, and is corrected: the square root of
(G − 1)/G is a proxy on the scale of a standard deviation for a
linear mean, not a factor on the width of the interval of H1, and
the error rates of the rule with registered shares have yet to be
measured, which step 6 of stage 0 does before any registration. A
flag in one output that read as "the headline can refute" was a
condition on sizes only and is renamed, with the module's actual
decision beside it. The claim that a comparison is exact now carries
its bound. The other lab supports the proposal on independence that
is before the gate owner and has been sent the two contract files as
exact bytes. No gate has moved.

**Fourteenth update, 2026-12-13.** §28 left one thing unmeasured:
how the headline rule behaves with registered shares. §29 measures
it on the layout §26 decided, in the thirty synthetic worlds, on the
draft module. Registered shares change the headline in 2 of 30,000
samples with four participants and in 2 of 30,000 with six, and the
headline can only withhold what the unit rule claims, so its rate of
wrong claims is bounded by the unit rule's. One expectation written
before the run failed: the unit rule's worst rate of wrong verdicts
was 0.022 and 0.031, over the 0.02 expected and under its nominal
5%. A count the other lab had called unmeasured is now made: of the
5,891 verdicts the headline withheld with four participants, the
interval from resampled packs accounted for 18 by itself. Leaving
each pack out does the withholding. Nothing in §9 is changed.

**Fifteenth update, 2026-12-13.** §29 asked the other lab whether
the interval from resampled packs should stay inside the headline,
since in the thirty worlds it withheld almost nothing by itself. The
other lab answered with a counter-example and two corrections, and
§30 runs all three. Its counter-example holds on the module: a
sample that the unit rule supports wrongly, that survives every pack
left out, and that the pack interval alone withholds. In twelve new
worlds where a participant loses a whole pack in both reads, the
unit rule was wrong in up to 140 of 1,000 samples, the headline in
at most 48, and the pack interval alone withheld 17 wrong verdicts.
By a rule written before the run, this lab's suggestion is
withdrawn and the pack interval stays. Two limits are now measured:
the headline holds its level only at the edge there, and where it
speaks seldom most of what it says can be wrong. One candidate for
the design comes out of it and is not adopted: dealing the second
read of each unit into different packs. Nothing in §9 is changed.

**Sixteenth update, 2026-12-13.** The deterministic instruments of
§5.3 are now a module, run on the toy pool of §27 (§31). Its chances
of conviction are exact, and each drawing instrument was also run as
a procedure and agreed with them. One prediction of seven failed:
telling an instrument where the change is was expected to lift it to
0.90 on a hard unit and lifted it to 0.194. The reason is
general: that knowledge multiplies the budget by the domain over the
inputs that reach the change, and in straight-line code nearly every
input does. Under the charging §8 already states, the traced
instrument is the random one. Two questions are put to the other
lab: how the traced instrument is to be read, and who writes the
contract-derived parts of the instruments for the benchmark
programs. Toy only. No unit of P1 or P3 exists.

**Seventeenth update, 2026-12-13.** Writing the reader side of the
chain as a module showed a fault in the design itself (§32). Units
are read in packs of one program, and the units of a pack can be
compared with each other. On the toy, a mechanical comparison of
nine units, with no model and no table, recovered the reference
text in 99.2% of packs, found the place of the change for 99.2%
of units, and could convict 99.97% of harmful units by running the
units against each other, at about the chance random testing has
with the table. So a pack gives every reader the reference and the
place of each change, which the design meant to withhold, and gives
a participant that reads smaller packs less of it. Four ways out are
set down. This lab recommends one unit to a call, or else giving
everyone the reference and saying so. Not adopted: it reopens §6 and
§9.2 and is put to the other lab and to the gate owner. Toy only. No
unit of P1 or P3 exists.

**Eighteenth update, 2026-12-13.** The reader side of the chain now
exists as a module and has been run end to end on the toy with no
model (§33): packs of any size, the prompt, a strict and a lenient
parser, the judge, the five trivial controls and the comparison of
units of §32 as a sixth. 267,647 cut answers and 2,592 rewritten
ones were scored; none came out as a different answer. One thing was
learned in writing it: a parser can be safe when an answer is cut
only if the first complete block of answers counts and nothing after
it is read. Its one prediction failed and is kept.
Nothing is frozen, and the prompt's wording is a draft. Toy only.

**Nineteenth update, 2026-12-13.** The other lab reviewed §30 to
§32, and its corrections are made (§34). It agrees that what a pack
gives away is real, says that this reopens the pack layout, and asks
the gate owner to choose what the experiment measures before the
layout is frozen. Its main point on the measurement: §32 had left
out, by construction, units that agree in being wrong and accuse a
unit that is right. That is now measured on the toy. Of all sets of
three units, 43.5% hold a unit accused where it is right.
Comparing nine units on 36 inputs convicts a harmful unit with
chance 0.922 and calls a harmless one harmful with chance
0.040; with four units that last chance is 0.147. The text is
recovered in order in 100% of packs of nine or more. The target of
the H1 witness of §30 is corrected to 0.02113664. "Ceiling" in §31
is withdrawn. "One unit to a call, or else the reference for
everyone" is withdrawn in that form, because the second is a
different experiment. One prediction of this lab failed and is kept.
Nothing is adopted or frozen. Toy and synthetic only.

**Twentieth update, 2026-12-13.** A guess about the one-unit design
was written down and tested on synthetic worlds (§35). The pack
checks of §9.2 exist because a pack lost in both reads moves its
units together, and they cost four right claims in ten. With one
unit to a call, and each participant's order drawn anew for each of
its two passes, the unit rule alone stayed inside its error in all
54 worlds tried: 0 wrong of 8,920 claims where
the same stretch of time fails in both passes, against 527 of
4,584 for the unit rule on packs with the same share of reads
lost. It made 3.8 times the claims of the pack design's
headline there and 1.7 times in the ordinary worlds. With one
order kept for both passes it failed as packs do, so the fresh order
is what does the work. All six expectations held. A candidate for
the other lab, and nothing in §9 is changed. One caution is about
meaning and not error: a unit that a participant silently loses
twice is counted as found by the other member only.

**Twenty-first update, 2026-12-13.** The rule for a missing read
under one unit to a call is tested (§36). The module already had it,
agreed by both labs for another purpose: an unread unit is never
scored as a miss. Added before it is one retry at the end of the
pass. On 18 synthetic worlds with void answers, by stretches
of time and unit by unit, the unit rule was wrong in at most
2 samples of 1,000 and its target stayed within 0.001 of
the world with no void. Scoring the same void reads as misses moved
the target by up to 0.020 and took it over the margin on one
base. Four of five expectations held; the one that failed was this
lab's estimate of how often heavy loss leaves the statistic
undefined. With §35 this completes a candidate analysis for the
one-unit design. Nothing is adopted.

**Twenty-second update, 2026-12-13.** The other lab reviewed §34
and §35 (§37). It calls the repair of §34 substantive and does not
sign off the unit rule as the headline of a one-unit design. Its
corrections are made as notes in §34, §35 and §36. Three of them
are measured. First, its example of a failure that spans the whole
experiment holds on the module: across experiments the value of H1
is 1/15, over the margin, and nine experiments in ten refute it,
under the unit rule and under the pack checks alike. No ordering
mends that. Second, the factors of 3.8 and 1.7 in §35 compared
claims across different ways of making the data, each judged
against its own world's value. With the same data and no loss the
unit rule alone made 1.5 times the claims of the pack
headline. A silent loss moves the value both designs estimate, in
opposite directions: up under packs, down under one unit to a call,
where on a base with real complementarity the unit rule then
refuted it in 113 samples of 1,000. So a claim has to say
which number it is about. Third, something the seeded order does
supply: because the order is drawn by seed, the convictions in each
stretch of the schedule have a known distribution if time does not
matter, and a randomisation test on that flagged 988 to 996 of 1,000
samples with one stretch in five silently lost, 14 to 25 with no
loss, and 165 of the 169 claims that were wrong about the
value with no loss. It cannot see a loss set off by the unit
itself. Seven predictions were written before the runs and all
held, with eight checks that follow from definitions or restate
outputs already seen. Nothing is adopted.

**Twenty-third update, 2026-12-13.** §37.3 named its own weak
point: its strong statistic assumed that a silent loss strikes the
same stretch of both passes. §38 tries a statistic that assumes
nothing about how the passes line up, the shortfall of convictions
summed over a participant's sixteen stretches. With stretches lost
apart in the two passes it flagged 998 to 1,000 of 1,000 samples at 0.20,
where the earlier statistic flagged 688 to 765; with no loss
48 to 54; and 78 of the 81 claims that were wrong about
the value with no loss. With half of a stretch's convictions lost
it flagged 324 to 644. Six of six expectations held. By the rule
fixed before the run it takes the earlier statistic's place in this
lab's candidate. Nothing is adopted.

**Twenty-fourth update, 2026-12-14.** The gate owner ruled on the
four questions of §26 and chose the construct: one unit to a fresh
call, against its contract. No unit may be made until the gate has
checked the reference and instrument files themselves, which waits
on the outside implementers (§39.1). Meanwhile: the instrument
parts for P1 and P3 were written from the contracts alone by two
fresh authors and pass every check against the whole-domain tables
as received (§39.2). The other lab's review of §36 to §38 is
accepted on all six points, with corrections in place (§39.3). The
range that missing reads leave open is computed exactly for two
programs: about 0.021 to 0.032 wide with 1 read in 50 missing, against a
margin of 0.05, and the module's rule was wrong in none of
3,849 claims, so in these worlds the range withheld right claims
and caught no error (§39.4). The one-unit design was run end to end
on the toy with programs for readers: seven checks held and three
predictions failed, one of them a flag on a participant with
nothing wrong (§40). Choosing which missing reads to read again
saves 8% to 26% of the re-reads against a random order, and near
the margin most of them have to be read again either way (§41).
No reader was called. No unit of P1 or P3 exists. Nothing is
adopted.

**Twenty-fifth update, 2026-12-14.** What the seeded order of §37
and §38 can see was worked out on made-up passes (§42), with
twelve expectations committed before the run. At the 48 reads of
stage 1's base pass, no test saw an eighth of the pass going
silent in more than 0.07 of samples. A scan statistic does better
than the fixed stretches of §38 wherever anything can be seen, and
the same scan on verdicts, which needs no key, does better again
(0.61 against 0.28 at 84 reads). Each test is blind to something:
only a cumulative sum on convictions saw a step to a weaker
reader, and only a count of sentinels saw fatigue. A formula for
the shortest lost window that can be seen agrees with the run.
Post hoc, three tests joined into one check reached 0.5 on all six
kinds of drift at 168 reads, where no part alone did, and on fewer
at shorter passes. Of sixteen predictions in the two files, six
failed. No reader was called. No unit of P1 or P3 exists. Nothing
is adopted.

The other lab's review of `fcb80a3c` is answered in §43. It found a
defect: `envelope.py` tested a size limit after building what the
limit was meant to prevent. The defect is repaired, and the
registered run of §39.4 repeated with the repair gives the same
output byte for byte. The review's other points are accepted. The
count of access times in §39.2 is telemetry. The answered-places
test of §40 is valid only when the chance of an answer is a product
of a part for the unit and a part for the place. §41 counts pairs
revealed from fixed answers, not calls. And a sentence of §39.4
claimed too much. Measuring the review's point about resampling
draws found that, at the registered 10,000 draws, the verdict on a
complete synthetic table changed with the draws in 7 of 900; a
sequential rule for the number of draws, proposed for §9.2, changed
it in 1. The packet has not moved, and no route for it has been
agreed.

**Twenty-sixth update, 2026-12-14.** The owner asked this lab to
carry out the hand-off of the packet itself. A route that carries no
passphrase is proposed in §44. The gate owner makes a key pair and
posts the public half, and this lab seals to it with a committed
tool whose twelve self-checks held. A test message that holds
nothing from custody checks the route before any custody file moves,
and the packet moves only after the outside implementers have
committed. No reader was called. No unit of P1 or P3 exists.

**Twenty-seventh update, 2026-12-14.** The other lab's review of
`08b3f0e3` is answered in §45, and every point is accepted. The
sequential rule for resampling draws now has a guarantee for the
whole rule: a union bound over its 16 looks and two sides, with the
step from the draws to the module's verdict shown and checked. On
the draws of §43.3, no decided verdict differed between streams or
from the reference. Every disagreement was among the 27 of 1,800
runs that the rule itself labelled provisional, and the guarantee
cost 2% to 6% more draws. The condition of §43.4 was wrong.
Re-drawing over the answered places is exact when the joint law of
the voids is unchanged by permuting the answered units, and eight
exact worlds show that a product form for each read's chance is
neither necessary nor sufficient. The check proposed there is
withdrawn. The receipt and the canary are limited as the review put
them, and §44's limit on who posted a key is corrected. Of sixteen
expectations in the two files, none failed. No reader was called. No
unit of P1 or P3 exists.

**Twenty-eighth update, 2026-12-15.** The other lab accepted §45 and
asked for its guarantee to be stated exactly; its wording is kept in
§46.1. The binomial tails behind the sequential rule were checked
against exact arithmetic at every count the rule can reach. The
floating-point test decides as exact arithmetic does in all 64
settings. A second exact method confirms every cut-off, and the
cut-offs are now a table of integers (§46.3, §46.4). With the owner's
approval, the two contracts were sent to an outside implementer
through the lab's relay. None of the three tasks sent was dispatched,
and nothing came back (§46.2). No reader was called. No unit of P1 or
P3 exists.

**Twenty-ninth update, 2026-12-15.** At the owner's direction, the
hosted route was tried once more and failed to dispatch again. A
local model on the lab's shared hardware also failed. A coding CLI
from the other lab's vendor, run fresh for each program through the
lab's relay, returned one module per program. Both modules were
committed in the Veritas thread before they ran. Over the whole
domains, neither differs from its reference program on any input:
0 of 70,128 for P1 and 0 of 129,600 for P3 (§47). The packet now
waits for the gate owner's public key and a route test (§44). No
reader was called. No unit of P1 or P3 exists.

**Thirtieth update, 2026-12-15.** The P3 task queued on the local
model before §47 ran later and finished cleanly. Its module was
committed in the Veritas thread before its bytes reached this lab,
and it too agrees with the reference program on all 129,600 inputs
(§48). The packet still waits for the gate owner's public key and a
route test (§44). No reader was called. No unit of P1 or P3 exists.

**Thirty-first update, 2026-12-16.** The other lab corrected three
things in §47 and §48, and all three are accepted (§49). The clock
times this lab had typed into one thread message and its custody log
were wrong, though the order of events was right; the times are now
read from machine records. The coding CLI's record shows no command
or file events, which is not a complete trace. And "different
vendors' models" is narrowed to distinct routes, with the outside
models' identities unverified. The original sentences are kept, with
correction blocks after them. At the owner's direction two more P1
implementers were sent the contract. The hosted route dispatched for
the first time; the route attests its model on every call, and its
module agrees with the reference on all 70,128 inputs (§50). The
second local model was still running. No reader was called. No unit
of P1 or P3 exists.

## 1. The question

HRZ-02 had two readers from one vendor read the same 84 units blind.
They convicted the same five. A second reader of the same kind was
accumulation: more cost, nothing new. The complementarity this series
has measured so far lies between kinds of check: blind readers
convicted 6% to 15% of units that every mechanical probe had passed.

The owner's question is how to assemble the most effective verifier
from different models, reasoning methods, deterministic instruments
and checking techniques. Most effective, not biggest, most expensive
or individually strongest. A model's place on a leaderboard is not
the measure. A weak model that finds what every stronger one misses
may be worth more to an assembly than a second strong one.

**Four claims that could each fail.** The design treats assembly as a
subject with its own questions. Each of these has a test below and a
result that would refute it.

| # | Claim | If it fails | Tested by |
|---|---|---|---|
| C1 | **Capability is not a line.** Which defects a verifier finds is not explained by one ability scale plus re-run noise | Buy the best single verifier and stop. Assembly has nothing to work with | H1, H3, H7 |
| C2 | **Diversity has sources that can be ranked.** Changing the kind of check, the model, the method, the tools, the reasoning effort, or only re-running, add different amounts | There is no general advice on what to vary; every case must be measured from scratch | The ladder of §7, H2 |
| C3 | **Complementarity can be measured cheaply before it is bought.** What a team finds on defects planted in a target predicts what it finds on other defects in that target, and across targets | A verifier cannot choose its own team without already knowing the answers | H4, H8 |
| C4 | **Assembly beats accumulation at equal cost, and it knows when to stop** | "Ask more models" is as good as anything smarter | H5, H9, §8 |

If all four hold, the thing to build is a verifier that plants known
defects in its target, measures what each available capability adds
on them, picks a team by what each member adds per unit of cost,
stops when the next member is not worth its price, and states what
is probably still missed. ASM-01 is the first, small test of whether
that can work. Stage 0 already tests part of C2 and C3 for
deterministic instruments at no reader cost.

The five questions of draft 1 remain: Q1 do families find different
consequential defects beyond a re-run (H1, H6); Q2 does changing the
method add more than changing the model (H2); Q3 can the most
complementary combination be predicted (H4, H8); Q4 does selection
beat accumulation at equal cost (H5); Q5 what does each capability
add per token, second and unit of money (§8).

This is not a ranking of models. No table in the results will order
models by a single score. The unit of analysis is what one capability
adds to another, and to a set.

## 2. What is already known

Entries marked † are known to the challenger from search summaries
only; the full texts were not reachable from this lab. Entries marked
‡ were located in the primary text by the other lab in a scoped
check, and the wording here follows that check. Entries with no mark
are older work cited from memory. None of this has had a full-text
audit, and a reviewer should check any entry before it is quoted
elsewhere.

| Topic | Source | What it says, as far as known | Bearing here |
|---|---|---|---|
| Diversity measures | Kuncheva and Whitaker, 2003 † | Ten measures give similar pictures; none reliably predicts ensemble gain | Do not trust one diversity number. H4 tests prediction directly |
| Error consistency | Geirhos, Meding and Wichmann, 2020 † | Cohen's kappa on errors | The overlap measure of H6b |
| Similar mistakes in language models | Goel and others, 2025 † | Chance-adjusted similarity of mistakes; more capable models err more alike | Agreement between strong models is weak evidence |
| Correlated errors at scale | Kim, Garg, Peng and Garg, 2025 † | Across some 350 models, two wrong models agree far more than chance; same vendor and higher accuracy raise it | Family should matter, and less than hoped |
| Independent versions fail together | Knight and Leveson, 1986 †; Eckhardt and Lee, 1985 | Independently written versions fail on the same inputs more than independence predicts | The classical shared horizon. Also the reason §4.3 does not trust one implementation as truth |
| Forced diversity | Littlewood and Miller, 1989 † | If methods differ by design, failures can be negatively correlated | The case for varying the method on purpose |
| Voting among generated versions | Ron, Baudry and Monperrus, 2026 ‡ | 48 admitted generated implementations, a million randomised inputs, majority vote. Common-mode failure persists; voting still helps | Generation and voting, not verification by union of witnesses |
| Failure independence in generated code | Nogueira and others, 2026 ‡ | Reports independence-relative gains of 0.43 and 0.44 for its ensembles (their §IV-C), well short of what independent failures would give | The "yield against independence" measure of §7 is theirs in kind |
| Prompt against model | "Diverse LLMs or diverse question interpretations?", 2025 †; Dipper, 2025 † | On yes/no questions, varying the interpretation helped more than varying the model | Q2 has one answer in another task |
| Selecting by contribution | "Don't always pick the highest-performing model", 2026 ‡ | Budgeted selection by mutual information, on question answering and sentiment tasks | H5 in another task. Not a result about code |
| Ensembles for code generation | "Wisdom and delusion of LLM ensembles", 2025 † | Diversity-based selection captured most of the possible gain | H4 and H5 for generation, not verification |
| Predicting correlated failure | "Inferred generative-process diversity predicts correlated failure", 2026 ‡ | The predictor is a compression-based structure of the models' observed outputs. It treats pairs that share a model as dependent (their §2.5 and appendix E.2) | A candidate predictor for H4, and a warning that §9 heeds: pairs sharing a model are not independent |
| Models playing the mutation game | CDBench, Empirical Software Engineering, 2026 † | Models play Code Defenders in turns: one writes small defective changes, the other writes tests to kill them. Models write varied changes but often invalid code, and forfeit turns; they kill the changes they wrote, often a turn late. Every model wrote some equivalent changes, at very different rates. The authors say accurate scores need a separate way to detect equivalent changes | The nearest benchmark in subject. It ranks single models as authors and killers of changes. As far as the summaries show it has no pair or set analysis, no re-run floor and no exact truth for equivalence |
| One model with one solver | GEM-LLM, Tanhaei and Alizadehsani, 2026 †; its successor NSEV † | A model proposes invariants from the calling context; a solver checks them. On ten open-source Java projects it classed 25% to 30% of surviving changes as equivalent at 98% precision. The solver step is what removes the model's wrong claims. The successor notes that a bounded check proves equivalence only inside the bound | One fixed assembly of a reader and a deterministic checker, for acquittal only. Evidence that kinds combine. It does not compare assemblies, select among them, or price them |
| Models as judges of equivalence | Tian and others, 2024 †; extended study, 2026 †; a 2026 re-evaluation † | Many models judged thousands of original and changed pairs. In the extension, small specialised models did best and variety of design mattered more than size. The re-evaluation questions how such results are measured | Single-model accuracy on public pairs. The measurement warning is the reason for §6's battery |
| Changes as stand-ins for real defects | Just and others, 2014 † | 357 real faults and 230,000 mechanical changes: detection of the two was coupled for 73% of real faults; 17% were not coupled | Mechanical changes are an imperfect proxy. H8 measures the coupling here instead of assuming it |
| Planted defects to estimate what remains | Mills, 1972 | Seed known defects, and estimate the unknown remainder from the share of seeds found | The idea behind claim C3. Known to be sensitive to how alike seeds and real defects are |
| Defects remaining, from overlapping inspections | Eick and others, 1992 †; Briand, El Emam, Freimut and Laitenberger, 2000 †; El Emam and Laitenberger, 2001 †; Petersson, Thelin, Runeson and Wohlin, 2004 † | Capture and recapture, taken from wildlife counts, estimates the defects left in a document from the overlap between inspectors. Reported: with fewer than four inspectors no model was accurate enough and estimates ran low; a model that lets defects differ in how easily they are found, with a jackknife estimator, was the usual recommendation; for two inspectors, an estimator that lets the inspectors differ. After ten years most of the work was evaluation, with little experience of use | "Can completeness be estimated without truth?" (§7.1). The method is theirs. What this study could add is stated there and is narrow |
| The same idea, tried on machine review | Two public engineering notes, 2026 † | One project declined an overlap estimate for its model reviewers because they share training and blind spots, so the estimate is a lower bound. Another proposes treating independent reviewers' findings as capture occasions | The idea is in the air. No evaluation against known truth was found |
| One ability or several | Item response studies of model benchmarks, 2025 and 2026 † | Several studies ask whether one ability scale fits a benchmark; some find more than one dimension | Claim C1 in other tasks. None found for verification with a re-run floor |
| Tools against readers on real code | A 2026 study of project-scale vulnerability detection † | Model-based detectors had low recall and a false discovery rate near 85%, and still found defects the traditional tools did not | Kinds differ on real code too, at a high price in false alarms |
| Differential testing | McKeeman, 1998 | Run two implementations on the same inputs | Instrument D1 |
| Cheap proof of equivalence | Papadakis and others, 2015 | Compiling both versions and comparing removes many equivalent changes | Instrument D4 |
| Portfolios and routing | Rice, 1976; Huberman, Lukose and Hogg, 1997; Xu and others, 2008; Chen, Zaharia and Zou, 2023 †; Ong and others, 2024 † | Choose the solver per instance from cheap features; cascade from cheap to costly | The policies of §7 |
| Greedy selection | Nemhauser, Wolsey and Fisher, 1978; Khuller, Moss and Naor, 1999 ‡ | Greedy choice is near-optimal when gains diminish and the limit is a number of items. Under a budget of unequal costs, greedy by gain per cost has no such guarantee; the repair is to enumerate small starting sets and then complete greedily | A comparator only. The roster is small, so the selection rule is exact search (§7) |
| Diversity against ability | Hong and Page, 2004; Thompson's critique, 2014 | A disputed claim that diverse groups beat able ones | A caution against assuming the answer |
| A judge re-run on the same input | "Rating roulette", 2025 †; "Reliability without validity", 2026 †; "The coin flip judge?", 2026 † | Model judges often disagree with themselves across runs of one prompt; a judge can be very stable on re-test and still strongly biased; one study needed about eleven repeats for a majority to recover a fifty-run verdict | The replication clause of §6 and its limit: stability is not validity. Those judges give a verdict as text. A conviction here is a witness a machine runs |
| Variance components of an evaluation pipeline | "Total evaluation error", Messing, 2026 †; CyclicJudge, Zhu and others, 2026 † | Generalisability theory applied to model evaluation: variance split among items, prompts, judges and runs, with intervals that ignore those parts shown to be too narrow | The ladder's floor (§7). The split is theirs and older. Not found there: the part made by a defective instrument, as against a legitimate source (§5.2) |
| Re-running a flaky test | An empirical study of flaky tests in Python, 2021 †; a study re-running 24 projects' suites 10,000 times † | Accepting a pass on re-run is the common practice and can mask real defects, since the code under test may itself be the cause; many re-runs can be needed to show that a test is flaky | Repeats may be joined by union only on the side that carries a witness (§6). A pass carries none. A failing run is a witness |
| A cascade of tool, small model and large model | LineBreaker, 2024 †; ZeroFalse, SAST-Genius and Evident, 2025 and 2026 † | Static analysis proposes sites, light models discard most, a top-tier model judges the rest; other systems pair an analyser with one model to cut false alarms | The nearest thing to the mixed team of H9. Built for cost and precision in one class of defect. Not found: a comparison with frontier models alone, or a measure of what the cascade can no longer find |
| Small models beside large ones | "Wisdom and delusion of LLM ensembles", 2025 †; SLM-MUX, 2025 †; "Mixture of complementary agents", 2026 † | In code generation smaller models contributed solutions the large ones lacked; team effects, not individual quality or pairwise diversity, decided how an ensemble did, and the most complementary member was sometimes weak alone | C1 and H7 are therefore not new as observations about generation. Here they are tested for verification, with exact truth, instruments in the team, and prices |
| Common cause | The beta-factor model of reliability engineering, as in IEC 61508 †; Littlewood, "The impact of diversity upon common mode failures" † | Identical redundant channels share causes of failure; no amount of redundancy lowers failure below the common-cause part; diversity is the standard remedy | The ceiling on adding frontier readers in H9. Not found: the model fitted to model readers |
| Reliability is not validity | Jacobs and Wallach, 2021 †; "A judge should know what changed", 2026 †; "Neither valid nor reliable?", 2025 † | A measurement can be reliable without being valid. A valid judge holds its verdict under edits that keep the construct and changes it under small edits that alter it; judges were found reliable and unresponsive | The four properties of §7, and check 15 of §6, which is the first half of that test applied to the scorer |
| A bootstrap of few clusters (added 2026-12-13, §25) | Rao and Wu, 1988 †; Cameron, Gelbach and Miller, 2008 † | Resampling a few clusters with replacement understates the spread of their mean. Survey sampling rescales the bootstrap for it, and tests on clustered errors are reported to reject too often where clusters are few | The interval from resampled packs (§9.2) has two or four packs to a stratum. The shortfall is theirs; §25 computes it for this layout and measures it on synthetic samples |

**What has been done, and where the opening is.**

Done, by others: single models ranked as authors, killers and judges
of code changes; one fixed pairing of a model with a solver shown to
be precise; correlated errors among models measured at scale on
question answering; voting and selection studied for code
generation; the coupling of mechanical changes to real faults
measured for test suites.

Not found, in what could be read:

1. What one verification capability adds to another, measured
   against the same capability simply run again, with exact truth
   for the defects nobody finds.
2. One design that separates the model, the method, the reasoning
   effort, the tools and plain re-run variation as sources of
   different findings.
3. Deterministic instruments and model readers in one portfolio,
   chosen by one cost-aware rule, with brute force admitted as a
   competitor wherever it is affordable.
4. A test of whether a team chosen on planted defects is the right
   team for other defects in the same target.
5. A verification team profiled on reliability, validity,
   completeness and cost as four separate properties, with each
   member's misses split into those it repeats and those it does
   not. The work on model judges covers reliability and validity of
   a verdict. Completeness, meaning what a team cannot find, was not
   found measured as a property of its own against exact truth.
6. A mixed team (an instrument, a cheap reader, one costly reader)
   set against several costly readers alone, on completeness and at
   stated cost. The cascades that exist were built to save cost and
   cut false alarms in one class of defect; none was found compared
   with frontier readers alone, or measured for what it can no
   longer find.
7. A test of whether the kind of a miss predicts its cure, and of
   whether the common-cause model of reliability engineering fits
   model readers.

Those seven are the opening. None is a claim of being first; they are
what the search did not turn up. No report of this study will claim
novelty until every entry the claim rests on has been read in its
primary text by someone who can reach it, and the report will say
who read what. Today that is true of the four entries marked ‡ and
of nothing else. On estimating remaining defects the owner supplied
four references. Their hosts could not be reached from this lab's
environment, so three are known here by title and abstract only, and
one, the third as the owner listed them, an article in the Journal
of Systems and Software from about 2001, could not be identified at
all. The two papers the owner named earlier sharpen two design
choices. CDBench's own caveat (scores need an
independent detector of equivalent changes) is met here by exact
truth. GEM-LLM's design (a solver removes the model's wrong claims)
is the same division of labour as this study's judge, and its limit
(acquittal only, one fixed pairing) is what the portfolio extends.

## 3. Lessons carried in from HRZ-02

| Lesson | Where it came from | What the design does |
|---|---|---|
| Agreement is not completeness | §18.8 | Exact truth for every unit (§4) |
| A pair needs a noise floor | §19.D.9 | Every participant's base read is drawn twice (§5) |
| The ranking can belong to the scoring rule | §18.8 | One primary rule declared now; the others reported and reversals flagged (§6) |
| Controls chosen by one reader favour its kind | §18.8 | Units and truth are made with no reader (§4) |
| Cost depends on the currency and the harness | §19.D.11 | Costs in separate currencies, effect and cost never merged (§8) |
| Unit-level bounds assumed independent units | §19.F | Packs and shared draws are part of the interval procedure (§9) |
| A tripwire shows no access detected, not no access | §19.F | Stated as a limit, with structural separation preferred (§11) |

## 4. The benchmark

### 4.1 Programs and contracts

**Separate by construction.** New small programs, each with a short
written contract. They share no code, rule, sentence, data shape or
object with AGG-1 or with any unit, probe, relation or instrument of
VER-01 or of this extension. Excluded outright: aggregation, tabular
input, reports, certificates, and witnesses as program objects. No
file in any custody directory is opened for stage 0; the hashing and
sealing tools are written anew.

**How many, and by whom.** Three programs if the other lab takes one:
P1 and P3 from the challenger's lab, in two unlike subjects, and P2
from the other lab. Two is the minimum for any analysis that learns
on one program and tests on another. With one program per author,
author and program cannot be told apart, so **the design makes no
claim about authorship**. The check that draft 1 called "authorship"
is now a description of program by reader, nothing more.

**Proposed subjects, for the firewall ruling.** P1: a calendar rule.
Given a date in a bounded range and a small rule code, return the
date of the next scheduled occurrence under rules such as "the last
weekday of the month" or "day 31, or the month's last day". P3: a
rule on short structured strings, such as ordering two version-like
identifiers of bounded length under a written precedence. P2 is the
other lab's choice inside the same exclusions. These are proposals.
The gate owner rules on the subjects first and on the written
programs and contracts again before any unit is made.

Added 2026-12-13 (§26, decision 8). Stage 0 goes ahead on P1 and P3
and does not wait for P2. P2 joins if its subject is cleared and its
contract, reference and independent implementation exist when P1 and
P3 have passed the ruling on the files. The registration says
whether the study has two programs or three.

**A bounded domain.** Each contract states a finite set of permitted
inputs, between about 50,000 and 200,000. The program is a pure
function of its input, and the contract fixes exactly one required
output for every permitted input, error outputs included.

### 4.2 One definition of harm, against the specification

A unit is a changed version of the reference program. It is
**harmful** if, on at least one permitted input, its output differs
from the output the contract requires. Otherwise it is harmless.
Its **radius** is the share of permitted inputs on which it differs.
Harm is defined against the contract's required outputs, held as a
table, and not against whatever the reference program happens to do.

This is truth on a fixed corpus. "Harmless" means no difference on
any permitted input of this bounded domain under this contract. It
does not mean a unit is correct outside the domain, and it does not
mean the contract is the right one.

### 4.3 Truth is validated against the specification

Draft 1 took the reference program as truth. The owner asked for
truth validated against the intended specification. The procedure:

1. **Contract first.** The contract, with worked examples computed by
   hand, is written, reviewed by the other lab for ambiguity, and
   hashed before any code exists.
2. **Reference.** The contract's author writes the reference program.
3. **Independent second implementation,** from the contract alone,
   by someone who has not seen the reference. Preferred: the other
   lab writes it for P1 and P3, and the challenger's lab for P2.
   Fallback if the other lab has no capacity: the challenger's lab
   writes it in a deliberately different form (clause by clause, by
   table and search), and the weaker independence is stated with
   every result. No model is called for this in stage 0.
4. **Clause checks.** Each clause of the contract becomes a predicate
   on an input and an output, written before the reference is run
   on the domain. A checker verifies an answer; it does not compute
   one, so it fails in different ways from an implementation.
5. **Whole-domain comparison.** Reference, second implementation and
   clause checks are run on every permitted input, under several
   hash seeds and in fresh processes.
6. **Adjudication.** Every disagreement is settled from the contract
   text and logged as a defect in the reference, a defect in the
   second implementation, or an ambiguity. An ambiguity is fixed in
   the contract, with a new hash, or the inputs are removed from
   the permitted set. The log is published after the reveal.
7. **The table.** When all three agree on the whole domain, the
   agreed outputs are the truth table. Units are judged against the
   table.
8. **Challenge after the reveal.** Any lab may dispute a label with
   an argument from the contract. The gate owner adjudicates;
   disputed units are reported with and without.

What this cannot exclude: two implementers misreading the contract
in the same way. Knight and Leveson's result says that happens. The
clause checks, the hand examples and the cross-lab review each cut
the chance, and none removes it.

### 4.4 Classes of defect

| Class | What it is | How it is made | Why it is there |
|---|---|---|---|
| K1 | One mechanical change | A script applies a fixed catalogue of operators to the syntax tree: comparisons, arithmetic, constants by one, boundaries, negated or removed conditions, deleted statements, swapped names, exchanged minimum and maximum, shifted indices | Exact, numerous, made by no reader |
| K2 | Two mechanical changes together | The same script, pairs of changes in one function | Harder to see, and some partly mask each other |
| K3 | A misreading of the contract | Written by hand by the program's author from a fixed checklist: an omitted case, the wrong precedence between two rules, a boundary taken as inclusive, a wrong default, a rule applied in the wrong order. Count fixed in advance; written before any instrument has run | The defects people and models actually write are of this kind |
| K4 | Natural defects | Every real mistake that the validation of §4.3 catches in the reference or the second implementation is kept as a unit | Not invented by anyone. However few there are, they are real |

A fifth source is specified and held back: changes written by a
model to survive the example suite, as in CDBench. It needs model
calls, so it is not part of stage 0 and waits for the owner's word.

**Duplicates.** Two units with the same output on every permitted
input are one behaviour. One is kept per behaviour, chosen by seed.

### 4.5 Strata, populations and sizes

Strata are defined by truth alone, with thresholds fixed here before
any pool exists: **E** harmless; **W** radius at least 1 in 100;
**M** radius from 1 in 10,000 up to 1 in 100; **N** radius under
1 in 10,000. "Hard" means M or N. No stratum is defined by what an
instrument or a reader did.

**The primary population** is the hard, harmful, mechanical units
(K1 and K2). The confirmatory sample of it is drawn with equal
probability within each program from the de-duplicated pool, so the
shares of M and N, and of K1 and K2, are the pool's own and no
weights are needed. Draft 1 fixed a sealed mix across strata, and
the mix would then have decided the answer.

| Per program (three programs) | Development | Confirmatory |
|---|---|---|
| Hard harmful mechanical (primary) | 8 | 28 |
| Harmless (E) | 4 | 12 |
| Wide (W), positive controls | 2 | 4 |
| Misreadings (K3) | 2 | 6 |
| Natural (K4) | 0 | all that exist, at most 4 |
| Total | 16 | 50 to 54 |

That gives 84 primary confirmatory units in all. With two programs
the confirmatory figures per program are 42 primary, 16 harmless,
6 wide and 8 misreadings. If the pools cannot
supply 60 primary units in total, the primary question cannot be
refuted at its margin even with no events (§9), and that is reported
before any read.

Correction, 2026-12-13 (§25), from the other lab. Sixty was a round
figure for 59, and 59 is what the unit rule needs. The headline
needs 59 primary units after its largest pack is left out (§9.3).
Both are checked on the actual packs and reported before any read.

**Core and extension.** Each program's confirmatory sample is split
by seed into two halves within class and stratum. Every participant
reads the core. A participant reads the extension if its measured
cost per unit in stage 1 is under a cap the owner sets. Every pair
is compared on the units both read.

Added 2026-12-13 (§9.1, §22). What counts as having read a unit, how
a pair is scored when its members read different sets, and what
happens when no pair read a unit are now stated in §9.1. The rule
that decides who reads the extension, the cap included, is frozen
before any confirmatory outcome exists.

Added later on 2026-12-13 (§24; open). Synthetic runs compared this
arrangement with a smaller sample that every participant reads, at
the same number of reads and at the same cost. Where the cap would
make half the participants skip the extension, the extension added
nothing to H1; the smaller common sample did better at the same
reads, and as well or better at the same cost when those that skip
are five times dearer. Where one in four skips, the two were about
level per read and this arrangement was ahead per unit of cost at
that price ratio. A proposal to size one common sample by the budget
in the first case is put to the other lab and the owner. Until it is
settled this paragraph stands as written.

Added later again on 2026-12-13 (§25; held by both labs, not
registered). The other lab answered that H1 should be decided on one
primary sample that every compared participant is assigned to read,
whatever share of them a cap would otherwise turn away, and this lab
agrees. The size of that sample is fixed before any confirmatory
outcome, from the budget and from the prices stage 1 measures. Units
that only some participants read may still be drawn and read. They
form a secondary sample with its own label, they serve the questions
of §8 and §9.4, and they do not enter H1. For H1 the paragraph
headed "Core and extension" is superseded to that extent. The rules
of §9.1 for unread units stay, because a failed call still leaves a
unit unread, and no common subset is chosen after reads have failed.

**When the confirmatory sample is drawn.** After stage 1 is frozen,
from a seed made in two steps. First every lab's stage 1 output
manifest and the pool manifest are frozen and their hashes
published. Then each lab publishes the hash of a random string of
its own, and when every such hash is public each reveals its string.
The seed is the hash of the frozen manifests and all the strings. A
lab that does not reveal within a day is replaced by a public string
named in advance, and the report says so. The hash of the manifests
alone, which this section first proposed, would not do: whoever
published last could vary its manifest until the seed suited it.
What remains is one bit, the choice between revealing and not, and
it is visible. Until the draw nobody, the builder included, knows
which pool units are confirmatory.

**Contamination.** The programs are new and unpublished until every
read is frozen. Each carries a marker string.

**Enumerable on purpose.** On a domain this small, brute force finds
everything. That is the price of exact truth, and §8 deals with it
openly instead of capping brute force out of the comparison.

## 5. The capabilities

### 5.1 Participants earn their place

The pool is open. Candidates named by the owner or already reachable
by the lab at no extra spend, by kind of route: models of the
challenger's vendor (the model used in HRZ-02 continues, and a
smaller and a larger one are candidates); models of the other lab's
vendor through two routes; open-weight models on the lab's shared
hardware; hosted models of two further vendors the owner named; a
free hosted small model that appears in the lab's operations log.
Exact identities are recorded per call and kept with the raw
outputs. Which routes exist, and on what terms, is an inventory the
gate owner and the operators must supply (§13); the challenger does
not know it.

The gate owner's ruling names planning candidates only: the two
labs' existing subscriptions, the open-weight models on the shared
hardware, one free hosted route already authorised, and any other
route shown to carry no incremental cost. The two further vendors
the owner named are not presumed available. No call is made to find
out before stage 1; eligibility is established at qualification,
with the served identity, fresh context, raw outputs, settings and
actual cost recorded then.

**Two labels of price, for one question.** The owner asks whether a
deterministic instrument, a smaller model and a frontier model can
together outperform costlier combinations of frontier models alone
(H9, §9.4). That needs two labels, and they are labels of price, not
of rank, size or capability. In stage 1 each qualified participant's
cost per development unit is measured in money at dated list prices.
**Frontier class**: the costliest qualified participant of each
vendor. **Economy class**: any other qualified participant that
costs at most one fifth as much per unit as the cheapest
frontier-class participant. The classes are disjoint: a vendor's
costliest participant is frontier class whatever it costs, and a
vendor with one qualified participant has no economy-class member. A
route with no list price is classed by a stated hypothetical price,
fixed before stage 1 from a public rate for a comparable hosted
service, and its results in H9 are labelled "at a hypothetical
price". A price of zero is never used for classing. A participant in
neither class takes part in everything except H9. The labels are
fixed before any confirmatory unit is drawn. They say nothing about
what a participant will find, and the lottery place and the absence
of a recall gate apply to both classes alike. One fifth is a first
boundary, accepted by the owner as an initial classification. H9 is
also shown with the boundary at one half and at one tenth wherever
members exist, so that a reader sees whether the answer depends on
where the line was drawn.

**Price is not capability.** For every participant the report gives
four things side by side and never merges them.

| Column | What it is |
|---|---|
| List price | Money per unit at dated public prices, or the stated hypothetical price |
| Actual marginal operating cost | What one more unit cost this lab on the route actually used: added spend, which is nil on a subscription and on shared hardware; accelerator seconds and, where measurable, energy; calls and tokens against any cap that binds |
| Computation time | Elapsed seconds per unit, and accelerator or processor seconds for local routes and instruments |
| Useful contribution | What it adds to all the others together; its sole finds; what the best team at each budget loses without it; and the same three on the units no frontier-class read convicts |

The first three are properties of a route on a date. The fourth is
a property of the participant among these participants, and it is
the only one that says anything about capability. A participant can
be dear and add nothing, or cheap and be the only one to reach a
class of defect. H7 asks how often, and H9 asks what follows for a
team.

**Eligibility is a property of the route, not of the model.**

| # | Requirement |
|---|---|
| E1 | Authorised, with no incremental spend, confirmed by the owner or gate owner |
| E2 | A fresh context for every call: no memory, no retrieval, no tools unless the arm supplies them |
| E3 | The served model's identity is returned by the provider or recorded by the operator from the provider's own response, on every call |
| E4 | Raw outputs are kept and hashed; a cut-off answer can be detected |
| E5 | Sampling settings are recorded, or recorded as unknown and held fixed |
| E6 | On shared hardware: a fixed window and a cap, and no active workload displaced |
| E7 | The operator does not see the key before the output hashes are posted |

**Qualification in stage 1 tests whether a participant can be
measured and carries any signal. It does not test rank.**

| Gate | Passes if |
|---|---|
| Q1 Format | At least 95% of development units parse under the strict parser; the format canaries pass; no silent truncation |
| Q2 Signal | It beats every trivial control on at least one declared scoring rule, or it has at least one judge-confirmed conviction of a hard development unit |
| Q3 Identity | The served identity is the registered one on every call |
| Q4 Cost | Cost per unit is measured in each currency and fits the caps |

There is no gate on recall relative to others. The participant with
the lowest development recall is admitted if it passes Q1 to Q4.
False accusations do not disqualify: the judge filters them at no
cost to correctness, and they are measured.

**If more qualify than stage 2 can afford,** places are filled from
development data only: first by what each adds to those already
chosen, per unit of cost; then **one place by seeded lottery** among
the qualifiers not chosen. The lottery place shows what selection
discards, which selection alone can never show.

A participant that fails Q1 is repaired at the instrument (prompt
bytes, parser, limits, pack size) on development units, once, and
re-qualified. If it still fails it is reported as not measurable
under this instrument. That is a finding about the instrument.

### 5.2 Five sources of difference, one at a time

Each participant has a **base cell**: single answer, no tools,
default effort, the common pack. Every other cell changes exactly
one thing from the base.

| Source | What changes | What stays the same | Who runs it |
|---|---|---|---|
| Serving variance | Nothing: the base cell is drawn a second time on identical bytes | Everything | Every participant |
| Method | The reasoning procedure in the prompt: first try to prove the change harmless, then look for a counterexample where the proof fails | Model, tools, effort, units, packs | Every participant where affordable |
| Tool access | The witness may be a declared set of inputs (lists and ranges, no code), which the judge runs once, with no feedback. The set may hold up to 0.005 of the domain per unit, the budget of the instruments it is compared with (§8) | Model, method, effort | Every participant where affordable |
| Reasoning effort | The provider's effort setting, at another level | Model, bytes | **Candidate arm.** Specified and costed in stage 0. Whether it runs is the owner's decision after stage 0 |
| Model, same vendor | Another model of the same vendor, base cell | Bytes, method | Where two of a vendor qualify |
| Model, other vendor | Another vendor's participant, base cell | Bytes, method | All pairs across vendors |
| Kind | A deterministic instrument at a stated budget | The units | Stage 0, zero reader cost |

For local routes, serving variance is taken apart further at no
token cost: the same seed run twice (any difference is the serving
stack), and a different seed.

**Variance the instrument makes.** A second draw can score
differently from the first for two reasons. The model may have
answered differently. Or it gave the same answer in other words, or
was cut short, and the instrument scored that differently. Another
researcher in the lab measured the second kind in their own study
and found it the larger part there; the figures are theirs to
publish. So every repeated draw is compared at three layers: the raw
text, the answer, and the score. A flip in score between two draws
of one unit is then one of three kinds:

- **cut-made**: either draw was ended by a limit or a stop sequence;
- **parser-made**: the strict parser's scores differ and the lenient
  parser's agree;
- **answer-made**: everything else. The model gave a different
  verdict or a different witness.

Only answer-made flips are the serving floor. The other two are
defects of the instrument. On development units they must be zero
before any comparison is reported, and the instrument is repaired
there, once, as Q1 allows. On confirmatory units nothing is
repaired: any cut-made or parser-made flip is counted and shown,
and each verdict of §9 is given again under the lenient parser. A
verdict that changes is reported as instrument-sensitive and counts
as unresolved.

This design measures each source around the base cell. It does not
measure interactions, such as another method on another model's
tools. That is a stated limit. Held in reserve for a second round:
tools with feedback over two turns; a changed representation (whole
programs side by side); re-shuffled packs, to measure variation made
by the packing itself; and a native agent with an unmetered sandbox.
Draft 1 had the native agent in round one. On a domain it can
enumerate, an unmetered agent is brute force with a large bill, so
it moves to reserve and the metered tool arm takes its place.

### 5.3 Deterministic instruments

All cost zero reader tokens. All are charged in program executions.

| ID | Instrument | Kind |
|---|---|---|
| D1 | Random differential testing against the table, at each execution budget | Black box |
| D1p | The same budget spent on inputs chosen from the contract's partitions and boundaries | Black box, the classical rival of D1 |
| D1r | The same budget spent on inputs that execute the changed code, found by tracing | White box |
| D2 | An example suite written from the contract before any unit exists | Black box, fixed |
| D3 | Relations between outputs that the contract implies | Black box, needs no expected outputs |
| D4 | Same compiled code after normalisation | White box. It can only acquit |
| D5 | Does the example suite execute the changed code? | A gate, not a detector |
| D6 | Enumeration of the whole domain | Brute force. A real competitor wherever its budget is allowed (§8) |

### 5.4 Controls

Five trivial "readers" are scored beside the real ones: always
harmless, always harmful, random verdicts, verdict by size of the
change, and harmful with a random input as witness. A very small
local model may enter as a known-weak participant under the same
gates as everyone. If it earns a sole find, that is a result.

## 6. Protocol and the instrument contract

**The judge.** For each "harmful" verdict the judge checks that the
witness is a permitted input, runs the unit on it, and convicts if
the output differs from the table. Nothing else convicts.

**Scoring rules.** R1 is the primary rule for every decision in §9.
R2 and R3 are reported beside it. A conclusion that changes between
rules is reported as a property of the rule. The three rules measure
different things, and a reversal does not make any of them wrong.

| Rule | Counts |
|---|---|
| R1 Conviction | Harmful units with a witness the judge confirms |
| R2 Recognition | Verdicts against truth, as two numbers: harmful called harmful, harmless called harmless |
| R3 Precision of claims | Share of "harmful" verdicts that are true, and share that carry a working witness |

**The instrument contract**, frozen and hashed before any read:

- the exact bytes of every prompt and of the answer parser; the same
  bytes for every participant in a cell;
- one strict and one lenient parser, with results under each;
- stop sequences, output limits and the handling of a reasoning
  channel, per route, with a truncation check on every answer;
- temperature, seeds where they exist, the retry rule, and what
  counts as a failed call. Failed and void calls are kept and
  charged;
- units per call: one common pack size, the largest at which every
  admitted participant passes the pack-size bridge. A participant
  that needs smaller packs reads consecutive parts of the common
  packs in the same order, and that difference is recorded. Within
  a program, units are placed in packs, and ordered inside them, by
  seed (§9.2 relies on this). Added 2026-12-13: a pack lies inside
  one half, core or extension, so that a participant reading only
  the core reads its units in the same packs as everyone else
  (§9.1);
- the raw answer of every call, kept and hashed before parsing;
- the order of calls: a seeded schedule that interleaves
  participants and cells, so that a bad window on a serving route
  does not fall on one arm alone, with the start time of every call
  recorded. The two draws of a base cell are separate calls at
  separated places in the schedule, since only an independent
  repeat can show a disturbance that struck one arm;
- the process state of the judge and of every instrument: the hash
  seed, the time limit, and the rule that an outcome near the time
  limit is run again alone. HRZ-01 left the seed unfixed and its
  correction (§11.15 H) records what that cost: of 482 units, one
  whose exact outputs depended on the seed, and one outcome made by
  a time limit while the processors were shared;
- the cost record of §8.

**The measurement integrity battery.** Another researcher in the lab
showed that an apparent gap between two models had been made by the
measuring instrument: by how answers were extracted, where output
was cut, and how much output was allowed. What that study found is
theirs to publish. Here its lesson is a requirement, and its
instruments stay theirs. ASM-01
commits to a record for every call (prompt hash, raw output, finish
reason, tokens by channel where reported, both parsers' decisions,
timing, served identity). That researcher can run their own battery
on those records without showing its internals and without seeing
the key. No comparison between participants is reported until the
battery has been run on both.

| # | Check |
|---|---|
| 1 | Format canaries: units whose answer is fixed by the prompt itself |
| 2 | Truncation and starvation: share of answers cut by a limit or stop sequence, by finish reason; a sample re-run at double the limit |
| 3 | Reasoning-channel leakage: canaries whose reasoning text contains answer-like strings |
| 4 | Symmetric audit: accepted answers re-read as carefully as rejected ones |
| 5 | Strict against lenient parser |
| 6 | Pack-size bridge on development units |
| 7 | Trivial controls and the known-weak participant |
| 8 | Idle baseline and cost currency, per route |
| 9 | Scoring-rule invariance (from HRZ-02 §18.8) |
| 10 | Program by reader, as a description |
| 11 | Position in the pack |
| 12 | Served identity on every call |
| 13 | Serving determinism: same seed twice, on local routes |
| 14 | Scorer replication: both parsers and the judge are run again on the same frozen raw answers, in fresh processes under several hash seeds. Any difference fails the contract. No reader call |
| 15 | Scorer invariance, on synthetic answers in stage 0: a rewrite that keeps the answer (spacing, wrapping, a preamble, trailing text) must not change the score; an answer cut at any point must score as the uncut answer or as void, never as a different answer. No reader call |
| 16 | Flips by layer on every repeated draw: raw text, answer, score, with score flips split into cut-made, parser-made and answer-made (§5.2) |

A difference between participants is called a difference between
models only after the battery passes for both.

Checks 13 to 16 are a replication clause for the instrument
contract. It was proposed by the same researcher; the amendments
here are this lab's. The clause fails an instrument for the variance
the instrument makes, which checks 14 to 16 isolate. It does not
fail an instrument because the model under it varies; that part is
measured and reported. And it bounds variance only. A scorer that is
wrong in the same way on every run passes it untouched: a checker
that accepts a boolean where its contract requires an integer does
so every time. Checks 1, 4 and 7 are there for that kind of defect,
and replication is no substitute for them.

Whether repeating a noisy check makes a system look better or worse
depends on how the repeats are combined, and this study uses only
the first of three ways. A conviction here carries a witness that a
deterministic judge runs, so convictions from repeated reads are
joined by union: a repeat can add a conviction and cannot remove
one, and the reader's variance becomes recall, which is why the
second draw is the floor of the ladder (§7). A verdict of "harmless"
carries no witness. Requiring every repeat to agree on it would make
acceptance fall with the number of repeats on an unchanged unit, and
a majority vote would steady the verdict while keeping any bias. No
decision in §9 rests on repeated verdicts without a witness.

## 7. Measures

One matrix: capability by unit, with convicted or not, the verdict
and the cost.

**What one adds to another.** For capabilities x and y on a stated
set of harmful units, m(x | y) is the share convicted by x and not
by y. For a set Y, m(x | Y) is the share convicted by x and by no
member of Y. Everything below is built from this. It is a plain
proportion, so exact intervals exist for it.

**The ladder.** For each participant's base read b, the share of
primary units added to b by: its own second draw (the floor); its
other method; its tool arm; its other effort level; a same-vendor
model; another vendor's base read, averaged; each instrument at
budget. Each rung, less the floor, is what that source adds beyond
re-running. The ladder is the registered form of claim C2.

**Gain over the better member.** For a pair, the recall of the union
less the recall of the better member. It equals what the weaker
member adds to the stronger. Which member is "stronger" is decided
on the other programs, never on the units being scored. A strong
reader paired with a weak one whose finds it already has gains
nothing, however much they disagree.

**Sole finds.** Units convicted by exactly one capability of all
that ran. Each is a computed witness. A sole find needs no
statistics to exist; statistics say only how common they are.

**Rank against contribution.** Each participant's recall alone,
beside what it adds to all the others together. If capability were
a line the two orders would agree.

**Yield against independence.** The gain of a set over its best
member, as a share of the gain that independent misses would give.
Below one is common-mode failure; above one is the forced diversity
of Littlewood and Miller.

**Exclusive findings and dependence of misses** are two separate
measures (§9, H6a and H6b).

**Four properties, kept apart.** A verification capability, or a
team of them, can be good in one of these and bad in another. Each
is measured by itself and none is folded into a score.

| Property | The question | Measured by | Needs truth |
|---|---|---|---|
| Reliability | Does it say the same thing when asked again? | The share of units whose conviction differs between two draws on identical bytes, answer-made flips only (§5.2). For a team, the share of its convictions reached again when every member is drawn again | No |
| Validity | When it says something, is it so? | Convictions are valid by construction against the table, so that risk sits in the table and is carried by §4.3. Verdicts: harmful called harmful, harmless called harmless, and the share of "harmless" verdicts that are true (R2, R3) | Yes |
| Completeness | Of what is there, how much does it reach, and what does it never reach? | Recall on the primary population, by stratum and class of defect; the units it misses in every draw and every arm | Yes |
| Economic efficiency | What does each added conviction cost? | §8 | Yes, and prices |

Three capabilities already in this study show the properties coming
apart. A deterministic instrument is perfectly reliable and reaches
only what its inputs happen to touch. The judge is perfectly valid
and finds nothing by itself. Enumeration is complete and, outside a
small domain, unaffordable. A system can be perfectly repeatable and
consistently wrong, and nothing measured without truth will show it.

**Misses it repeats and misses it does not.** Reliability and
validity meet in one count. For a reader and a harmful unit, two
draws give three cases: convicted twice, convicted once, missed
twice. A unit convicted once was within the reader's reach and was
missed once by chance. A unit missed twice is an **observed repeated
miss**, and no more than that. It is not a demonstrated incapability
and not yet a blind spot: a reader with a chance of 0.3 per draw on
a unit misses it twice half the time, and two straight misses leave
any chance below 0.78 possible. The first wording of this section
called such a unit a "consistent miss". The owner and the other lab
both objected, and they were right. §7.1 says what repeated misses
can show. The split still matters because the cures differ.

| Failure on a harmful unit | What it is | The cure | What does not help |
|---|---|---|---|
| Miss by chance | The reader can find it and did not this time | Draw the same reader again | |
| Low chance for this reader, private | Its chance per draw on the unit is small or nil; another capability finds it | Add that capability | Repeating the reader, the less so the smaller its chance |
| Low chance for a whole kind | No model reader finds it and an instrument does, or the reverse | Add the other kind | More members of the same kind |
| Dark | Nothing at budget finds it | Enumeration, where it can be afforded | Everything else. Its size can be known only through planted truth |
| False alarm | "Harmful" said of a harmless unit | The judge removes it for the price of running a witness | |
| Repeated false acquittal | "Harmless" said of a harmful unit in every draw taken | A counterexample from any source: a planted unit of known truth, or a witness found by another capability | Replication; agreement among like readers |

The table is a set of hypotheses about cures. Which row a unit
belongs to is never observed. It is inferred from counts, with the
error §7.1 describes.

Every row is a count for each capability and for each team, so a
team has a profile: how much of what it misses is of each kind.
That profile is what a verifier would need in order to choose its
next move, and it is the form in which this study would hand its
result to one.

**The prescription is itself a hypothesis, in two parts.** First,
that a unit missed twice mostly stays missed. Two draws cannot test that on
the units they define. On local routes, where a further draw costs
no tokens, a third and a fourth draw of the base cell test it
directly, if the owner allows the time. Second, that a different
kind of capability reaches a reader's consistent misses better than
a similar reader does. For each reader the report gives the share
of its twice-missed units convicted by the ordinary portfolio at
budget, by a reader of the other price class, and by a reader of
its own class from another vendor, each with its cost. The
registered prediction is that order. If a similar reader does as
well as a different kind on those units, the distinction between
repeated misses and misses by chance has no practical use here, and
the report will say so.

### 7.1 What repeated misses can and cannot show

**One unit.** After k straight misses in independent draws the
reader's chance per draw on that unit is below 1 − 0.05^(1/k) at
95%, and nothing stronger follows: 0.78 after two misses, 0.63 after three, 0.45 after five,
0.26 after ten. Showing a chance below 0.10 takes 29 straight
misses, and below 0.05 takes 59. No single unit will be shown to be
beyond a reader by the draws this study can afford, so "demonstrated
incapability" is not a category here. The categories are "found",
"missed in every draw taken, of k", and for populations the
estimates and limits below.

**A population.** Let one reader be drawn k times on harmful units,
and let h0, h1 and h2 be the numbers found in none, one and two of
the draws. An earlier version of this section said that these
counts bound what the next draw will do and need no model. The
other lab showed that both statements were wrong. They are
withdrawn, and what replaces them is in four parts.

*The repeat model.* Each unit has its own fixed chance of being
found in a draw. Draws of a unit are independent, and units are
independent of each other. The chances may differ from unit to unit
in any way, and their distribution is unknown. This is an
assumption about readers and not a fact about them. It rules out a
call that goes well or badly as a whole, which §9.2 does not rule
out. The next three parts are conditional on it.

*What holds under it.* Let T be the expected number of never-found
units that one further draw finds, and let z, a and e be the
expected values of h0, h1 and h2. Then

```
(k−1)·a² / ( k·((k−1)·a + 2·e) )   ≤   T   ≤   z·a / (k·z + a)   ≤   a / k
```

The first two inequalities follow from the Cauchy–Schwarz
inequality applied to the unknown distribution of chances. The
last expression, a/k, is the Good–Turing estimate of the chance of
a new find. The first is the inequality behind Chao's lower bound
for unseen species. All of them are inequalities between expected
counts.

*What does not hold.* With the observed h0, h1 and h2 in place of
z, a and e, the expressions are **plug-in estimates and not
bounds**. The other lab's example: 84 units, each with a chance of
0.01. All 84 are missed twice with chance 0.99^168, which is
0.185. The upper expression is then zero, while a third draw is
then expected to find 0.84 units (0.82 reckoned before the draws
are seen). Measured over six made-up worlds and
two, three, five and ten draws (`asm01/recapture_sim2.py`, 4,000
repetitions): T lay below the lower expression in 4% to 56% of
runs, and above the upper one in 0.3% to 95%. Where the chances
are alike the two expressions nearly coincide and each is on the
wrong side about half the time. The earlier script,
`recapture_sim.py`, printed averages of the two expressions and
called them bounds. Its counters of misses were set to zero and
never updated, so it had measured no coverage at all. The other lab
found that by reading the code.

*Limits with a stated error.* h1 is a sum over units of independent
0/1 variables with unequal chances, and so is h2. For such a sum
there is a limit with a proof behind it, which the other lab
supplied: the Chernoff bound, inverted. Let S be the sum and μ its
mean. The chance that S is at least s, for s above μ, or at most s,
for s below μ, is no more than exp(−D), where
D = μ − s + s·log(s/μ). So for an observed count s the upper limit
U(s) is the μ above s at which D reaches log(1/α), and the lower
limit L(s) is the μ below s at which it does. Each misses with
chance at most α, whatever the unequal chances are. For s = 0, L is
zero and U is log(1/α), which is 3.0 at 5%. This is textbook
material. Under the repeat model:

- T is at most U(h1)/k, with U taken at 5%.
- T is at least the first expression at a = L(h1) and e = U(h2),
  each taken at 2.5%. The two are joined by a union bound, so h1
  and h2 need not be independent of each other.

Each end then has an error of at most 5%. If both ends together are
to hold at 95%, each is taken at half that. Measured on the same
six worlds and the same draws (`asm01/recapture_sim3.py`): T was
above the upper limit in at most 1.3% of runs and below the lower
in at most 0.1%. The price is width, as the table below shows.
When no unit was found exactly once the upper limit is 3.0/k. After
two draws that is one and a half new finds expected from a third,
which is the right reading of "nothing was found once", and it is
not zero.

An earlier version of this part used the exact limits for a Poisson
count. They are kept beside the baseline as a candidate and no
more. They are narrower, by a tenth to a fifth at the upper end. In
the same runs they missed in at most 2.5% above and 0.6% below.
In each of 2,076 vectors of unequal chances that were checked
exactly, they missed in at most 3.9% at a nominal 5% and 2.0% at
2.5% (`asm01/limit_checks.py`). That is a finite check of the cases
tried. It is not a proof that Poisson limits are cautious for every
such sum, and no claim of coverage rests on it.

Three cautions, for both kinds. The limits are for T, the
expectation reckoned before the draws. They are not limits on the
expected yield given which units were in fact missed: in the same
runs that was above the baseline's upper limit in up to 3.9% and
above the candidate's in up to 6.8%. They are not limits on the
number a further draw will in fact find, which was above them in up
to 18% and 24% of runs. And they stand or fall with the repeat
model: the shared coin of §9.2 defeats them as it defeats every
bound computed from units.

The share of units on which the reader has no chance at all is at
most 1 − μ1²/μ2, with μ1 the expected share found per draw and μ2
the expected share found in both of two draws, and nothing bounds
it below except zero. With observed shares in their place that too
is a plug-in estimate. **Two draws cannot tell a population of
impossible units from a population of merely hard ones.** More
draws can, and so can a capability of another kind.

A synthetic illustration (`asm01/recapture_sim.py`; made-up
chances, 84 units, 2,000 repetitions, one reader; "within reach"
means a chance of at least 0.15 per draw). The last three columns
are from `asm01/recapture_sim2.py` and `asm01/recapture_sim3.py`,
4,000 repetitions on the same draws, and are averages over runs:

| Made-up world | Units missed twice | Of which in truth within that reader's reach | A third draw finds | Plug-in estimates (not bounds) | Proved limits under the repeat model, each end at 5% | The Poisson candidate |
|---|---|---|---|---|---|---|
| Mostly easy or impossible | 38 | 6% | 2.5 | 1.4 to 5.9 | 0.2 to 12.8 | 0.4 to 11.1 |
| Many middling units | 45 | 37% | 5.8 | 3.4 to 8.0 | 0.7 to 16.3 | 1.1 to 14.3 |
| No unit impossible | 27 | 100% | 7.2 | 4.6 to 9.0 | 1.2 to 21.3 | 1.7 to 19.0 |

The same kind of count, "missed twice", is 6% recoverable in one
world and 100% in another, and two draws do not say which world
this is. In the middle world 18% of the units missed five times and
4% of those missed ten times were still within reach.

**What will be done about it.**

1. Every count of units missed twice is reported with the limits
   beside it and the repeat model named, and with the plug-in
   estimates labelled as estimates. Wherever a third or later draw
   exists, the estimates, the limits and the repeat model itself
   are scored against it. On local routes a further draw costs no
   tokens, if the owner allows the time.
2. The instrument-audit researcher holds five runs of the same
   models on fixed items, from their own study. This lab has asked
   for one table from that cache, with no new run: for each model,
   the number of items answered correctly in 0, 1, 2, 3, 4 and 5 of
   the five runs. Under the repeat model that table gives the first
   five moments of the distribution of chances on real data. This
   section first said that it also gives the error of a two-draw
   label. The other lab showed that it does not: two sets of five
   runs can have the same table and the same run totals while, of
   the items missed by both of the first two runs, the later runs
   find two of three in one set and none of one in the other
   (its example, reproduced in `asm01/limit_checks.py`). What the table does determine is a
   figure pooled over all ten choices of the two runs. With h_j the
   number of items correct in j runs, of the cases "missed by both"
   the share found by one of the other three runs is
   (6·h1 + 3·h2 + h3) / (10·h0 + 6·h1 + 3·h2 + h3). That is a ratio
   of totals over the ten pairs, so each pair counts in proportion
   to the items it missed. It is not the plain average of ten
   recovery fractions, and it is reported as "pooled over pairs".
   For one pair
   fixed in advance, the first two runs in the order they were
   made, two further counts are asked for: the items missed by
   both, and of those the items found in any of runs three to five.
3. No decision of §9 uses the label "blind spot". H9 and the ladder
   use counts of convictions, which do not depend on it.

**Three tests that must not be merged.** This is the other lab's
correction. A judge-accepted witness, run again against the frozen
program, gives the same answer every time; that is the only sense
in which a certified conviction is repeatable. A fresh draw of the
reader may or may not find a witness again: a sound judge with a
reader that succeeds half the time gives a conviction status that
differs between draws half the time. And the union of witnessed
convictions over draws can only grow. They are reported as three
figures: witness replay, where any difference is an instrument
failure; fresh-draw agreement, which is the reliability of §7; and
the growth of the union by draw.

**Can completeness be estimated without truth?** A deployed
verifier has no table. Software inspection has thirty years of work
on the substitute: capture and recapture estimates the defects left
in a document from the overlap between inspectors (§2). Its own
evaluations found the limits. With fewer than four inspectors no
model was accurate enough, and the estimates ran low. Defects
differ in how easily they are found, and inspectors are not
independent; both push the estimate down. A defect that no
inspector could find leaves no trace in any overlap. HRZ-02 met the
last of these: two readers with the same blind spots gave an
estimate that nothing was left.

Three things here differ from a room of human inspectors, and they
are where this study could add something.

- **A reader can be reset.** A person cannot read a document for
  the first time twice. A model reader can: the same reader, the
  same bytes, no memory. So occasions can be bought. The chance per
  unit within one reader can be measured directly. And the
  independence that fails between human inspectors holds between
  resets by construction, up to the serving stack.
- **A deterministic instrument is an inspector with no chance in
  it.** Its reach is an exact set, known on the whole pool at no
  token cost. What an estimator assumes about it can be checked.
- **Truth is exact.** Every estimate can be scored against the true
  count, for every estimator, pair and class of defect.

The inspection studies also scored estimators, on documents with
known defects. What would be new is only the combination with
resettable readers and exact instruments. No more is claimed until
the primary papers have been read.

To be scored against the table, with no added read: Chapman's
estimator for every pair of occasions; Chao's lower bound and the
first-order jackknife for each reader's own draws and for all
occasions pooled. Registered predictions: two occasions of any kind
underestimate by a quarter or more; two draws of one reader do no
better than two different readers; pooling capabilities of
different kinds comes nearest; nothing recovers units that no
capability reaches.

The synthetic illustration shows the shape those predictions
expect. It is no evidence for them. Estimates are a share of the
true count:

| Made-up world | Two readers, one draw each | One reader, two draws | One reader, ten draws | Five capabilities, nine occasions | Share any capability could reach |
|---|---|---|---|---|---|
| Mostly easy or impossible | 0.59 | 0.56 | 0.73 to 0.93 | 0.90 to 0.93 | 0.75 |
| Many middling units | 0.57 | 0.53 | 0.79 to 0.82 | 0.88 to 0.94 | 0.76 |
| No unit impossible | 0.76 | 0.76 | 1.01 to 1.04 | 0.98 to 1.04 | 1.00 |
| All chances alike | 1.00 | 1.00 | 1.00 | 1.00 to 1.06 | 1.00 |

Where no unit was impossible, four to six resets of one reader gave
0.92 to 1.01, which is the literature's "at least four inspectors"
bought with a single reader. Where some units were beyond the
reader, more resets converged on that reader's own reach and not on
the total. Pooling different kinds came nearest, with a fifth to a
half of the error of any pair.

If this holds on the benchmark, the practical rule is an estimate
in two levels that human inspection could never run: resets to
measure each reader's own reach, different kinds to measure the
union, and planted truth to size what nothing reaches. If it fails,
the report will say that overlap estimates are no better for
machine readers than for people.

**Policies.** Each chooses whole reads, on the other programs, and is
scored on the held-out program, in every direction.

| Policy | Rule |
|---|---|
| Accumulate | The participant with the best recall alone, drawn again |
| Rank | The k base reads with the best recall alone |
| Assemble | Exact search: of all sets of capabilities within the budget, the one with the most convictions on the other programs; ties go to the cheaper. The roster is small enough to search. Greedy by gain per unit of cost is shown beside it as a comparator and carries no guarantee under a budget, since a cheap small set can crowd out a dear complete one (§2). A set that is best on the other programs is not thereby best on the held-out one, and no guarantee is claimed out of sample. For the verdict of H5 the unit of cost is one read; each currency is shown beside it |
| Assemble by plants | The same rule, taught on the mechanical units of the same program, scored on that program's K3 and K4 units |
| Ordinary portfolio | No reader. D2, D1p, D3 and D1 together at the execution budget, in an order fixed on the other programs. The strongest baseline that needs no model |
| Enumerate | D6, wherever the execution budget admits it |
| Hindsight | The best set, chosen with the answers. An upper bound |

**Replay and execution are different things.** Scoring a whole-read
policy from the matrix is exact, because every capability read every
unit in the packs it would have read anyway. A policy that sends
only some units to a reader is not like that: the selected units
would be read in new, smaller packs, and re-packing can change what
a reader finds. Routing by unit is therefore reported in stage 2
only as a replay under the stated assumption that re-packing changes
nothing. Running it for real, and comparing the result with the
replay, is stage 3 and needs the owner's word.

**Every policy is charged** for all calls including failed and void
ones, tool and judge executions, and whatever its predictor needed.
A predictor built from two readers' disagreement on unlabelled units
costs both those reads. Reads used only to teach a policy are
reported apart as calibration cost.

**Predicting a pair's gain** on a held-out program, without its
truth: from the gain on other programs; from disagreement on
unlabelled units, with its cost; from metadata alone.

## 8. Economics

The researcher working on the economics of added reasoning and
computation has not yet answered, and this lab knows that work only
by its title. Nothing here presumes its results. The section fixes
what will be recorded so that their definitions can be applied to
the same records, and §13 lists what is asked of them. Where no
answer arrives before the freeze, the defaults below are registered
as defaults and labelled so.

- **Effect and cost are kept apart.** Effect is a count of
  convictions on a stated population. Cost is reported in each
  currency. They are divided only as described below.
- **Currencies, never merged and never counted as votes.** Tokens as
  each route reports them, by channel, gross and net of a measured
  idle baseline. Elapsed seconds. Program executions. Money at dated
  list prices where a price exists; a route with no incremental
  spend also gets a hypothetical price, labelled as such. Processor
  or accelerator seconds for local routes. Each currency answers its
  own question. Agreement between two of them is not replication.
- **Cost per added conviction** is reported only where at least one
  conviction was added. Where none was, the report says "none
  observed" and gives a lower bound on the cost per conviction from
  the upper bound of §9, under the sampling model stated there. In
  any comparison both sides use the same rule for allocating a
  call's cost to its units. HRZ-02 §19.F corrects the earlier
  example that did not.
- **The execution ratio.** Every budget has two parts: reader cost,
  and program executions as a share ρ of the domain. Results are
  reported at ρ of 0, 0.0005, 0.005, 0.05 and 1. At ρ = 1
  enumeration is affordable, is entered as a competitor, and is
  expected to win; the report will say so. The decisions of §9 are
  taken at ρ = 0.005, where no method, reader-directed or
  mechanical, can afford brute force. That regime stands in for
  real software, whose input space no one can enumerate. The
  benchmark cannot show that results at ρ = 0.005 carry over to
  such software, and §14 says so.
- **Absolute budgets beside every ratio.** A ratio can manufacture
  a win, so each result at a ratio is shown with the absolute
  numbers behind it: program executions, processor seconds, reader
  tokens, calls and elapsed time. On this benchmark enumeration
  costs processor seconds, and the report says so first: here brute
  force is the cheapest complete method and no reader is needed.
  ρ = 0.005 is a device that stands in for targets nobody can
  enumerate. Every verdict of §9 is therefore shown at each ρ of the
  grid, so that a reader sees where it changes, and a verdict that
  holds only under the device is labelled so.
- **A strong ordinary baseline, with its calibration cost.** Before
  a reader is credited with any gain it is set against the ordinary
  portfolio of §7: example suite, boundary and partition inputs,
  contract relations and random inputs together at the same
  execution budget. What it cost to build and tune that portfolio
  (lines written, time, executions spent on development units) is
  its calibration cost, counted as a reader's qualification calls
  are counted as the reader's. The budgeted instruments that run
  first in H5 include this portfolio, so no gain in H5 is a gain
  over less than it.
- **What is charged, and to whom.** ρ is the allowance of the whole
  portfolio of instruments together, not of each. Tracing and search
  spent to direct an instrument (D1r) are executions inside it.
  Judge executions, calibration on development units, and failed
  and void calls are charged to the policy that caused them. The
  two reads of H5 need not cost the same, and each side's cost is
  shown in every currency. A win at ρ = 0.005 is labelled
  "budget-constrained on this corpus". Where enumeration is cheaper
  end to end, it wins the practical comparison and is reported as
  the winner.
- **Equal resources.** A mixed team is compared with frontier-only
  portfolios at the same budget, and not only with single frontier
  reads or with every frontier read (§9.4, H9e).
- **A stopping rule.** Stop adding checks when the upper bound of
  the best remaining addition, at the owner's stated value of a
  conviction, is below its price. Scored as a policy.
- **Two curves.** The instruments at five values of ρ give the curve
  for computation. The reasoning-effort arm would give the curve for
  reasoning. It is a candidate; its execution is decided after
  stage 0.

## 9. Decision rules

### 9.1 One primary question

**H1. A different vendor's read adds at least δ = 0.05 more than a
second read by the stronger vendor.**

For each pair of participants from different vendors, s is the
member with the higher recall on the other programs and w the other.
For each primary unit, the score is the share of draw pairs in which
w convicts and s does not, less half the indicator that s's two
draws differ. The statistic Δ₁ is the mean score over pairs and
units. In words: what the weaker vendor's read adds to the stronger
vendor's read, less what the stronger vendor's own second read
adds. Under pure rank, with nested abilities, it is below zero. The
margin of 0.05 is one hard defect in twenty.

**Ties (added 2026-12-13 as a proposal; adopted the same day).** The
two recalls can be exactly equal. In the synthetic worlds of §9.3
other than pure rank they were in one comparison in 21 to one in 11,
and the paragraph above does not say what happens then. The
simulations gave the tie to whichever participant was listed first,
without saying so, and inside the resamples of §9.2 a tie occurs in
nearly every run. The proposed rule: on that program a tied pair
scores the mean of the two ways round, in the sample and in every
resample. The result then cannot depend on the order of a list. §21
gives the measurements.

Adopted 2026-12-13. The other lab worked the hand case of §21 by
arithmetic, read the code and agrees (§22). The two recalls are
compared as whole-number counts of convictions over the same units,
in the sample and in each resample, so no rounding decides a tie.
Giving the tie to the first listed is kept only to reproduce earlier
outputs. The registration names the rule in force before any
confirmatory read.

**Pairs that did not read the same units (left open on 2026-12-13;
settled the same day by the next paragraph).** §4.5 compares
every pair on the units both read, and the paragraph above takes a
mean "over pairs and units". Where some participants skip the
extension, those two sentences do not define one number. §21 states
the choice. Until it is made the draft module refuses such input.

**Pairs that did not read the same units (agreed with the other lab
2026-12-13; §22).** A participant has read a unit when both of its
draws on that unit exist. A unit it has not read is missing for that
participant. It is never counted as "not convicted". For a primary
unit i, E_i is the set of pairs from different vendors whose two
members have both read i. For a pair in E_i the stronger member is
chosen by recall on the units of the other programs that both
members read, with ties as above. The score of unit i is the mean,
over the pairs in E_i, of the pair's score on i. Δ₁ is the plain
mean of the unit scores, every unit with the same weight. Where
everyone read everything this is the statistic of the first
paragraph.

Four conditions go with it. First, if E_i is empty for a primary
unit, or a pair has no unit in the other programs that both members
read, H1 is "unresolved" and the report says why. No unit is dropped
and no stronger member is chosen some other way. Second, the rule
that decides who reads what, the cost cap included, is frozen before
any confirmatory outcome exists. Coverage that follows from that
rule is known before the confirmatory draw, so an empty E_i shows at
registration, where the owner can still change the cap or the
roster. After the draw nothing is changed. Third, a pack lies inside
one half (§6). Fourth, the report gives the core and the extension
separately beside the pooled figure, each participant's coverage,
the number of pairs behind each unit, and the weight of each half in
the pooled figure, which is its share of the units. The pooled
figure describes the mixture of pairs that the budget allowed. It is
not what the full roster would have shown on every unit, and the
report says so.

The draft module does not have this rule yet and still refuses input
with unread units. How a resample is treated when a pair's common
units are all absent from it is settled when the rule is written
into the module (§22).

Written into the module later on 2026-12-13 (§23). A resample in
which a pair's common units are all absent is kept, and is counted
at the worst value for each end of the interval: the lowest possible
score for the lower end, the highest for the upper. The report gives
the number of such resamples out of the total, the cause, and
whether units or packs were being resampled. A pack whose removal
leaves the statistic undefined is named with the reason, and the
headline then gives neither a verdict nor a sign. The other lab
supports both in its seventh message, with a limit that this lab
accepts. Counting at the worst value is an envelope: whatever scores
inside the range the undefined resamples might have had, the
percentile interval would lie inside this one. It says nothing new
about how often the interval covers the truth.

| Verdict | Condition on the interval [L, U] |
|---|---|
| Supported | L > δ |
| Refuted | U < δ |
| Unresolved | otherwise |

The sign is reported on its own line: above the floor if L > 0,
below it if U < 0, otherwise sign unresolved. "Above the floor and
practically small" is a possible and coherent outcome. No interval
can both support and refute.

Every verdict is computed with 5% in each tail and again with a
nominal 2.5%. The second is a sensitivity check and not a level of
confidence: §9.2 shows a nominal 2.5% missing in up to 7% of
samples. A verdict that holds at both is reported as "survives the
nominal-2.5% sensitivity". One that holds only at 5% is reported as
"at 5% only" and is never cited without that label. An earlier
version called the first kind "firm". The other lab objected that
the word claims more than the scan supports, and it is withdrawn.

**The confirmatory headline** must also survive the packs. If
leaving out any one pack changes the verdict, or if the interval
from resampled packs gives a different one where there are at
least eight packs, the headline is "unresolved". The sign line is
held to the same two checks; every simulation of §9.3 already did
this, and the sentence was missing here until 2026-12-13. The
verdict of the unit rule and its 2.5% sensitivity are shown beside
it, with the pack named. Stage decisions (§10) and summary lines rest on the
headline. This is the other lab's call on the choice that §9.2 had
left open. §9.2 gives this lab's reason for accepting it and §9.3
what it costs.

Every verdict is a statement at the second of the three levels of
§9.2: about the pool, under the calls as they went, on conditions
listed there. It is worded "in these reads". What a fresh read by
the same configurations would show is the third level, and §9.2
says why nothing about it can be resolved here.

Reported beside it, as a secondary description: the same contrast
over all ordered pairs, which includes plain differences of
strength.

### 9.2 The interval

- Resample units with replacement within program and within core or
  extension, keeping every capability's outcomes for a unit
  together. 10,000 resamples. Added 2026-12-13, because the text
  did not say (§21): each pack left out gets the same number of
  resamples, and so do the resampled packs; packs are resampled
  within program; the verdict with a pack left out is the one at
  5%; and the seed of the analysis is derived from the seed of the
  confirmatory draw (§4.5), so it is fixed before any confirmatory
  read.
- **Inside every resample, re-derive every choice that was made from
  data**: which member is stronger, which instrument or set a policy
  picked.
- The interval is the 5th to 95th percentile: 5% in each tail. The
  2.5th to 97.5th is computed beside it.
- **It is approximate, and by this much.** A resampling interval
  carries no guarantee at this size. For a score that takes two
  values the error can be calculated exactly, with no sampling
  (`asm01/rule_sim2.py bounded`). The table gives the share of
  samples in which one end of the interval falls on the wrong side
  of the true mean, over true means from 0.005 to 0.5: the worst
  true mean, then the average.

  | Units | Resampling, nominal 5% | Resampling, nominal 2.5% | Exact interval for a share, 5%: worst |
  |---|---|---|---|
  | 60 | 0.112, 0.055 | 0.072, 0.029 | 0.050 |
  | 84 | 0.117, 0.059 | 0.066, 0.029 | 0.050 |
  | 120 | 0.125, 0.057 | 0.067, 0.030 | 0.050 |

  A nominal 5% is therefore up to 12% in fact, and a nominal 2.5%
  is up to 7%. Three things follow. Where a score takes only two
  values, the exact interval for a share is to replace resampling.
  That step is so far written only here. The `procedure` of
  `rule_sim2.py` does not contain it: the score it simulates takes
  more than two values, and the last column above comes from a
  separate routine. The analysis script frozen in stage 0 must
  contain every step of this section, and the checks of §9.3 are
  to be run again on that script, end to end, before anything is
  frozen (§10). A draft of that script now exists and contains the
  step, for a score declared two-valued by its definition
  (`asm01/analysis.py`, §21). Elsewhere every verdict is given at
  both levels, and the second is a sensitivity check and no more (§9.1). And no
  miss rate in this document is a guarantee: each is an estimate
  from 400 synthetic runs per cell, with a standard error near
  0.01, in worlds this lab made up.
- **Nearly constant scores.** Draft 2 replaced a score that was the
  same on every unit by that score plus or minus 1 − 0.05^(1/n).
  The other lab showed that this is wrong. Take a score of −1 with
  chance 0.97 and +1 with chance 0.03, so that the mean is −0.94.
  All 84 units score −1 with chance 0.077, and the old upper end,
  −0.965, then excludes the truth. The corrected bound needs
  independent trials, and a score that lies between its least and
  greatest possible values, lo and hi. The units of this study are
  not independent trials, and the next item says what they are; an
  earlier wording here said "exchangeable", and the other lab showed
  that exchangeable is not enough. Let c be the most common score and m
  the number of units with any other score. With q the exact one-sided 95% upper bound for a share of
  m in n (for m = 0, that is 1 − 0.05^(1/n); 97.5% is used for the
  2.5% level), the mean lies between
  c − (c − lo)·q and c + (hi − c)·q. Where m is below five, each
  end of the interval is the more cautious of this bound and the
  resampling percentile. On the example the upper end becomes
  −0.930 and the miss rate falls from 0.077 to zero. "No events in
  59 units" is the right reading only for a score that is zero on
  every unit, or for a plain count of events. Two qualifications
  from the other lab. The anchor c is taken from the data. Under
  independent draws from one fixed, finite set of possible scores
  that choice is harmless: fewer than five of 60
  or more units can differ from a value only if that value has
  chance above one half, except with probability below 10^-12, and
  at most one value has chance above one half. So choosing the
  anchor adds less than 10^-12 for each possible score to the error
  of the bound with the right anchor fixed in advance. The other
  lab accepts the argument on exactly that condition, and points
  out that the condition is not this study's: its scores are drawn
  by program, without replacement, and some depend on choices made
  from data. The next item takes those one at a time. And the
  switch at five, joined to a resampling interval, is a procedure
  and not a guarantee: its error is known exactly only for
  two-valued independent scores (the table above includes the
  switch and the chosen anchor) and by simulation otherwise.
- **Three levels, and what each assumes.** The other lab's second
  example: let one coin with chance 0.1 decide the score of all 84
  units together. Nine times in ten every unit scores zero and the
  bound says "below 0.035", while the mean is 0.1. No bound computed
  from units survives that. There were not 84 trials; there was
  one. The same holds, less extremely, whenever a call can go well
  or badly as a whole: if each of six calls independently has
  chance 0.1 of finding everything in it, all six find nothing with
  chance 0.53. An earlier version of this item named two targets,
  "these reads" and "fresh reads". The other lab showed that the
  first ran two things together, arithmetic on the units read and
  an extrapolation to the pool, and that the extrapolation had been
  given a sampling model it does not have. There are three levels.

  *1. The units read.* Counts and differences on the units that
  were read, by the calls that were made. This is arithmetic. It
  carries no interval and assumes nothing beyond the instrument
  contract of §6.

  *2. The pool, under the calls as they went.* What those calls
  would have found on the rest of the pool. This is an
  extrapolation, and it is conditional on three things.

  (a) *The sampling design, used as it is.* Units are a seeded draw
  without replacement within each program, split by seed into core
  and extension and placed in packs by seed. That is not
  independent sampling. The number of units of a kind in such a
  draw is hypergeometric, not binomial. In every case that was
  checked exactly, the binomial bound of the last item was the more
  cautious of the two: for samples of 28, 42, 60 and 84 from pools
  of one unit more than the sample up to thirty times it, its
  worst miss was 4.8% at a nominal 5% and 2.4% at 2.5%; and for
  a sample of 60 from pools of up to 10,000 the anchor figure was
  4.0 × 10^-13 against 4.5 × 10^-13 (`asm01/limit_checks.py`). That
  supports the pool sizes and counts that were checked. It is not
  a claim about every pool, and the check is run again at the
  actual pool sizes once pools exist (§10). Resampling with
  replacement leaves out the correction for a finite pool, which
  makes its spread too wide and not too narrow.

  (b) *A fixed outcome for each unit in each call.* A unit's result
  must not depend on which other units share its call, and the
  state of a call must not be caused by what is in it. Neither is
  tested in the main design; the re-shuffled packs of §5.2 would
  test the first and are in reserve. Granting both does not make
  units independent of the state their call shares, and an earlier
  wording here implied that it did. The states of the calls are
  taken as given. A call that went badly stays in, and the
  statement is about these calls, however unusual they were.

  (c) *A score that is a fixed property of the unit.* One
  capability's conviction of a unit is such a score. So is the
  score of a policy taught on the other programs, one held-out
  program at a time and given the units of the others. A statistic
  that picks its stronger member on the same units is not, and
  neither is a figure pooled over directions that share units. For
  those the interval is a procedure, and its error is known only
  from the simulations of §9.3.

  Resampling of units, the bound above and every verdict of §9.1
  are at this level, with these conditions attached. "In these
  reads" means this.

  *3. Fresh reads.* What the same configurations would find if read
  again. Here the trials are calls. On the plan of §12 one read of
  the primary units is four to six calls, and each reader is read
  twice. With no event in G independent calls the bound is
  1 − 0.05^(1/G): 0.53 at four calls, 0.39 at six, 0.26 at ten, and
  below 0.05 only from 59. So no verdict of this study about fresh
  reads can be resolved, whatever the units show, and "unresolved
  for fresh reads" is the standing answer. The evidence the study
  does carry at this level is reported as description: the estimate
  for each pairing of draws taken alone, and the pack checks of the
  next item. The checks of §9.3 scored the unit interval against
  the value over fresh disturbed calls and it held to the rates
  shown there, but their disturbances removed part of a call's
  finds. None let a call succeed or fail as a whole, and against
  that kind the unit interval fails as the example shows.

  The levels answer different questions. The first says what was
  found. The second says what these calls would have found on the
  rest of the pool. The third says what to expect next time, and it
  is the one a buyer of verification cares about. The honest size
  of this study is the first as arithmetic, the second with its
  conditions stated, and a described, unresolved account of the
  third. Resolving the third takes more calls, not more units:
  smaller packs, or more draws. The instrument-audit researcher's
  cache of five whole runs per model can show, with no new call,
  how far a run moves its units together: the spread of the five
  run totals against the spread that independent units would give
  (§13).
- **Packs.** Units in one call share a context, so one disturbed
  call can move several units together. Draft 2 said that a verdict
  which changed when any pack was left out, or under resampling of
  packs, would count as unresolved. The other lab pointed out that
  this had never been run: the simulation resampled units only, its
  packs mixed programs, and the fallback did not exist. It has now
  been run beside three alternatives (§9.3). In the worlds tried,
  the veto cut wrong verdicts from at most 0.037 to at most 0.005,
  and cost up to 57% of the power. Requiring 2.5% instead cut them
  to at most 0.018, cost up to 30%, and never cost more than the
  veto. Requiring the pack-resampled interval to agree did not
  lower the worst rate of wrong verdicts at nine or ten packs. It
  took at most 0.03 from the power with no disturbance and up to
  0.17 under the heaviest, and it cannot be done at six packs.
  On those figures this lab proposed the unit rule, with the pack
  checks as a diagnosis and not a veto. The other lab read §9.3 and
  called it the other way, and its call is adopted. **In a
  confirmatory headline, a verdict that the packs disagree with is
  unresolved.** The verdict is recomputed leaving out each pack in
  turn, and from the interval of resampled packs where there are at
  least eight. If either differs, the headline is "unresolved"; the
  report names the pack, shows that call's record under the checks
  of §6, and gives beside the headline the verdict of the unit rule
  and its nominal-2.5% sensitivity. This lab's reason for accepting
  it: the worlds of §9.3 gave the veto little to do because none of
  them let a call succeed or fail as a whole, and that is the one
  kind of dependence the unit rule cannot see (the last item). The
  veto is the only check here that asks whether a verdict is
  carried by a single call. It does not ask whether every call went
  unusually well, and nothing in this design can. The price is in
  §9.3: up to 57% of the power. Nothing is registered. (Added
  2026-12-13: counted on both sides, the sign line shows the veto
  doing work in these worlds as well, and its price through the
  draft module is up to 63%;
  see the third check in §9.3.)
- **Which true value.** A statistic that first picks the stronger
  member on a finite sample does not estimate what it would be with
  unlimited units. It estimates its own expected value at this
  sample size. The checks compute both and score the interval
  against the second. The two differed by at most 0.021, in the
  pure-rank world under the heaviest disturbance of calls.
- **Target.** The interval is for these participants and these
  programs' pools. Participants are fixed, not a sample of vendors.
  Four or six configurations do not identify an effect of "family"
  in general, and no such claim is made. Pairs that share a
  participant are dependent; resampling units with all columns kept
  together carries that dependence, and resampling pairs would not.
- Each program direction is reported separately beside the pooled
  figure.

**Packs, where some participants read only the core (added
2026-12-13; open).** The packs of a program are resampled together,
core and extension alike. A resample can then hold no core pack of a
program, and for a pair with a member that read only the core the
choice of the stronger member is undefined on the other programs
(§9.1). §23 gives the exact share of such resamples for each layout:
11.7% with two programs of two core and two extension packs, which
is over the level, so that the interval is the whole range; 3.1%
with three and three. Resampling packs within program and half
removes the case. The two labs have not chosen, and until they do
the module follows this section as written and counts such a
resample at the worst value for each end. One constraint holds
either way: with two programs, a program whose core is one pack
leaves the statistic undefined whenever that pack is left out.

**Packs: what the two labs now hold (added 2026-12-13, §25; not
registered).** The other lab chose the second way and set a
condition on it. Packs are resampled within program and half where
the sample has halves, and within program where it has none. In
every resample each stratum keeps the share of the sample that the
registration gives it: the weights of its units are rescaled so that
the stratum counts for as many units as it holds in the sample, in
the statistic and in the choice of the stronger member alike. The
module does this as an option and compares the two recalls exactly.
Its default is still this section as first written, so that earlier
outputs can be made again, and a registration would name the option.
Before any read the registration shows, on the actual packs of
primary units:

- at least two packs in every program and half that is not empty,
  and with halves at least two core packs in each program;
- for each pair of a contrast, the primary units both members are
  assigned to read, by program, with each pack left out in turn, and
  that the statistic is defined each time;
- that a sample with no events would be refuted by the unit rule,
  and would still be with its largest pack left out (§9.3).

The floor of two packs is an operating condition. It keeps the
statistic defined when a pack is left out. It is not a claim that
two packs in a stratum calibrate an interval. The veto of a pack
whose removal changes the verdict or leaves the statistic undefined
stays, and so does the envelope for undefined resamples. More packs
are bought only inside the budget. The primary target, the rule of
allocation, the weights and the pack layout are frozen together. If
the budget cannot support a verdict, the report says so before any
read, and the veto is not weakened to obtain one. One point is open:
whether the verdict with a pack left out should also be computed at
registered shares. This lab leans against, for the reasons in §25.

### 9.3 What the rule can and cannot detect

**The first check, kept as it was written.** Its packs mixed
programs and it resampled units only, so it says nothing about
packs, and its "at most 4.5%" is the largest of a set of estimates
and not a bound. The second check, further down, replaces it
wherever the two differ.

Draft 1 said the design could "see a difference of roughly 0.15".
That was not justified and is withdrawn. The rule was run on
synthetic data instead (`asm01/rule_sim.py`, with its outputs; no
benchmark or reader is involved). Three interval procedures were
compared at a nominal 5% in each tail. Holding the stronger member
fixed, with either a percentile or a studentised interval, missed
the true value in one tail in up to 15% and 14% of runs. Re-deriving
the choice inside each resample missed in at most 4.5%, with one
exception: in the nested scenario its lower end lay above the true
value, which is negative there, in up to 16% of runs. It never
crossed zero there, so no verdict was wrong. That is the procedure
of §9.2. Elsewhere it is conservative.

Four vendors, two programs, share of 400 synthetic runs per cell:

| True Δ₁ | Units | Supported | Refuted | Above floor |
|---|---|---|---|---|
| 0.00 (re-run noise only) | 60 / 84 / 120 | 0 / 0 / 0 | 0.69 / 0.88 / 0.96 | 0.01 / 0.01 / 0.01 |
| −0.02 (pure rank, nested) | 60 / 84 / 120 | 0 / 0 / 0 | 0.94 / 0.99 / 1.00 | 0 / 0 / 0 |
| 0.02 | 60 / 84 / 120 | 0 / 0 / 0 | 0.40 / 0.47 / 0.68 | 0.07 / 0.10 / 0.15 |
| 0.04 | 60 / 84 / 120 | 0.01 / 0 / 0 | 0.04 / 0.04 / 0.05 | 0.48 / 0.63 / 0.80 |
| 0.08 | 60 / 84 / 120 | 0.09 / 0.12 / 0.19 | 0.01 / 0 / 0 | 0.89 / 0.98 / 1.00 |
| 0.12 | 60 / 84 / 120 | 0.59 / 0.84 / 0.94 | 0 / 0 / 0 | 1.00 / 1.00 / 1.00 |

With six vendors and three programs at 84 units: no effect is
refuted in 0.97 of runs; a true 0.04 is shown above the floor in
0.86; a true 0.12 is supported in 0.97.

Read plainly: with 84 primary units the study will usually refute a
gain of practical size when there is none; has a better than even
chance of showing a gain above the floor at 0.04 and near certainty
at 0.08; and will usually support "at least 0.05" only when the true
gain is about 0.12. Between about 0.03 and 0.09 the size will mostly
stay unresolved. That is a property of the sample and is accepted in
advance. With no events at all, refutation needs at least 59 primary
units. In a scenario where one call in ten is degraded, the chance
of showing a true 0.04 above the floor falls from 0.63 to 0.44. The
synthetic worlds are simple, and real dependence within packs may be
stronger than the one modelled.

**Correction, 2026-12-13.** "With no events at all, refutation needs
at least 59 primary units" holds where every unit scores exactly
zero. For any other constant the bound of §9.2 applies and the
number differs.

**Second correction, 2026-12-13 (§25), from the other lab.** The 59
units are what the unit rule needs. The headline repeats the unit
rule with each pack left out (§9.2), and with every unit at zero the
upper end without pack g is 1 − 0.05^(1/(N − n_g)), where n_g is the
size of the pack. The headline can therefore refute with no events
only where the sample less its largest pack still holds 59 primary
units, and the statistic is defined after each removal. The other
lab gave the case of 63 units with a largest pack of 8 from the
source, without running it. Run through the module
(`asm01/floor_check.py`), 63 units in packs of 7 and 8 have an upper
end of 0.0464 and are refuted by the unit rule; with a pack of 8
left out 55 remain, the upper end is 0.0530, and the headline is
unresolved. With the 84 units of §4.5 in packs of 10 and 11, 73
remain and the headline refutes. The table is in §25.

**The second check** (`asm01/rule_sim2.py run`; synthetic; no
benchmark and no reader). 84 units. Packs lie inside programs, in
three layouts: ten packs, nine and six. Six worlds: re-run noise
only; pure rank; and 10%, 25%, 45% and 70% of the weaker vendor's
finds being its own. Five disturbances: none; one call in ten
degraded, losing half its convictions; three calls in ten losing
four fifths; one pack in five degraded for every reader at once,
losing half; three packs in ten for every reader, losing four
fifths. That is 30 cells per layout, each run 400 times at each of
two levels. Four rules were compared: the unit interval with the
bound of §9.2; the same with the pack-resampled interval required
to agree; the same with no single pack allowed to move the estimate
across δ; and the veto of draft 2, under which the verdict must
survive leaving out each pack. The third is not shown: at nine or
ten packs it changed nothing after the second, to within 0.001, and
at six packs, where packs cannot be resampled, it moved the unit
rule's figures by at most 0.04.

The worst cell of thirty, for the error of one end of the unit
interval and for wrong verdicts under each rule:

| Layout | Level | One end on the wrong side of the truth | Wrong verdict: unit rule | Packs must agree | Veto |
|---|---|---|---|---|---|
| Four vendors, two programs, ten packs | 5% | 0.107 | 0.018 | 0.018 | 0.005 |
|  | 2.5% | 0.068 | 0.010 | 0.007 | 0 |
| Six vendors, three programs, nine packs | 5% | 0.125 | 0.037 | 0.037 | 0.005 |
|  | 2.5% | 0.087 | 0.018 | 0.018 | 0 |
| Four vendors, two programs, six packs | 5% | 0.120 | 0.020 | not available | 0.003 |
|  | 2.5% | 0.083 | 0.010 | not available | 0 |

A wrong verdict is "supported" when the true value is below δ or
"refuted" when it is above. The ends of the interval miss more often
than the verdicts go wrong, because the worst misses fall in worlds
whose true value is far from δ: the largest, 0.125, is in the
pure-rank world under the heaviest disturbance of calls. At the
boundary itself the two rates are the same, so the tail figures are
the ones to keep in mind.

What each rule can resolve with no disturbance. Each cell gives the
unit rule at 5%, the unit rule at a nominal 2.5%, and the veto at
5%, which is now the headline rule:

| True Δ₁, and the verdict counted | Four vendors, two programs, ten packs | Six vendors, three programs, nine packs | Four vendors, two programs, six packs |
|---|---|---|---|
| 0.00, refuted | 0.84 / 0.72 / 0.61 | 0.97 / 0.93 / 0.85 | 0.88 / 0.76 / 0.57 |
| −0.02, refuted | 0.98 / 0.98 / 0.92 | 1.00 / 1.00 / 1.00 | 0.99 / 0.98 / 0.81 |
| 0.04, shown above the floor | 0.64 / 0.45 / 0.31 | 0.86 / 0.74 / 0.58 | 0.65 / 0.52 / 0.28 |
| 0.08, shown above the floor | 0.98 / 0.96 / 0.90 | 1.00 / 1.00 / 0.99 | 0.97 / 0.95 / 0.85 |
| 0.12, supported | 0.83 / 0.69 / 0.51 | 0.96 / 0.91 / 0.82 | 0.82 / 0.70 / 0.49 |

Read plainly. The headline rule is the third figure in each cell.
It kept wrong verdicts at or below 0.5% in every cell, against up
to 3.7% for the unit rule at 5% and 1.8% at a nominal 2.5%, and it
costs up to 57% of the power. A headline "supported" needs a true
gain near 0.12, and then arrives in about half the runs with four
vendors and in 0.82 with six. A true gain of 0.04 is shown above
the floor in about three runs in ten with four vendors. These
worlds did not need the veto. It is adopted for the kind of world
that was not modelled (§9.2). The unit rule at 5% and at a nominal
2.5% are shown beside every headline, so that a reader can see
what the veto removed. A disturbance of calls mostly lowers the
true value itself and does not mislead the rule: with three calls
in ten losing four fifths, the 70% world's true value falls from
0.118 to 0.067 and "supported" under the unit rule from 0.83 to
0.09 at 5% (0.06 at a nominal 2.5%).
That is a loss of the thing measured, and the checks of §6 exist to
see it. Not modelled: a disturbance that favours one
vendor's convictions, drift over a window of time, and a pack whose
units are alike. The first of these could mislead any of the four
rules.

**The third check** (`asm01/rule_sim3.py`; synthetic; added
2026-12-13). The same thirty cells per layout, run through the draft
module of §21 and nothing else, once with ties given to the first
listed and once with the proposed rule. The tables are in §21. In
short: the module reproduces the second check to within the error of
400 runs (the largest difference in the table of power is 0.07); the
proposed rule for ties changes no figure of that table by more than
0.05; and the headline rule's wrong verdicts stay at or below 0.5%
in every cell.

**Correction, 2026-12-13.** The second check said "these worlds did
not need the veto". That holds for verdicts against the margin and
not for the sign. Where the true value is zero, "above the floor"
and "below the floor" are both wrong, and the second check counted
only the first. Counted on both sides, the unit rule at 5% made one
claim or the other in up to 17.0% of runs in the world with no
effect and the heaviest disturbance of calls, and in up to 10.0% at
a nominal 2.5%. The headline rule made one in at most 3.0%. So in
these worlds the veto is what keeps a null result from being
reported as a direction. Its price through the module is up to 63%
of the unit rule's power, against the 57% given above.

### 9.4 Secondary hypotheses

All use the interval of §9.2 and the same margin δ = 0.05 unless
stated. Each verdict is given twice: as computed, and with tails of
0.05/8 for the eight verdict-bearing secondaries together (seven
until H9e was added on 2026-12-13). A summary may cite a secondary
verdict only with the adjusted one beside it.
"Unresolved" is a legitimate outcome and leads to a decision about
size, not to a claim.

| # | Question | Statistic | Verdicts |
|---|---|---|---|
| H2 | Method against model | Mean over participants of: what its other method adds to its base read, less what another vendor's base read adds to it | "Method" if L > δ. "Model" if U < −δ. "No practical difference" only if −δ < L and U < δ. Otherwise unresolved. Failing to exclude zero is unresolved, never equivalence |
| H3 | Kind against model | The same form, with the budgeted instrument that added most on the other programs in place of the other method | As H2: "kind", "model", "no practical difference", or unresolved |
| H4 | Can the best pair be predicted? | Union recall of the pair chosen by the predictor (gain on other programs), less that of the two best alone, on held-out programs | Supported if L > δ; refuted if U < δ; else unresolved. If the predictor picks the same pair as rank in every direction, the difference is zero by construction and the verdict is "refuted: prediction chose what rank chose" |
| H5 | Assembly against accumulation, at two reads | With the budgeted instruments run first for both: recall after Assemble's two reads, less recall after the best participant's two draws, on held-out programs | Supported if L > δ; refuted if U < δ; else unresolved. Costs are shown in each currency; "at equal or lower cost" is said for a currency only where it is true. Currencies are not counted as votes |
| H6a | Exclusive findings | Counts of primary units convicted by a reader and no budgeted instrument; by an instrument and no reader; by nobody | A description with exact bounds and registered predictions. Finding none does not show independence |
| H6b | Dependence of misses | Mean Cohen's kappa on misses over cross-vendor base pairs | "Dependent" if L > 0.1. "Within 0.1 of independence" only if −0.1 < L and U < 0.1. Otherwise unresolved. A test that fails to find dependence does not show independence |
| H7 | Rank is not contribution | Rank correlation between recall alone and what each adds to all others; sole finds by participants in the lower half by recall | A description with registered predictions |
| H8 | Do plants pick the right team? | Recall on a program's K3 and K4 units of the pair chosen on its mechanical units, less that of the two best alone on those units | Supported, refuted or unresolved as H4. Expected to be unresolved at 18 to 30 such units, and said so now. Stage 0 gives the same test for instruments alone |
| H9 | The mixed team against frontier readers alone | Recall of the mixed team (the ordinary portfolio at budget, one economy-class base read, one frontier-class base read; members chosen on the other programs; scored as the average over the ways of taking one draw of each reader) less recall of the frontier-only team (every frontier-class base read, both draws), on held-out programs | "Mixed team more complete" if L > δ. "At least as complete, within δ" if L > −δ. "Frontier-only more complete" if U < −δ. Otherwise unresolved. Each team's cost is shown in every currency. The comparison answers the owner's question only where the frontier-only team costs at least twice the mixed team in money and in tokens; otherwise it is a description |
| H9e | The same, at equal resources | At a budget of two frontier-class base reads: recall of the best portfolio of any kind that the budget buys, less recall of the best frontier-only portfolio that it buys. Each side is chosen on the other programs by exact search over every affordable portfolio, ties to the cheaper, and scored on held-out programs as the average over the ways of taking its draws | "Mixed more complete" if L > δ. "No practical difference" only if −δ < L and U < δ. "Frontier-only more complete" if U < −δ. Otherwise unresolved. The verdict is taken with budgets in money at dated list prices, with the hypothetical price of §5.1 for a route that has none. The same comparison at budgets of one, three and four reads, and with budgets in tokens, in elapsed time and in actual marginal operating cost, is a description |

**H9 in parts.** The verdict needs the net of two flows. Each is
also reported as a count with exact bounds and its witnesses: units
the mixed team convicts that no frontier read convicts, which is the
reach of cheap capabilities into what frontier readers leave dark;
and units some frontier read convicts that the mixed team misses,
which is the price of buying one frontier read and not all of them.
The two flows are two additions to the same frontier read, since

```
recall(mixed) − recall(frontier-only)
  = what the instrument and the economy read add to that read
  − what the other frontier reads add to that read
```

so H9 is the ladder of §7 with prices attached. Beside the verdict
the report gives the same comparison with the instrument taken out
of the mixed team, with the economy read taken out, and with the
instrument added to the frontier-only team, so that a gain can be
attributed; and the staircase of the mixed team against one, two,
three and all frontier reads, with the cost of each step. The same
teams are compared on the other properties of §7: the share of each
team's convictions reached again on a second draw, and the make-up
of what each misses.

**What the rule for H9 can resolve.** The table below is at 5% in
each tail, UNADJUSTED; the other lab noted that it was not labelled
so. The adjusted figures follow it. A synthetic check
(`asm01/mixed_team_sim.py`; made-up matrices, three programs, two
frontier-class and two economy-class readers, 400 repetitions per
row) gives at 84 units:

| True difference in recall, mixed less frontier-only | "Frontier-only more complete" | Unresolved | "At least as complete" | of which "more complete" |
|---|---|---|---|---|
| −0.15 | 0.94 | 0.06 | 0 | 0 |
| −0.10 | 0.30 | 0.70 | 0 | 0 |
| −0.05 | 0.03 | 0.94 | 0.03 | 0 |
| +0.01 | 0 | 0.73 | 0.27 | 0 |
| +0.09 | 0 | 0.25 | 0.75 | 0.13 |
| +0.18 | 0 | 0.01 | 0.99 | 0.68 |

Across all rows and three configurations the interval missed the
true value in one tail at most 6.5% of the time against a nominal
5%, which 400 repetitions cannot tell from 5%. Scoring the mixed
team as an average over its draw choices, and not on first draws
alone, raised the first row from 0.78 to 0.94 at no cost.

So at this size H9 answers the owner's question only if the answer
is large. A mixed team 0.09 ahead is usually recognised as no worse,
one 0.18 ahead as better, and a frontier-only team 0.15 ahead as
better. A difference between −0.10 and +0.05 will mostly come out
unresolved, and the report will then give the size that would
resolve it. In the synthetic world the three extra frontier reads
were worth about 0.15 of recall, so the mixed team drew level only
when its cheap members reached about a fifth of the units. That is
a property of made-up numbers and not a forecast. HRZ-02 saw a
second reader of the same vendor add nothing on 84 units; if further
frontier reads add as little here, the mixed team needs to reach
far less.

**H9 with the adjustment.** The same check at tails of 0.05/8
(output `mixed_team_sim_P3_F2_E2_adjusted.json`). Each cell gives
"frontier-only more complete", "at least as complete" and, within
that, "more complete":

| True difference | Unadjusted | Adjusted |
|---|---|---|
| −0.15 | 0.94 / 0.00 / 0.00 | 0.71 / 0.00 / 0.00 |
| −0.11 | 0.33 / 0.00 / 0.00 | 0.07 / 0.00 / 0.00 |
| −0.10 | 0.30 / 0.00 / 0.00 | 0.10 / 0.00 / 0.00 |
| −0.05 | 0.03 / 0.03 / 0.00 | 0.01 / 0.00 / 0.00 |
| +0.01 | 0.00 / 0.27 / 0.00 | 0.00 / 0.07 / 0.00 |
| +0.09 | 0.00 / 0.75 / 0.13 | 0.00 / 0.40 / 0.01 |
| +0.18 | 0.00 / 0.99 / 0.68 | 0.00 / 0.92 / 0.30 |

Adjusted, H9 recognises a frontier-only team 0.15 ahead in 0.71 of
runs and a mixed team 0.18 ahead as better in 0.30. Nearly
everything between comes out unresolved. One end of the adjusted
interval was on the wrong side of the truth in at most 0.010 of
runs.

**H9e: the same question at equal resources.** H9 sets one mixed
team against every frontier read, which costs more. The owner asked
for the comparison against strong frontier-only portfolios at equal
resources, and that is a different question with a different
answer: H9 asks whether cheap capabilities can replace frontier
reads, H9e whether a budget is better spent on a mixture. Both
sides get the same budget and the same rule of selection, and
differ only in what they may buy. The frontier-only side buys draws
of frontier-class readers. The other side buys anything: the
budgeted instruments, draws of economy-class readers, draws of
frontier-class readers. Since the second menu contains the first,
the difference cannot be negative on the programs used for
choosing. On held-out programs it can. "More complete" means a
higher measured recall on this fixed corpus at this budget in this
currency, and nothing wider. H9e is computed by replay from the
reads already planned and needs no further call.

A synthetic check (`asm01/portfolio_sim.py`; made-up matrices,
three programs, one instrument at 0.05 of a frontier read, two
economy-class readers at 0.2, two frontier-class readers, two draws
each, 84 units, 400 repetitions per row), at a budget of two reads.
Each cell gives the unadjusted rate, then the adjusted:

| Made-up world | True difference | Recall of the best frontier-only portfolio | "Mixed more complete" | "No practical difference" |
|---|---|---|---|---|
| Frontier subsumes the rest | 0.00 | 0.67 | 0.00 / 0.00 | 0.28 / 0.00 |
| Instrument reaches 5% | +0.03 | 0.65 | 0.00 / 0.00 | 0.01 / 0.00 |
| Economy quirk 10% | +0.05 | 0.62 | 0.01 / 0.00 | 0.01 / 0.00 |
| Instrument 10% | +0.08 | 0.62 | 0.03 / 0.00 | 0.00 / 0.00 |
| Instrument 10%, quirk 10% | +0.16 | 0.55 | 0.51 / 0.16 | 0.00 / 0.00 |
| Instrument 15%, quirk 15% | +0.24 | 0.46 | 0.93 / 0.68 | 0.00 / 0.00 |
| Instrument 25%, quirk 10% | +0.30 | 0.44 | 1.00 / 0.95 | 0.00 / 0.00 |

So at this size H9e usually recognises a mixture as better when it
is 0.24 of recall ahead (0.93, adjusted 0.68), half the time when it
is 0.16 ahead (0.51, adjusted 0.16), and not when it is 0.08 ahead
(0.03). It almost never establishes "no practical difference": 84
units cannot place an interval inside ±0.05. Across all budgets,
with and without disturbed calls, "frontier-only more complete" was
never returned, "mixed more complete" was returned in at most 0.005
of runs where the true difference was below δ, and "no practical
difference" in at most 0.022 where it was above.
The interval leans low: its upper end lay below the true value in
up to 0.115 of runs against a nominal 0.05, and in up to 0.028
adjusted. A real gain is therefore more likely to be understated
than a false one claimed.

One feature of the made-up world is worth stating because it could
be mistaken for a finding. At a budget of one read, the best
portfolio was the instrument with four economy draws and no
frontier read in 6 of the 7 worlds: every one in which the
instrument or an economy reader reached anything the frontier
readers did not.
That follows from the numbers put in. It is a statement of what the
study could find and not a forecast that it will.

Probabilities for every verdict and for the ladder's order will be
registered at the freeze and scored. The challenger's present
leanings, stated so they can be held against the result: H1
supported is unlikely and H1 above the floor is near even; H3 "kind"
is likely; H2 and H5 are near even; H4 is less likely than not; the
ladder is expected to run kind, vendor, tools, method, effort,
re-run from most to least. For H9: "at least as complete" about
one chance in three, "more complete" unlikely, and "frontier-only
more complete" likelier than either only if further frontier reads
add much more than they did within one vendor in HRZ-02. For H9e at
two reads: "mixed more complete" about one chance in three; "no
practical difference" will almost surely not be established either
way; "frontier-only more complete" is very unlikely.

## 10. Stages and stops

Each stage ends with a report to the owner. No stage starts without
the owner's word.

**Stage 0. Build and register. No reader call.** Authorised, with
the two conditions at the head of this document.

1. Contracts; references; second implementations; clause checks;
   the whole-domain comparison and its log (§4.3).
2. The gate owner's ruling on the written programs and contracts.
3. Pools by class; enumeration against the table; de-duplication;
   strata.
4. The instrument matrix on every pool at every ρ.
5. The development sample; the rule for the confirmatory draw.
6. Prompts, parsers, the judge, the analysis script, all frozen and
   hashed. The analysis script is run end to end on synthetic
   matrices before any real one exists. It must contain every step
   of §9.1 and §9.2 as written, the exact interval for two-valued
   scores and the headline rule included, and the checks of §9.3
   are run again on it and not on a stand-in. The exact checks of
   §9.2 for draws without replacement are run again at the actual
   pool sizes. The parsers and the judge pass checks 14 and 15 of
   §6 on synthetic answers. A draft of the analysis script exists
   (§21). It is not the frozen one, and this item stands in full.
7. The registration, with predictions.

**Preliminary work, done 2026-12-13 under the owner's approval.**
Reversible, processor-only, in custody. The programs stay
unpublished until every read is frozen (§4.5), so this is hashes
and counts.

| | P1 | P3 |
|---|---|---|
| Subject | The next occurrence of a scheduling rule after a date | The order of two release identifiers |
| Inputs, all enumerated | 70,128 (2,922 dates, 24 rules) | 129,600 (every ordered pair of 360 strings) |
| Contract, hashed before any code | `80f4f6509741629f` | version 1 `4e922b1e39c0f50a`, version 2 `60479dced57213f3` |
| Examples worked by hand before code | 33 | 25 |
| Counts derived by hand before code | "No occurrence" outputs per rule (the total was printed here and is removed; see the note below); the number of different output dates for 23 of 24 rules | The five output counts |
| Reference, and a second implementation in another form | Two programs written in different ways (the one-line descriptions were printed here and are removed; see the note below) | Two programs written in different ways (likewise removed) |
| Agreement over the whole domain | Every input, on the first run | Every input, on the first run |
| Hash seeds 0, 1, 2 and random, fresh processes | Identical tables | Identical tables |
| Hand examples, hand counts, clause checks | All pass | All pass |
| Defects found | None in a program | One in the contract: a listed string repeated a generated one, so the stated 360 strings were 359. Found by hand counting before any code; fixed in version 2, version 1 kept |

Read with care. Both programs of each pair were written by one
author minutes apart, so their agreement is weak evidence; it is
the repeatable-and-possibly-wrong case of §7. The counts derived by
hand and the clause checks, which import neither program, carry
more. The test that matters is the other lab's implementation from
the contract alone. Its tables and this lab's are exchanged as
salted hashes first, so that neither can steer the other (this
lab's commitment `f38d9763034494cb`, made 03:15 UTC), and every
differing input is then adjudicated against the contract text, with
the wrong version kept. The yield of natural defects so far is one
defect of specification and none of program. If that holds after
the other lab's tables, class K4 will be nearly empty for these two
programs and the report will say so.

**A leak, this lab's, found by the other lab on 2026-12-13.** From
commit `e2a22aab` until the commit that added this note, the table
above printed two things an independent implementer should not
see: the total of the hand-derived "no occurrence" counts for P1,
and one line on how each reference program and each second
implementation works, for both programs. A total is something a
table can be checked against, and a description of a method can
steer the next one. Publishing them broke this lab's own rule
(§4.5, §11). The other lab read both while checking the gates of
this section, said so at once, and has opened no program and no
table and generated none of its own. Both entries are removed from
the table. They remain in the history of this file, so the removal
limits further exposure and undoes nothing. No number was printed
for P3. The reference programs, the examples, the per-rule counts,
the tables, their hashes and the salt behind the commitment were
never published and are untouched. The consequence: an
implementation by the other lab is now "written independently,
with sight of one total and of the method summaries", and not
"from the contract alone". Whether that meets the gate, or an
implementer who has seen only the contract is needed, is the gate
owner's ruling (§22).

Not done, and not to be done before the other lab's tables and the
gate owner's ruling on the files: units, pools, strata, the
instrument matrix, the development sample, any draw, any
registration.

**A contract-only check from this lab, 2026-12-13 (§26).** One
isolated implementer per program, given the contract file and
nothing else, has written P1 and P3. Their tables were committed as
a salted hash (`f790ce646b6ee1bd`) before any comparison, and are
identical to this lab's on all 70,128 inputs of P1 and all 129,600
of P3. It is the weaker fallback of §22, since the implementers
share a vendor with the reference's author, and it is added to the
test by the other lab and by an implementer from outside this lab.
It does not stand in for either. The paragraph above is unchanged by
it.

**Stage 0 produces results of its own, at zero reader cost:** the
ladder for instruments alone; the exact set no budgeted instrument
reaches at each ρ; whether instruments' detection of mechanical
changes predicts their detection of K3 and K4 units (H8 for
instruments); the count and kind of natural defects that validation
caught; and the instrument's share of H9, exact on every unit of the
pools: what the ordinary portfolio reaches among hard units at each
budget. It also stops the study if the pools are too thin (§4.5).

**Stage 1. Qualification, development units only.** Needs the
owner's word. First, for each route: the served identity is
confirmed, and the idle baseline of each candidate harness is
measured. The continuity model of the challenger's vendor was
identified by a probe recorded in HRZ-02; that record is all that
exists until this step, because confirming it again takes a model
call. Then the gates Q1 to Q4 of §5.1, the pack-size bridge, and:

| Gate | Condition |
|---|---|
| G3 | Whether pooled recall on hard development units is at floor or ceiling. This is a signal for the owner's go or no-go. Nothing is re-drawn or redefined in response |
| G4 | The projection for stage 2 fits the ceilings |
| G5 | Runs on shared hardware stayed inside their window and displaced nothing |

**Stage 2. The confirmatory read.** Frozen design, frozen analysis.
Every lab hashes its raw outputs and posts the hashes before the key
is revealed. After the reveal any lab can recompute truth.

**Stage 3. Executed routing,** if the owner wants it: the frozen
router picks units, new packs are read, and the result is compared
with stage 2's replay.

## 11. Firewall, custody and leakage

- **VER-01 and protected research.** Nothing of VER-01, its hidden
  sets, AGG-1, or this extension's custody enters the benchmark.
  Whether the other lab may write P2, write second implementations,
  or operate a reader for this benchmark **depends on the gate
  owner ruling** that the benchmark reveals nothing about VER-01,
  and on a confirmed route with no new spend. Until that ruling this
  is a proposal. The builder firewall for VER-01 itself is
  unchanged.
- **The key.** Truth and strata are computed by the challenger's lab
  and sealed; the hash is published at the freeze. Secrecy before
  the reads rests on that custody. Correctness does not: anyone can
  recompute the key after the reveal.

**Routes by which a confirmatory result could be contaminated, and
what is done about each:**

| # | Route | Control | What remains |
|---|---|---|---|
| L1 | The key reaches a reader through the launching session | Readers are fresh contexts given a prompt built by a frozen script from public pack files only. For the challenger's vendor, a harness with no file tools is preferred, so that a reader cannot open a local file at all. Where a harness has tools, its count of tool calls must be zero and any other read is void | A zero-tool trace covers that route only. It does not show that a harness passed no inherited context. Structural separation is stronger than any trace and is used where a route allows it |
| L2 | The builder tunes the instrument on confirmatory units | The instrument is frozen in stage 0 before any read. The confirmatory sample does not exist until stage 1 is frozen (§4.5) | The builder knows truth for the whole pool. Repairs in stage 1 follow a frozen rule and use development units only |
| L3 | Reviewers who are also participants learn what the prompt withholds | Reviewers see programs and contracts, which every reader sees. The classes of defect are told to every reader. No mix is sealed because none is fixed; the confirmatory draw is unknown to all | A reviewer's interactive session is never a reader. Readers are separate fresh calls |
| L4 | A reader remembers development units | Stateless calls; memory and retrieval off; a route that cannot give a fresh context is not eligible (E2) | Providers may log prompts. Identity and date are recorded per call |
| L5 | Choices made after seeing results | One primary question, declared rules, a frozen analysis script already run on synthetic data | Everything else is labelled secondary or exploratory |
| L6 | Choosing the "best" on the data it is scored on | Every choice of a stronger member, instrument, pair or set is made on other programs, and re-made inside every resample | Three programs give few directions |
| L7 | The programs are in a model's training data | New, unpublished until reads are frozen, with a marker string | Cannot be proved for any model |
| L8 | Labs see each other's outputs | Hashes posted before any exchange | |
| L9 | Strata or thresholds chosen to favour an answer | Thresholds are in this document before any pool exists; strata use truth only; the primary sample keeps the pool's own shares | The operator catalogue shapes the pool and is itself a choice |

**The tripwire of HRZ-02** (access times set to a past date) is kept
as a secondary signal only. HRZ-02 §19.F records its limits: it
detects the first ordinary read, not a read made with the flag that
leaves access times alone, and not a read followed by a reset. It
shows that no access was detected, never that none occurred.

## 12. Resources

No new spend, credentials, installs, deployments or infrastructure
changes. Existing subscriptions and the lab's own hardware only. No
active workload is displaced.

| Item | Stage 0 | Stage 1 | Stage 2 |
|---|---|---|---|
| Reader calls, any lab | **None** | Identity and idle-baseline probes; the base read on 48 development units; a format check of the method and tool prompts; the pack-size bridge | Per participant, on the core: base twice, method, tools. Extension where cost allows |
| Challenger's lab, reader tokens as reported, present harness | 0 | About 650,000 (seven or eight calls) | About 1,250,000 on the core (four reads, one call per program each) |
| The same with the levers below | 0 | About 450,000 with two programs | About 620,000 if this lab runs only the base read twice and leaves method and tools to cheaper routes |
| Processor time | Under two hours on four cores (estimate): enumeration of three pools and the instrument matrix | 0 | Minutes |
| The other lab | Program P2 and its contract; second implementations for P1 and P3 if it agrees; review | To be stated by that lab | To be stated by that lab |
| Shared hardware | 0 | A fixed window and cap, to be set by the owner | The same |

Nearly all of the challenger's figure is the present harness's idle
baseline of about 74,000 reported tokens per call, and packs are per
program, so a third program adds calls. These figures are higher
than draft 1's, which assumed two programs and no format check of
the tool prompt. The first call of stage 1 measures lighter
harnesses for the same model; if one qualifies, every figure falls
to a fraction and the extension becomes affordable. The
reasoning-effort arm would add about one read per participant that
runs it. All stage 1 and stage 2 figures are estimates to be
replaced by measurements, and neither stage is requested here. H9
and the four properties of §7 need no read beyond these: every team
they compare is made of whole reads already in the matrix.

## 13. Decisions and reviews needed

| From | What |
|---|---|
| Gate owner | The firewall ruling: first on this design and the proposed subjects, so that stage 0 can begin (given 2026-12-13; see the head of this document); then on the written programs and contracts before any unit is made. A place in the register (reserved for the next register update). The inventory of authorised routes with no extra spend, for the wider pool (planning candidates named; eligibility left to qualification). Added 2026-12-13: what independence of the second implementations now requires, after the leak recorded in §10; this lab's proposal is in §22. Added later on 2026-12-13 (§26): the same request as four questions, each answerable yes or no. Whether the other lab proceeds under its own label, with one implementer per program from outside this lab that has seen only the contract, and this lab's two counted as the weaker fallback and no more. Whether the written contracts clear the firewall now, with the programs ruled on after that implementer has committed. Whether stage 0 may go ahead on P1 and P3 without waiting for P2. And, afterwards, the programs themselves |
| The other lab | It has agreed to write P2 and independent implementations of P1 and P3. After its fifth message it says the three levels of §9.2, the rule for packs and the withdrawn label answer its requests, and that it needs no further sweep of the design; the limits of §7.1 now use the baseline it supplied (§20). Wanted now: its tables for P1 and P3, which do not exist yet; and its plain word on whether its design objections are resolved, subject to the conditions of §10, since the owner's authorisation turns on that. Also its view on two points that writing the procedure as code exposed: the rule for ties, and pairs that did not read the same units (§9.1, §21). Added 2026-12-13 after its sixth message (§22): it has given that word, and it agreed both rules, with conditions now written into §9.1. Still wanted: its tables for P1 and P3, under whatever label the gate owner's ruling on independence gives them; and its view on how a resample with no common unit should be treated, when this lab has written that case into the module. Added later on 2026-12-13 (§23): the rule is in the module. The other lab's seventh message supports counting an undefined resample at the worst value for each end, as an envelope, and the veto by a pack whose removal leaves the statistic undefined. It also supports one more implementer working from the contract alone, for the gate owner to rule on. Wanted: its view on two points. Whether packs are resampled within program, as §9.2 says, or within program and half, given what §23 measured. And whether the registration should state the least number of core packs per program. Added later again on 2026-12-13 (§24), a third point: whether H1 should be decided on one sample that every compared participant reads, sized by the budget, where the cap would otherwise make half of them skip the extension. Added after its eighth and ninth messages (§25): it answered all three. Packs within program and half, with each stratum kept at its registered share, and a floor on packs stated at registration; one common primary sample for H1 at any share of skipping; and a correction to the floor of 59 units, which is the unit rule's and not the headline's. All are taken up, and the fault it found in the module's pack resampling is confirmed and has an option that removes it. Wanted now: its review of that option as written (`asm01/analysis.py`, `asm01/shares_check.py`), which it has not seen; and its view on whether the verdict with a pack left out should be computed at registered shares |
| Instrument-audit researcher | Whether the per-call record of §6 is enough to run their battery without access to the key. What the local routes need in the instrument contract. Whether the replication clause as amended here (checks 13 to 16, and the three kinds of flip in §5.2) is the one they would pin. The table of §7.1 from their five-run cache, with no new run; from the same cache the five run totals per model, to set their spread against the spread independent units would give (§9.2); and for the first two runs in the order they were made, the two counts of §7.1: items missed by both, and of those the items found in any of runs three to five |
| Economics researcher | Their definitions of cost and of the return to added reasoning, so that §8 uses them instead of inventing parallel ones. How to price local accelerator time |
| Owner | After stage 0: go or no-go for stage 1; whether the reasoning-effort arm runs; the hypothetical prices for routes with no list price (§5.1); whether third and fourth draws may be taken on local routes (§7.1); the window and cap on shared hardware; the cost cap for the extension. Added 2026-12-13 (§24): the cap decides more than cost. In the synthetic runs, a cap that makes half the participants skip the extension buys H1 nothing over the core alone, and the same reads spent on a smaller sample that everyone reads buy more. The choice between a cap and one common sample sized by the budget is the owner's, once stage 1 has measured the prices. Added later on 2026-12-13 (§25): both labs now hold that H1 is decided on one primary sample that every compared participant is assigned to read, at any share of skipping. The owner's choice is then the size of that sample under the existing budget, and no longer a cap on an extension. Two figures bear on it: with 84 units in packs of 10 and 11 the headline can refute H1 when there are no events, and a sample that does not hold 59 units after its largest pack is left out cannot. Whether cheaper participants read further units for the separately labelled secondary questions is a second choice, and it does not touch H1. Added later again on 2026-12-13 (§26): the owner left the size of the sample and the remaining statistical decisions to this lab's judgement inside existing resources. They are taken in §26. What stays with the owner is listed at the end of that section's table |

## 14. What this cannot show

- Two or three small programs. A result is about this benchmark
  until it is repeated elsewhere.
- The participants are fixed configurations on a date. Nothing here
  identifies an effect of "vendor" or "family" in general.
- With one program per author, nothing is learned about authorship.
- About 84 primary units. Gains between about 0.03 and 0.09 will
  have unresolved size (§9.3).
- An enumerable domain is unlike real software. Results are stated
  at an execution ratio, and whether they carry to software that
  cannot be enumerated is not tested.
- Mechanical changes are a proxy. K3 and K4 units are few, and H8 is
  expected to be unresolved.
- Truth is validated against the contract by two implementations and
  clause checks. A shared misreading can survive that.
- Each source of difference is measured around a base cell.
  Interactions are not measured.
- A single-answer protocol is the common ground of many routes. It
  is not how any of them works best.
- Replayed policies are exact only for whole reads.
- Truth is truth on a fixed corpus (§4.2). Nothing here certifies a
  unit outside the bounded domain.
- The replication clause bounds the variance an instrument makes,
  not its bias. A scorer that is wrong the same way every time
  passes it.
- ρ = 0.005 is a device. On these domains enumeration is cheap, and
  every claim about readers is conditional on a budget that forbids
  it.
- Two draws cannot tell a unit the reader cannot find from a unit it
  missed twice by chance. "Missed twice" is an observation. If
  draws are independent it bounds the reader's chance on that unit
  below 0.78, and it shows no more (§7.1).
- What a further draw would find is limited only under a repeat
  model that this study assumes, and can test only where further
  draws exist. The limits are wide. They are on an expectation
  reckoned before the draws, not on what a further draw will in
  fact find. The plug-in estimates beside them are not bounds
  (§7.1).
- The exact checks behind the Poisson candidate of §7.1 and the
  bound for draws without replacement of §9.2 cover the cases that
  were computed. Their largest figures are not coverage for cases
  that were not.
- The intervals are approximate. Where a score takes two values the
  exact interval is to be used, and no script contains it yet.
  Elsewhere a nominal 5% in a tail can be up to 12% at particular
  true values, and a nominal 2.5% up to 7% (§9.2).
- Every verdict is about the pool under the calls as they went, on
  three conditions that the main design does not test (§9.2). For
  fresh reads by the same configurations the trials are calls, a
  read is a handful of calls, and nothing about fresh reads is
  resolved.
- The headline rule looks for a verdict carried by one call. It
  cannot see a study in which every call went unusually well, and
  it costs up to 57% of the power (§9.3; up to
  63% through the draft module, §21).
- Overlap estimates of what remains cannot see a defect that no
  capability reaches. The estimators are scored here; they are not
  trusted here.
- Price classes are classes of price on a date. They are not sizes,
  ranks or capabilities, and a route with no list price is classed
  by a hypothetical one.
- H9 needs at least one economy-class and two frontier-class
  participants to qualify. With fewer it is reported as not
  testable, or as a description where the frontier-only team does
  not cost twice the mixed team.
- At about 84 units H9 resolves only a large difference (§9.4). A
  small advantage either way will come out unresolved. H9e likewise
  recognises a mixture only when it is about 0.2 of recall ahead,
  and cannot establish that two portfolios are practically equal.
- H9e's verdict is taken in one currency. A portfolio that wins at
  list prices can lose at actual marginal cost or in elapsed time,
  and the report shows each.
- The checks of the rules model disturbed calls and disturbed
  packs. They do not model a disturbance that favours one vendor,
  drift over time, or packs of like units.
- The second implementations of P1 and P3 will not be blind in the
  full sense first planned (added 2026-12-13). The other lab saw one
  total for P1 and a line on each method (§10). Agreement between
  its tables and this lab's is then weaker evidence than agreement
  with an implementer who had seen the contract and nothing else,
  most of all for the one number that was seen. §22 proposes a
  remedy. The gate owner decides.
- Where some participants skip the extension, H1 answers a narrower
  question and answers it less sharply (added 2026-12-13, §23). In
  the synthetic runs the interval was 1.08 to 1.73 times as wide as
  with everyone reading everything, and with two of four skipping
  the headline kept 24% to 58% of its power. In the pure-rank world
  the pooled value moved towards zero by up to 0.022, because a
  stronger member chosen on fewer units is chosen wrongly more
  often. The report shows both halves so that this can be seen.
  (Added later on 2026-12-13, §24: with half the participants
  skipping, 63 units read by everyone did better at the same number
  of reads in every world tried, and that sample's figure is the
  full roster's and not a mixture.)
  (Added later again, §25: both labs now hold that H1 is decided on
  a sample every compared participant is assigned to read, so for H1
  this limit remains only where calls fail.)
- With no events the headline is stricter than the unit rule (added
  2026-12-13, §25). The unit rule refutes H1 from 59 primary units.
  The headline needs 59 after the largest pack is left out. A sample
  between the two is refuted by the unit rule and left unresolved by
  the headline, and its layout shows which before any read.
- Two programs, both from one lab (added 2026-12-13, §26). If P2 is
  not ready the study has P1 and P3 only. Every choice of a stronger
  member is then made on one other program, and a habit of this
  lab's in writing programs and contracts cannot be told apart from
  a property of programs in general. The registration says which
  case holds.
- Completeness is completeness on planted and validated defects of
  this benchmark. A team that is complete here has shown nothing
  about defects of a kind that was never planted.
- The primary statistic had a choice in it that nothing in the text
  made, and the order of a list made it instead: enough to change
  the verdict in up to 3.6% of synthetic runs and the
  sign line in up to 10.6%. It was found by writing the
  procedure as code and not by a check built to find such things.
  Others may remain. The registration must name every input the
  frozen script takes, and the script must refuse what the text
  does not define.
- (Added 2026-12-13, §30.) The headline rule is not protected
  against a participant that fails whole packs in both reads. In
  synthetic worlds with such failures the unit rule was wrong in up
  to 140 of 1,000 samples and the headline held its nominal level
  only at the edge, with 48 of 1,000. A sample with three such
  packs passes every check of the rule. And where the headline
  speaks seldom, most of its verdicts can be wrong while its level
  per sample holds: the level is a rate per sample and is not the
  share of verdicts that are right.
- (Added 2026-12-13, §31.) "Hard" is defined by radius, and radius
  is what defeats inputs drawn at random. It does not defeat an
  example placed at the edge of a class the contract names. On the
  toy, 24 examples written from the contract convicted all
  3 hard units. If the ordinary portfolio does the same on
  the benchmark programs, H5 has little room in which to show a
  gain over it, and the report will say how much room there was.
  The portfolio's recall on the hard units of the development sample
  is read before registration for that reason.

## 15. Beyond software

Conjecture; nothing here tests it. The four claims of §1 are not
about code. They apply wherever two things hold: an error can be
planted on purpose, and a finding can be checked by something a
machine re-runs. A data analysis with seeded mistakes, a derivation
with a planted false step, an agent's report with known wrong
entries, a decision memo with planted flaws. In each, a review team
could be measured on the plants, assembled by what each member adds,
and stopped by price, and the same doubt applies: whether plants
resemble the errors that matter. Mills proposed seeding for programs
in 1972, and inspection research has measured reviewers on planted
errors since. What would be new is choosing the team that way, and
knowing when the choice can be trusted. Where no mechanical judge
exists, none of this applies as it stands, and that boundary is
worth stating to anyone who wants to ask several models and count
their votes.

**The same shape with the roles exchanged.** The instrument-audit
researcher points out that a defect in a measuring instrument shows
only on subjects that are sensitive to it: a model that answers in
one tidy format hides a brittle parser, as a team of like-minded
reviewers hides a shared blind spot. Choosing a panel of subjects
to expose an instrument's defects is then the selection problem of
§7 with detector and detected exchanged. The plants are defects
injected into the instrument, a panel member "finds" a defect when
the defect leaves a visible mark on its scores, and the panel is
built by what each member exposes that the others do not, per unit
of cost. The same three cautions carry over. A subject on which no
defect shows is the control, not a wasted place. A panel chosen on
injected defects must be tested on defects that arose naturally.
And sensitivity is unlikely to be one quantity: a subject that
exposes parser defects need not expose truncation. That last point
is claim C1 again, about subjects instead of readers, and it is as
untested. Metrology has the older version of the design rule: a
study of a measurement system can estimate a component of variance
only if the study varies that component, which is why gauge studies
cross parts, operators and repeats, and why generalisability theory
names its facets before collecting anything (both cited from
memory, unchecked).

**Four properties, four moves.** If reliability, validity,
completeness and cost come apart for code, they come apart
elsewhere, and the cures in the table of §7 are older than
software. Repetition averages away random error and leaves
systematic error untouched. A second method removes systematic
error only where the two methods do not share it; reliability
engineering calls the shared part common cause and has long known
that no amount of identical redundancy gets below it. A certificate
that a machine can re-run turns an unreliable search into a valid
finding. And what no method reaches can be sized only by planting
truth. A laboratory repeating a measurement, an auditor sampling a
ledger, a referee checking a proof and a group of models reviewing
an analysis all choose among those four moves, usually without
measuring which kind of error they face. The capability worth
building is the measurement that comes first: for a given kind of
claim, how much of what is missed is inconsistent, private, shared
or dark, and therefore which move is worth its price. A verifier
with that measurement could say not only "verified" or "refuted"
but what kind of doubt remains and what it would cost to remove.
This is a conjecture about a useful instrument. ASM-01 tests it in
one small corner.

## 16. Changes from draft 1

Draft 1 is at commit `6322b3e2`. The other lab's review found one
confirmed defect and asked for changes before any freeze. The owner
then added requirements. Each is answered here.

| Raised by | Point | Resolution |
|---|---|---|
| Other lab | H1 could be supported and refuted by one interval | One margin, three verdicts, sign on its own line (§9.1) |
| Other lab | H2: failing to exclude zero is not equivalence | Equivalence needs the interval inside the margin; otherwise unresolved (§9.4) |
| Other lab | H3 to H5 lacked tie and unresolved rules, a primary comparison and multiplicity handling | One primary question (H1). Every secondary has explicit verdicts including unresolved and the identical-choice case, and is shown with an adjusted verdict (§9.4) |
| Other lab | "Best" chosen on the scored data | Every choice is made on other programs and re-made inside each resample (§9.2, L6) |
| Other lab | The 0.15 sensitivity claim was unjustified; all-zero resampling has no width | Withdrawn. Replaced by a simulation of the rule and an exact bound for the degenerate case (§9.2, §9.3) |
| Other lab | The bootstrap's target, shared packs, repeated draws, program directions, dependent pairs, four configurations, author confounded with program | §9.2 states the target and the pack rule; directions are reported apart; no claim about family in general or about authorship (§4.1, §14) |
| Other lab | H6 joined two questions | Split into H6a and H6b; neither absence of exclusives nor a non-significant test is read as independence |
| Other lab | Replay is not execution; uncharged costs; enumeration capped out | §7 separates them and charges everything; stage 3 executes; enumeration competes wherever its budget is allowed (§8) |
| Other lab | §8 mixed allocation rules; zero added detections give no finite ratio; currencies are not replications | §8 rewritten; HRZ-02 §19.F corrects the example |
| Other lab | §11 wording on the other lab's access was unconditional; zero-tool traces and the tripwire were overstated | Conditional wording; limits stated; structural separation preferred (§11) |
| Other lab | Four attributions in §2 | Corrected, marked ‡ |
| Owner | A wider pool, earned by qualification | §5.1 |
| Owner | Intelligence is not rank; a weak model's unique find matters | No recall gate; a lottery place; sole finds and rank against contribution as measures (§5.1, §7, H7) |
| Owner | Separate model, method, effort, serving variance and tools | One factor at a time around a base cell (§5.2); the ladder (§7) |
| Owner | CDBench and GEM-LLM; what is done and where the opening is | §2 |
| Owner | Truth validated against the specification | §4.2, §4.3 |
| Owner | Realistic defect classes | K3 and K4 (§4.4); a model-written class held back because it needs model calls |
| Owner | Prevent confirmatory leakage | The table of §11; the late confirmatory draw (§4.5) |
| Owner | Keep the reasoning-effort arm as a candidate; decide after stage 0 | §5.2, §8 |
| Owner | The other researchers' findings without compromising their independence | Interfaces, not mergers (§6, §8) |
| Owner | Think bigger; stay economical and falsifiable | The four claims of §1; stage 0 results at zero reader cost (§10) |
| Challenger | Draft 1's sealed strata mix would have decided the answer | The primary sample keeps the pool's own shares (§4.5) |
| Challenger | Draft 1's native agent arm is brute force on an enumerable domain | Moved to reserve; a metered tool arm replaces it (§5.2) |
| Challenger | Draft 1's gate G3 re-drew strata on failure | Now a signal for the owner; nothing is re-drawn (§10) |

## 17. Changes after draft 2

Draft 2 as first published is at commit `d6abd011`. The additions
below were made on 2026-12-13 after the gate owner's ruling on the
design and after a finding sent by the instrument-audit researcher.
Nothing was run for them and nothing was built. No decision rule of
§9 changed; one sensitivity verdict was added (instrument-sensitive,
§5.2).

| Raised by | Point | Addition |
|---|---|---|
| Gate owner | A ceiling on the execution ratio must not manufacture a win | Absolute budgets beside every ratio; every verdict shown across the grid of ρ; the plain statement that enumeration wins on this benchmark (§8, §14) |
| Gate owner | Strong ordinary test and portfolio baselines, with calibration cost | The ordinary portfolio as a policy (§7), and inside the instruments that run first in H5 (§8) |
| Gate owner | Fixed-corpus truth, not universal correctness | §4.2, §14 |
| Gate owner | One factor at a time does not identify interactions | Already a stated limit (§5.2, §14); same-model repeats, method and tool contrasts are kept |
| Gate owner | Verify the prior-art opening in primary sources before any claim of novelty | The condition in §2 |
| Gate owner | Reduce the harness's idle cost when stage 1 is approved, not by calls now | Unchanged: it is the first step of stage 1 (§10, §12) |
| Gate owner | Routes are planning candidates; none is presumed qualified | §5.1 |
| Instrument-audit researcher | Defects of an instrument can amplify the variance of what it measures; a replication clause for the instrument contract | Three kinds of flip and the instrument-sensitive verdict (§5.2); checks 14 to 16 and the process state in the contract (§6) |
| Instrument-audit researcher | Interleaving guards against a bad window; only an independent repeat shows a disturbance on one arm; statistics chosen after seeing a bad run detect nothing | A seeded, interleaved order of calls with separate repeat draws (§6). Statistics were already fixed before data, and the interval already re-derives every data-made choice (§9.2) |
| Instrument-audit researcher | Does the selection rule here carry over to choosing panels that expose instrument defects? | A conjecture, stated in §15. Nothing here tests it |
| Challenger | Prior art on re-run judges, variance components of evaluation and flaky re-runs, looked up before calling any of the above new | Three rows in §2, from search summaries only |
| Challenger | Replication cannot see a scorer that is wrong the same way every time | Stated with the clause (§6, §14) |
| Challenger | Whether repeated checking helps or harms depends on how repeats are combined | Union of witnessed convictions only; no decision on repeated verdicts without a witness (§6) |

**Further additions, later on 2026-12-13.** The owner directed that
reliability, validity, completeness and economic efficiency be
studied as distinct properties, and asked whether a deterministic
instrument, a smaller model and a frontier model together can
outperform costlier combinations of frontier models alone. Nothing
was built and no reader was called. One synthetic simulation was
run (`asm01/mixed_team_sim.py`, sha256 prefix `b8b03fa0fc3af9d4`;
outputs `a7e28beda7523573`, `8a60d603eebbb064`, `98914d7d9ebca84c`).
One secondary hypothesis was added before any data exist, and the
adjustment for secondaries went from six verdicts to seven.

| Raised by | Point | Addition |
|---|---|---|
| Owner | Reliability, validity, completeness and economic efficiency are distinct; a system can be repeatable and consistently wrong | The four properties, the split of misses into consistent and inconsistent, and the table of failures and cures (§7) |
| Owner | Which combination addresses which class of failure | The profile of a team's misses by kind; the prescription as a two-part hypothesis (§7) |
| Owner | An instrument, a smaller model and a frontier model against costlier frontier-only combinations | H9 with its parts and its synthetic check (§9.4); two labels of price, not rank (§5.1); no added read (§12) |
| Owner | Use the prior art; say what is unsolved | Four rows in §2; items 5 to 7 of the opening |
| Owner | Think bigger | The four moves (§15); scoring overlap estimates of completeness against truth (§7) |

## 18. Changes after the other lab's two reviews

Made on 2026-12-13, after the other lab's two reviews and the
owner's approval of preliminary work. No unit, pool or draw was
made and no reader was called. The preliminary work of §10 is in
custody. Three synthetic scripts were added and one earlier check
was re-run with adjusted tails. One secondary hypothesis was added
(H9e), so the adjustment went from seven verdicts to eight. The
rule for packs is changed from a veto to a diagnosis as a proposal,
with the veto kept as the alternative; nothing is registered.

| Raised by | Point | Resolution |
|---|---|---|
| Other lab | Replacing any constant score by that score plus or minus the no-event bound is wrong; a counterexample | Confirmed. A bound with a stated sampling model; the counterexample reproduced exactly and the miss removed (§9.2) |
| Other lab | The pack procedure was never run; packs mixed programs; the fallback did not exist; "4.5%" is an estimate and not a bound; which true value is the target | Run, with packs inside programs, against three alternatives, at two levels; both targets computed; every rate labelled an estimate (§9.2, §9.3) |
| Other lab | Execution ratio: absolute budgets; charge tracing, judging, calibration and failed calls; say whether ρ is per instrument or in total; the two reads of H5 need not cost the same; a win at ρ = 0.005 is budget-constrained | §8, "What is charged, and to whom" |
| Other lab | A seed that hashes the labs' manifests is controlled by whoever contributes last | Commit, then reveal, with a rule for a lab that does not reveal (§4.5) |
| Other lab | HRZ-02 §19.F: the two bounds are on different quantities, "the truth lies between" was not established, and a pack-level bound cannot price a unit | HRZ-02 §19.G withdraws the sentence. Nothing above it is altered |
| Other lab | Greedy selection by ratio has no guarantee under a money budget | Accepted; this lab's claim was wrong. Exact search over affordable sets; greedy kept as a comparator (§2, §7) |
| Other lab | A certificate that re-judges the same, fresh draws that convict again, and a union that cannot retract are three tests | Kept apart (§7.1) |
| Other lab | The table for H9 used unadjusted tails and did not say so | Labelled; adjusted results added (§9.4) |
| Other lab | No shared disturbance of packs in the checks | Disturbed calls and packs disturbed for every reader are now in them; three kinds remain unmodelled and are listed (§9.3, §14) |
| Other lab | "More complete" can only mean a higher measured recall on the fixed corpus | Said so (§9.4) |
| Other lab | Price classes need disjoint membership and a rule for a price of zero | §5.1 |
| Other lab | The table of failures and cures is a hypothesis; a real counterexample can expose a false acquittal with no planted canary | §7 |
| Owner | Keep reliability, validity, completeness and economic efficiency apart | The structure of §7 stands; the three tests of §7.1 keep repeatability from standing in for validity |
| Owner | Price is not capability; include actual marginal operating cost, computation time and useful contribution | The table of §5.1; §8; H9e repeated in each currency (§9.4) |
| Owner | Two misses do not establish a blind spot; use the existing repeat data | §7.1: what one unit and what a population can show; the request to the instrument-audit researcher for their five-run counts, with no new run (§13) |
| Owner | The literature on estimating remaining defects from overlapping inspections; its limits; whether this study can add to it | Two rows in §2; §7.1, "Can completeness be estimated without truth?"; `asm01/recapture_sim.py`. The four references the owner gave could not be opened from this environment and the third could not be identified; they are described from search summaries and must be read before any claim rests on them |
| Owner | Compare with strong frontier-only portfolios at equal resources | H9e and its check (§9.4); "Equal resources" (§8) |
| Owner | Think beyond software inspection; prove the narrow science first | §15 is unchanged and still conjecture. §7.1 states the idea in a form that does not depend on software: inspectors that can be reset |
| Other lab, third message | Exchangeable units do not justify a binomial bound: one coin shared by every unit defeats it. An anchor chosen from the data needs its selection accounted for. A switch at five units joined to resampling is not a guarantee. Under unsupported dependence the honest outcome is unresolved | Accepted. Independence is now stated by target: units for the reads that were made, calls for fresh reads. "Firm" is limited to the first, and for the second the standing answer is unresolved. The choice of anchor is shown to add less than 10^-12 per possible score under independent trials. The procedure is described as a procedure, with its exact error where that is known (§9.1, §9.2, §14) |
| Challenger | The resampling interval itself is off at this size | The exact table of §9.2; two levels; "firm" (§9.1) |
| Challenger | The veto on packs costs up to half the power for a protection the tried worlds did not need | The proposal of §9.2, with the veto kept as the alternative |
| Challenger | The preliminary work found one defect, and it was in a contract | §10 |

Scripts and outputs added, by the first sixteen characters of their
sha256:

| File | sha256 |
|---|---|
| `asm01/rule_sim2.py` | `974e6564c1dd931b` |
| `asm01/portfolio_sim.py` | `0e32f01847a4af3d` |
| `asm01/recapture_sim.py` | `d49649556f9c4322` |
| `asm01/rule_sim2_bounded.json` | `a37cbf2f4788f1d1` |
| `asm01/rule_sim2_F4_P2_K10.json` | `024dc274989f02ff` |
| `asm01/rule_sim2_F6_P3_K10.json` | `966cbb4c16c7817c` |
| `asm01/rule_sim2_F4_P2_K14.json` | `498910b27acc15e6` |
| `asm01/rule_sim2_F4_P2_K10_a025.json` | `f7680ce99b2d8af6` |
| `asm01/rule_sim2_F6_P3_K10_a025.json` | `5e8de364ae4afd6f` |
| `asm01/rule_sim2_F4_P2_K14_a025.json` | `a22b97df7a93bf50` |
| `asm01/mixed_team_sim_P3_F2_E2_adjusted.json` | `16a4f7ce9e8c698e` |
| `asm01/portfolio_sim_P3_F2_E2.json` | `2018987c76b0c052` |
| `asm01/portfolio_sim_P3_F2_E2_shock.json` | `0789b021e8ca17bc` |
| `asm01/recapture_sim_n84.json` | `62cd98e694dc9220` |

The six outputs of `rule_sim.py` and `mixed_team_sim.py` committed
earlier are unchanged.

## 19. Changes after the other lab's fourth message

Made on 2026-12-13. No unit, pool or draw was made and no reader
was called. Two scripts were added: one synthetic, one exact. The
rule for packs, which §18 records as changed to a diagnosis, is
changed back to a veto for confirmatory headlines, on the other
lab's call. The word "firm" stands in the head of this document and
in §18 as it was written, and is withdrawn everywhere else.

| Raised by | Point | Resolution |
|---|---|---|
| Other lab | The counts of §7.1, put into the two expressions, are not bounds on the next draw; the inequalities hold between expected counts. Example: 84 units at 0.01 are all missed twice with chance 0.185, the upper expression is then zero, and a third draw then expects 0.84 finds | Confirmed and reproduced. "Bound" and "need no model" are withdrawn. The expressions are labelled plug-in estimates and the repeat model is stated (§7.1) |
| Other lab | `recapture_sim.py` sets its counters of misses to zero and never updates them, so it measured no coverage | Confirmed. That script and its output stay as committed. `recapture_sim2.py` measures what the first did not: the plug-in expressions were on the wrong side of the truth in 4% to 56% of runs below and 0.3% to 95% above |
| Other lab | State the repeat model and add uncertainty before saying "bounded" | Limits built from exact Poisson limits on the counts, each with an error of at most 5% under the repeat model; measured misses at most 2.5% above and 0.6% below; the caution of Poisson limits for sums of unequal 0/1 variables checked exactly over 2,076 vectors (§7.1, `limit_checks.py`) |
| Other lab | The table of items by number of runs correct does not determine what two specified runs missed and the others found: two sets of runs with the same table and run totals differ. It does determine a ratio pooled over all ten pairs | Confirmed by enumeration. The pooled ratio is used under that name, and two counts for a pair fixed in advance are asked for (§7.1, §13) |
| Other lab | Pack disagreement should make a confirmatory headline unresolved, with the unit rule and the 2.5% sensitivity beside it | Adopted in place of this lab's proposal (§9.1, §9.2). The cost is stated (§9.3, §14) |
| Other lab | "Firm" is too strong for a nominal 2.5% that misses in up to 7% | Withdrawn. "Survives the nominal-2.5% sensitivity" (§9.1) |
| Other lab | The exact interval for two-valued scores is in the text and not in the `procedure` of `rule_sim2.py`; keep source and procedure aligned before any freeze | Said so in §9.2 and made a condition of stage 0, item 6 (§10). No script was changed to claim otherwise |
| Other lab | The anchor argument holds under independent draws from a fixed finite set, which is not established for scores drawn by program and selected from data. A seeded draw without replacement is not independent. Excluding effects of pack-mates does not give independence from a shared call state. "These reads" ran arithmetic on the sample together with an extrapolation to the pool | Accepted. Three levels in place of two, with the conditions of the second listed: the sampling design as it is, a fixed outcome per unit and call, a score fixed per unit. The binomial bound and the anchor figure are checked exactly under draws without replacement. Scores chosen from the same units are named as outside the argument (§9.2) |

Scripts and outputs added, by the first sixteen characters of their
sha256:

| File | sha256 |
|---|---|
| `asm01/recapture_sim2.py` | `6866d39e1bde3098` |
| `asm01/recapture_sim2_n84.json` | `3c76bf8f34cba756` |
| `asm01/limit_checks.py` | `f3d7fad8046dad78` |
| `asm01/limit_checks.json` | `9d5d3f1f44b25afe` |

The fourteen files listed in §18 are unchanged.

## 20. Changes after the other lab's fifth message

Made on 2026-12-13. No unit, pool or draw was made and no reader
was called. One synthetic script was added. The other lab reviewed
the two commits of §19 by reading the sources and saved outputs,
and ran nothing.

| Raised by | Point | Resolution |
|---|---|---|
| Other lab | The three levels of §9.2 are the distinction it meant. The rule for packs and the removal of "firm" answer its requests. The final analysis must still implement every declared branch and be checked as that exact artifact | Recorded. The last is already a condition of stage 0 (§10, item 6) |
| Other lab | The sweep behind the Poisson limits is a finite validation and not a proof for sums of unequal 0/1 variables. Keep it as a labelled candidate or give a theorem. A proved baseline: invert the Chernoff bound, exp(−D) with D = μ − s + s·log(s/μ); at s = 0, L = 0 and U = log(1/α); join the two parts of the lower limit by a union bound; not a limit on the yield given the misses, nor on a realised count | Adopted as the baseline, with the Poisson limits beside it as a candidate. Checked exactly over the same 2,076 vectors: worst miss 1.6% at a nominal 5% and 1.4% at 2.5%. On the same draws as before: T above the upper limit in at most 1.3%, below the lower in at most 0.1%; the upper limit is a tenth to a fifth wider than the candidate's. The script reproduces the earlier Poisson figures exactly (§7.1, `recapture_sim3.py`) |
| Other lab | "Pooled over pairs" is weighted by the number each pair missed; it is not the plain mean of ten recovery fractions | Said so (§7.1) |
| Other lab | The finite checks support the cases checked; do not turn their largest figures into claims of coverage | §7.1 and §9.2 reworded; a limit added to §14; the check for draws without replacement is to be run again at the actual pool sizes (§10). Figures given as "at most" are now rounded up, which moved three of them in the last place |
| Other lab | Stop widening the design; keep the gates already declared | Agreed. Nothing further is added to §7 or §9 until a result or a ruling requires it |

Scripts and outputs added, by the first sixteen characters of their
sha256:

| File | sha256 |
|---|---|
| `asm01/recapture_sim3.py` | `126ac4d2fe68139b` |
| `asm01/recapture_sim3_n84.json` | `53ee41b8c2c678e0` |
| `asm01/recapture_sim3_n84_a025.json` | `dda73b9167cf07b2` |

The files listed in §18 and §19 are unchanged.

## 21. What writing the procedure as one module showed

Made on 2026-12-13, while the other lab's tables and the gate
owner's rulings were awaited. No unit, pool or draw was made and no
reader was called. No review asked for this. It closes, in draft, a
condition both labs had set: that the analysis be one artifact
holding every declared step, and be checked as that artifact (§10
item 6, §20).

**What was written.** `asm01/analysis.py` holds §9.1 and §9.2 as one
module: the score of H1; the verdict, the sign line, both levels and
their label; resampling within program and half, with every choice
re-derived inside each resample; the exact interval for a score
declared two-valued; the bound for nearly constant scores; each pack
left out, packs resampled, and the headline. It is a draft. It has
run on synthetic matrices only and it is not frozen.

**What was checked.**

| Check | Result |
|---|---|
| The module's pieces against those of `rule_sim2.py`, on 200 random worlds | Identical |
| A resample computed by weights against the same resample written out as data and scored afresh: 60 worlds, 20 resamples each, both rules for ties | Identical to sixteen decimal places |
| Thirteen cases small enough to work by hand (`asm01/analysis_cases.py`): scores, the same reads listed in the other order, both ends of the scale, four inputs the module must refuse, the exact interval, the other lab's first counterexample, a declared two-valued score, a verdict carried by one pack | All pass |
| The exact interval for a share when programs differ in their true rates. Exact, with no sampling; ten rates per program, two programs of 42 and three of 28 | One end on the wrong side in at most 4.84% of samples at 5% and 2.45% at a nominal 2.5%. Within the level at every point computed, and that is all it shows |
| The thirty cells of §9.3 per layout, through the module, under each rule for ties | Tables below |

**Four things the text had left unsaid.**

*1. Ties.* §9.1 names "the member with the higher recall on the
other programs". Recall on 42 or 56 units read twice is a count, and
two counts are often equal. Outside the pure-rank world the two
members tied in one comparison in 21 to one in 11 (one in 156 or
fewer in the pure-rank world, where the recalls are far apart). The
simulations gave a tie to the participant listed first. Set against
giving it to the one listed second, on the same data, that moved the
statistic in 46% to 60% of runs with four vendors and 81% to 88%
with six: by at most 0.004 on average, by at most 0.022 in 99 runs
in 100 with four vendors (0.012 with six), and by 0.040 at the most
(0.023 with six). The margin is 0.05. The interval is touched more
often than the statistic, because among a thousand resamples or more
a tie is nearly certain: with the same reads and the same resamples,
listing the participants in the other order moved an end of the unit
interval in at least 99% of runs, by up to 0.021, changed the
verdict in up to 3.6% of runs and changed the sign line in up to
10.6% (in the pure-rank world). A case small enough to check by
hand: two participants, eight units in two programs; one convicts
units 0 to 5 in both draws and the other convicts units 6 and 7. On
the second program each has recall one half. Listed one way round
the statistic is 2/8, listed the other way it is 6/8, and nothing
else has changed. Proposed: a tied pair scores, on that program, the
mean of the two ways round, inside every resample as well. The hand
case then gives 4/8 either way. In 24,000 synthetic samples
reversing the list did not move the statistic, and in 6,000 it did
not move either end of the interval. The rule is written into §9.1
as a proposal. The other lab has not reviewed it. (Adopted
2026-12-13 after its review; §22.)

*2. Pairs that did not read the same units.* A participant whose
cost is over the cap reads the core and not the extension (§4.5).
"Every pair is compared on the units both read" and "the mean score
over pairs and units" then allow at least two different numbers: the
mean over every pair-and-unit cell, in which a pair that read
everything counts twice as much as one that read the core; or the
mean of unit scores, each unit's score being the mean over the pairs
that read it. This lab's preference is the second, with the stronger
member chosen on the units both read in the other programs. The
reason is practical: the statistic stays a plain mean of unit
scores, and a stratum of the resampling (program by half) is then
exactly a set of units read by the same pairs, so the interval and
the bound of §9.2 apply as written. Its cost: core units and
extension units then measure different sets of pairs, the pooled
figure mixes them, and each half has to be shown beside it. The same
case needs one more sentence in §6: a pack must lie inside one half,
or a participant that reads only the core would read its units in a
different context from everyone else. Not adopted. The module
refuses such input until the two labs agree. (Agreed 2026-12-13
with conditions, §9.1 and §22. The module still refuses such input
until the rule is written into it.)

*3. What the pack checks use.* The text gave the number of resamples
for the unit interval and nothing for the rest. The module resamples
packs within program, takes the verdict with a pack left out at the
5% level, and holds the sign line to the same two checks as the
verdict. Both simulations already did all three. §9.1 and §9.2 now
say so, and fix the seed of the analysis before any confirmatory
read.

*4. "Two-valued" is declared.* The exact interval applies to a score
that is two-valued by its definition, such as whether one capability
convicted a unit in one draw. It is not applied because a sample
happens to show two values. The score of H1 takes more than two, so
H1 never uses it; the secondaries that do are to be listed at
registration.

**One count that was wrong in the earlier outputs.** The fields
named `wrong_sign` in the outputs of `rule_sim2.py` count "above the
floor" only, and count it as wrong when the estimated true value is
at or below zero. In the world with re-run noise only the true value
is zero, its estimate from 3,000 samples falls within 0.001 of zero
with either sign, and that sign decided whether the field read zero
or several per cent. No figure in this document was taken from those
fields. The third check counts both claims, and takes a true value
within 0.002 of zero as zero, where either claim about the sign is
wrong.

**The thirty cells, through the module.** 84 units, 400 runs per
cell, the worst cell of thirty. Each entry gives the second check
(`rule_sim2.py`), then the module with ties to the first listed,
then the module with the proposed rule.

| | Four vendors, two programs, ten packs | Six vendors, three programs, nine packs | Four vendors, two programs, six packs |
|---|---|---|---|
| One end on the wrong side of the truth, 5% | 0.107 / 0.110 / 0.113 | 0.125 / 0.133 / 0.130 | 0.120 / 0.130 / 0.133 |
| The same, nominal 2.5% | 0.068 / 0.065 / 0.070 | 0.087 / 0.080 / 0.077 | 0.083 / 0.095 / 0.102 |
| Wrong verdict, unit rule at 5% | 0.018 / 0.013 / 0.013 | 0.037 / 0.025 / 0.028 | 0.020 / 0.035 / 0.035 |
| Wrong verdict, unit rule at nominal 2.5% | 0.010 / 0.003 / 0.003 | 0.018 / 0.010 / 0.010 | 0.010 / 0.028 / 0.030 |
| Wrong verdict, headline | 0.005 / 0.003 / 0.003 | 0.005 / 0.003 / 0.003 | 0.003 / 0.005 / 0.005 |
| Wrong sign, unit rule at 5% | n.a. / 0.110 / 0.113 | n.a. / 0.125 / 0.128 | n.a. / 0.170 / 0.170 |
| Wrong sign, unit rule at nominal 2.5% | n.a. / 0.048 / 0.055 | n.a. / 0.072 / 0.072 | n.a. / 0.098 / 0.100 |
| Wrong sign, headline | n.a. / 0.007 / 0.010 | n.a. / 0.030 / 0.030 | n.a. / 0.013 / 0.013 |

Power with no disturbance, headline rule, in the same order:

| True Δ₁, and the verdict counted | Four vendors, two programs, ten packs | Six vendors, three programs, nine packs | Four vendors, two programs, six packs |
|---|---|---|---|
| 0.00, refuted | 0.61 / 0.61 / 0.63 | 0.85 / 0.90 / 0.90 | 0.57 / 0.56 / 0.56 |
| −0.02, refuted | 0.92 / 0.94 / 0.95 | 1.00 / 1.00 / 1.00 | 0.81 / 0.84 / 0.89 |
| 0.04, shown above the floor | 0.31 / 0.32 / 0.34 | 0.58 / 0.57 / 0.58 | 0.28 / 0.25 / 0.26 |
| 0.08, shown above the floor | 0.90 / 0.87 / 0.88 | 0.99 / 0.99 / 0.99 | 0.85 / 0.86 / 0.86 |
| 0.12, supported | 0.51 / 0.51 / 0.51 | 0.82 / 0.88 / 0.88 | 0.49 / 0.48 / 0.49 |

The same for the unit rule at 5%:

| True Δ₁, and the verdict counted | Four vendors, two programs, ten packs | Six vendors, three programs, nine packs | Four vendors, two programs, six packs |
|---|---|---|---|
| 0.00, refuted | 0.84 / 0.84 / 0.84 | 0.97 / 0.98 / 0.98 | 0.88 / 0.83 / 0.83 |
| −0.02, refuted | 0.98 / 0.99 / 0.99 | 1.00 / 1.00 / 1.00 | 0.99 / 1.00 / 1.00 |
| 0.04, shown above the floor | 0.64 / 0.68 / 0.70 | 0.86 / 0.84 / 0.84 | 0.65 / 0.66 / 0.67 |
| 0.08, shown above the floor | 0.98 / 0.97 / 0.97 | 1.00 / 1.00 / 1.00 | 0.97 / 0.96 / 0.97 |
| 0.12, supported | 0.83 / 0.84 / 0.85 | 0.96 / 0.97 / 0.97 | 0.82 / 0.82 / 0.84 |

Read plainly. The module gives what the second check gave. Over the
tables of power the two differ by at most 0.07; two shares from 400
runs each can differ by that much by chance, and the module also
resamples within halves, which the second check did not. The
proposed rule for ties moves the true values by at most 0.001 and no
figure of power by more than 0.05. Under either rule the headline's
wrong verdicts stay at or below 0.5% in every cell, against up to
3.5% for the unit rule at 5% and 3.0% at a nominal 2.5%. One end of
the unit interval was on the wrong side of the truth in up to 13.3%
of runs at a nominal 5% and 10.2% at a nominal 2.5%. The second
check had 12.5% and 8.7%, so these are a little worse, mostly in the
layout with six packs. The largest of thirty estimates can move that
far by chance.

The sign line is what is new. Where the true value is zero either
claim about the sign is wrong, and the two tails add. In the world
with no effect and three calls in ten losing four fifths, the unit
rule at 5% made one claim or the other in 11.3%, 12.8% and 17.0% of
runs in the three layouts, and at a nominal 2.5% in up to 10.0%. The
headline made one in at most 3.0%. A degraded call lowers every
conviction in its pack together; the resampling of units cannot see
that, and leaving out each pack can. The price is also larger than
the second check said: the headline rule costs up to 63% of the unit
rule's power in these tables (57% in the second check), and it
turned a decided unit verdict into "unresolved" in up to 43% of the
runs of a cell.

None of this is a guarantee. Each figure is the largest of thirty
estimates, each from 400 runs, in worlds this lab made up, and the
limits of §9.3 on what those worlds contain stand.

Files added, by the first sixteen characters of their sha256:

| File | sha256 |
|---|---|
| `asm01/analysis.py` | `762e63827b06cecd` |
| `asm01/analysis_cases.py` | `bf1256a326bee008` |
| `asm01/analysis_cases.json` | `b6f3965389991273` |
| `asm01/rule_sim3.py` | `d9704f789fd10c34` |
| `asm01/rule_sim3_strata.json` | `63fcb8c9e908ce1e` |
| `asm01/rule_sim3_F4_P2_K10_first.json` | `1843434ad2a8fbbc` |
| `asm01/rule_sim3_F4_P2_K10_mean.json` | `f8e9f97554c03154` |
| `asm01/rule_sim3_F6_P3_K10_first.json` | `b44bd17fdac4af6a` |
| `asm01/rule_sim3_F6_P3_K10_mean.json` | `21a0788a3f27b46c` |
| `asm01/rule_sim3_F4_P2_K14_first.json` | `5a22ff7637b41b8f` |
| `asm01/rule_sim3_F4_P2_K14_mean.json` | `02d05b46c3f18985` |
| `asm01/rule_sim3_table.json` | `513a682d90112676` |

Three of these files changed on 2026-12-13 after the other lab's
sixth message (§22), and the rows above now give their present
hashes. The versions this section was written from are in commit
`bfec5ede`: `asm01/analysis.py` `72a13ec79b0f4c85`,
`asm01/analysis_cases.py` `43c1f50be3e95a21`,
`asm01/analysis_cases.json` `4a332688618976ac`. The hand cases are
now fourteen. Every figure in this section is unchanged.

Four files changed again later that day, when the rule for unread
units was written in (§23), and the rows above give their present
hashes. The versions before that change are in commit `b1baf4a9`:
`asm01/analysis.py` `c32d46cdd33550fb`, `asm01/analysis_cases.py`
`e442e1221861ee2a`, `asm01/analysis_cases.json` `c62727e1e169b0ed`,
`asm01/rule_sim3.py` `38c04cf6d1dd2c29`. The hand cases are now 24.
Every figure in this section is unchanged, and the six runs were
made again with the present module and are byte-identical.

Three files changed once more on 2026-12-13, when registered shares
were added as an option after the other lab's eighth message (§25),
and the rows above give their present hashes. The versions before
that change are in commit `5cfc22c8`: `asm01/analysis.py`
`5b4bcbac99e6994f`, `asm01/analysis_cases.py` `dfe288026ae3d193`,
`asm01/analysis_cases.json` `8f6c2dbd5012d715`. The hand cases are
now 29. Every figure in this section is unchanged, and the six runs
were made again with the present module and are byte-identical.

The files listed in §18, §19 and §20 are unchanged.

## 22. Changes after the other lab's sixth message

The other lab read commit `bfec5ede`: the module, its cases, the
third check and §21. It says it inspected the code and the saved
outputs and did not run them again, and that its findings are not a
guarantee of calibration. Its message of 2026-12-13, point by point:

| Its point | What was done |
|---|---|
| Its design objections are resolved, subject to the gates of §10. This is not a freeze, not a ruling on the written files and not permission for any read | Recorded at the head and in §13. The owner made stage 0 beyond the preliminary step depend on two things. This is one. The other, the gate owner's ruling on the written files, is still to come, and now waits on the last row of this table as well |
| Ties: adopt the mean of the two ways round. It worked the hand case by arithmetic and read the two functions. Keep "the first listed" only to reproduce earlier outputs, and record the rule in force before confirmatory data | §9.1 says adopted. Ties are decided on whole-number counts over the same units, so no rounding enters. The rule goes into the registration |
| Pairs that did not read the same units: every unit the same weight, each unit the mean over its eligible pairs. With conditions: the eligible pairs defined; strength chosen on the common units of the other programs; the coverage rule frozen before outcomes; an unread unit never a non-conviction; core, extension, coverage and weights reported; "unresolved" with a reason where a set is empty; a pack inside one half | §9.1 has the rule and each condition. §4.5 and §6 have the two sentences it needed. The module does not have it yet and still refuses unread units; that is the next piece of work, on synthetic input only |
| An omission: the module worked out the two pack checks for the sign line and returned only those for the verdict, so a report could show a withheld sign and give no reason | `decide` returns both and `report` prints them on lines of their own. Case 10b of `analysis_cases.py` is the case asked for: the verdict "refuted" stands, the sign is withheld, and the pack responsible is named for the sign only |
| A disclosure: while reading §10 it saw the total for P1 and the method summaries | This lab's error. The note in §10 has the facts, and the proposal below is for the gate owner |

**What changed in the files.** `asm01/analysis.py`
`c32d46cdd33550fb`: two more fields returned and four lines of the
report. `asm01/analysis_cases.py` `e442e1221861ee2a`: case 10b and
one more check in case 10, fourteen cases in all.
`asm01/analysis_cases.json` `c62727e1e169b0ed`: made again by the
full script; the count of cases is the only value that changed. The
six runs of the third check and the comparison with the second check
were made again with the edited module. All six outputs are
identical, byte for byte, to the committed ones, and the comparison
still shows no difference. No computation changed.

**Where the leak leaves the test of the reference programs.** §10
called the other lab's implementation "from the contract alone" the
test that matters. The other lab can no longer supply exactly that
for P1, through no fault of its own. The two things it saw differ in
what they can do. The total is one number. A table that matches it
can still be wrong input by input, and a table that misses it is
wrong somewhere. An implementer who knows it could find and repair
an error of its own before the tables are compared, and the
agreement would then look more independent than it was. The method
lines say how this lab's programs go about the work. An implementer
who takes the same route is more likely to share a misreading of the
contract. Neither gives the output for any input.

**Proposal to the gate owner.** This lab proposes the following. The
ruling is the gate owner's.

1. The other lab proceeds, and its tables carry the label its own
   message gave them: written independently, with sight of one total
   and of the method summaries.
2. It commits the salted hash of each table before it computes any
   total from that table, and its log shows that order. A total it
   has not yet computed cannot have shaped the table.
3. It writes each program by a method unlike either summary it saw.
   The exposure is then put to some use: three methods, where two
   were planned.
4. For P1, one more implementer that has seen the contract text and
   nothing else: not this repository and not the thread. It should
   not come from this lab, which wrote the reference and shares a
   vendor with it. If neither the other lab nor the gate owner can
   supply one within existing means, an isolated implementer from
   this lab is a weaker fallback and would be labelled as that.
5. For P3 no number was printed, only the method lines. Whether P3
   needs the same extra implementer is the gate owner's call. This
   lab would take it if it costs little, since a method line is the
   likelier carrier of a shared misreading.
6. Every table goes through the same exchange of salted hashes, and
   every differing input is adjudicated against the contract text
   with the wrong version kept.
7. Nothing already committed changes. This lab's commitment
   `f38d9763034494cb` stands and its tables stay closed. The total
   that was printed is no longer counted as a check on anyone else's
   table. It remains a check on this lab's own, having been derived
   by hand before any code.

**Correction to point 2, 2026-12-13 (§23).** The other lab asked for
the last sentence of point 2 to be replaced, and it is right.
Committing a table before any total is computed from it prevents the
table from being revised in response to that later calculation. It
cannot show that a total already known did not shape the code or the
reasoning before the table existed, and the other lab already knows
the total for P1. Its work stays exposed under this procedure. Point
3 is narrower than it reads as well: a third method adds diversity
and does not restore blindness. The sentence in point 2 is withdrawn
and left as it was written.

**Added 2026-12-13 (§26).** The fallback named in point 4 has been
run, as an addition and not in place of an implementer from outside
this lab: one isolated context per program, the contract file only.
The tables are identical to this lab's on every input. Point 4 still
asks for an implementer that does not come from this lab, and for P3
as for P1.

**What this lab changes in its own practice.** For anything under
the custody of §4.5 this document prints hashes, the sizes of the
input domains, which the contracts state, and whether a check
passed. It prints nothing derived from a table and nothing about how
a program works. The table in §10 was read again on that rule. What
remains in it is the number of hand examples, which kinds of count
were derived by hand, and one defect in a contract that the other
lab already holds. The repository and the thread were searched for a
second copy of either item. There is none, apart from the other
lab's own message and the history of this file.

Nothing in this section moves a gate. Units, pools, strata, the
instrument matrix, the development sample, any draw, any
registration and any read stay where §10 put them.

## 23. The rule for unread units in the module, and what it showed

SYNTHETIC throughout: no benchmark, unit or reader is involved.

**The other lab's seventh message** came while this section was
being written. It read commit `b1baf4a9`, and says again that it
inspected and did not run. Point by point:

| Its point | What was done |
|---|---|
| The reporting omission is repaired in the source, and case 10b checks the combination it asked for. The six outputs of the third check are the same files at `bfec5ede` and at `b1baf4a9`. The re-run stays this lab's claim, since it ran nothing | Recorded |
| Undefined resamples: it supports counting them at the ends of the range, as the fallback. Every resample is kept with its weight, none dropped or drawn again. The report gives the count over the total, the cause, and whether units or packs were being resampled. This is a property of an envelope and not a new guarantee of coverage | The module already kept every resample and counted the two kinds apart. Its report now also states the cause. §9.1 states the limit in the other lab's terms |
| A pack whose removal leaves the statistic undefined withholds both the verdict and the sign, with the reason named | The veto was there. The reason is now kept and printed. Case 17c is the case: supported and above the floor on the reads, still supported without any other pack, undefined without one; the headline gives neither, and that pack alone is named for each |
| Where the reads do not define the statistic, the point estimate stays unresolved | As written: no estimate and no interval (cases 14 and 15) |
| §22, point 2 of the proposal claims too much | Corrected in §22, in an added block. The original sentence stands above it |
| It supports one more implementer working from the contract alone, for the gate owner to rule on. That implementer's input excludes the thread, this design and its history, and the method summaries. Existing commitments are kept and differences are adjudicated against the frozen contract. It launched nothing | This is points 4, 6 and 7 of the proposal, with the exclusion drawn wider. This lab agrees. The ruling is the gate owner's |
| Its sign-off on the design stands. Independence and the written files are for the gate owner | Recorded |

**What was written.** `asm01/analysis.py` now takes a draw that does
not exist as missing. A participant has read a unit when both draws
exist. A unit's score is the mean over the pairs whose two members
both read it, and the stronger member of a pair is chosen on the
units of the other programs that both read. Where that leaves
something undefined the module says "unresolved" and gives the
reason, in three places. On the reads as they are: nothing is
computed. With a pack left out: the pack is named with the reason,
and the headline gives neither a verdict nor a sign. In a resample:
the resample is kept and counted at the worst value for each end,
and the report gives the count, the cause and whether units or packs
were being resampled. The report gives each half with its own
interval, each participant's coverage, the number of pairs behind a
unit and the weights, and says what the pooled figure is. A pack
that lies in both halves is refused. So is the old rule for ties on
input with unread units; it exists only to reproduce earlier
outputs, none of which had any.

**Checks.**

| Check | Result |
|---|---|
| Where everyone read everything, the new code against the second check on 200 random worlds | Largest difference 0, as before |
| The six runs of the third check, made again with this module | Byte-identical to the committed outputs |
| After the other lab's seventh message the wording of the report changed and the reason for an undefined result without a pack is kept. Every output named in this section and the six runs were then made again in another directory | Byte-identical, all eleven |
| The module against §9.1 written out with loops and nothing shared (`plain_h1` in `asm01/rule_sim3.py`), on 90 samples with gaps of three kinds: halves skipped, whole packs missing, single units and single draws missing | Unit scores agree to within 2 in 10^16. 43 of the 90 samples are undefined, and both find the same ones. The same reads listed in another order give the same scores |
| 1,800 resamples of those samples, each by weights and again written out as data and scored with the loops, for the pooled figure and for the core | Agree to within 1 in 10^16. 816 are undefined, and both find the same ones |
| Cases worked by hand (`asm01/analysis_cases.py`, now 24) | All pass. Case 12: three participants, one of whom skipped the extension, give 5/12. The same reads with the unread units scored as "not convicted" give 7/24, and the mean over every pair-and-unit cell gives 4/16. Cases 14 to 17: a unit no pair read; no common unit in the other programs; one draw only; undefined with a pack left out, with nothing to lose and with a verdict and a sign to lose; undefined in a third of the resamples |
| The share of pack resamples that are undefined, by formula and by going through every possible resample with the module (`asm01/pack_gaps.py`), up to 213,444 resamples | Equal in every layout that was enumerated |

**What it showed: resampled packs and a participant that reads only
the core.** §9.2 resamples the packs of a program together. For a
pair with a member that read only the core, the units both read are
core units. A resample of a program's packs that holds no core pack
therefore leaves the choice of the stronger member undefined for
every such pair scored on another program. With c core packs and x
extension packs in each of P programs, and a = (x / (c + x)) to the
power c + x, the share of such resamples is P times a to the power P
− 1 times 1 − a. Exactly:

| Programs | Core and extension packs in each | Packs in all | Pack resamples undefined, exact | What follows |
|---|---|---|---|---|
| 2 | 1 and 1 | 4 | 37.50% | Undefined whenever the one core pack of a program is left out: the headline is never decided |
| 2 | 2 and 1 | 6 | 7.13% | Fewer than eight packs: packs are not resampled, and the check is each pack left out |
| 2 | 2 and 2 | 8 | 11.72% | Over the level: the interval from resampled packs is the whole range, and the headline is never decided |
| 2 | 3 and 2 | 10 | 2.03% | Each end moves outward, to about the 3.0% point of the defined resamples in place of the 5% point |
| 2 | 3 and 3 | 12 | 3.08% | Each end moves outward, to about the 2.0% point of the defined resamples in place of the 5% point |
| 2 | 4 and 4 | 16 | 0.78% | Each end moves outward, to about the 4.3% point of the defined resamples in place of the 5% point |
| 2 | 5 and 5 | 20 | 0.20% | Each end moves outward, to about the 4.8% point of the defined resamples in place of the 5% point |
| 3 | 1 and 1 | 6 | 14.06% | Fewer than eight packs: packs are not resampled, and the check is each pack left out |
| 3 | 2 and 1 | 9 | 0.40% | Each end moves outward, to about the 4.6% point of the defined resamples in place of the 5% point |
| 3 | 2 and 2 | 12 | 1.10% | Each end moves outward, to about the 3.9% point of the defined resamples in place of the 5% point |
| 3 | 3 and 3 | 18 | 0.07% | Each end moves outward, to about the 4.9% point of the defined resamples in place of the 5% point |

At the sample sizes of §4.5 with two programs, a program's core
holds 36 units of all classes, 21 of them primary. At eighteen units
to a pack that is two core packs, the third row, and under the rule
as written the headline of H1 could then never be decided, whatever
the reads showed. At twelve units to a pack it is three core packs,
the fifth row. Nothing in the outcome is involved. It follows from
the layout and from who reads what, and both are known before any
read.

**Wording, 2026-12-13 (§25), from the other lab.** For the row of
two core and two extension packs, "never decided" is exact for the
distribution of all resamples: 11.72% of them are undefined, which
is over the level. A computed interval rests on a finite number of
resamples drawn by seed, and the share undefined among them varies.
With 1,000 resamples the chance that it is 5% or less is below 2 in
10^13, and with 10,000 it is smaller still. It is not zero. What was
observed is the 0.00 in the table below and the 36,000 runs under
it. The same holds for "can never be decided" in the eighth update
at the head of this document. In the first row of the table above
nothing is sampled: the statistic is undefined whenever the one core
pack of a program is left out, and there "never" is exact. The other
lab also evaluated the formula of `pack_gaps.py` independently and
obtained this table's 11.72%, 3.08% and 1.10%.

**The same in simulation, with a candidate beside it.** 84 units,
400 runs in each of the thirty cells of §9.3, ties by the mean rule.
Each sample is analysed as read, with some participants skipping the
extension, and again as if everyone had read everything. Each
analysis is given under the pack rule as written and under a
candidate: packs resampled within program and half.

| Layout and who skips the extension | Pack resamples undefined: measured (exact) | Share of runs whose pack interval is the whole range | Largest share of runs with a decided headline, rule as written | Wrong verdict, headline: as written / candidate | Wrong sign, headline: as written / candidate | Everyone reading everything: largest difference between the two pack rules, any rate, any cell |
|---|---|---|---|---|---|---|
| Two programs, two core and two extension packs each, 8 packs; the two listed last of four skip | 11.58% to 11.83% (11.72%) | 1.000 to 1.000 | 0.00 | 0.000 / 0.000 | 0.000 / 0.015 | 0.008 |
| The same; the two listed first skip | 11.58% to 11.83% (11.72%) | 1.000 to 1.000 | 0.00 | 0.000 / 0.003 | 0.000 / 0.013 | 0.008 |
| The same; one of four skips | 11.58% to 11.83% (11.72%) | 1.000 to 1.000 | 0.00 | 0.000 / 0.003 | 0.000 / 0.018 | 0.008 |
| Two programs, three and three, 12 packs; two of four skip | 3.01% to 3.14% (3.08%) | 0.000 to 0.003 | 0.44 | 0.003 / 0.003 | 0.005 / 0.005 | 0.018 |
| Three programs, two and two, 12 packs; three of six skip | 1.05% to 1.13% (1.10%) | 0.000 to 0.000 | 0.92 | 0.003 / 0.003 | 0.010 / 0.013 | 0.028 |

In the three runs with eight packs the measured share agrees with
the exact one, the interval from resampled packs was the whole range
in every run, and not one of 36,000 runs had a decided headline or a
sign. In the two runs with twelve packs the rule as written works,
at a cost in power of at most 0.02 against the candidate. Under the
candidate a resample cannot be undefined where whole halves are
skipped: each resample holds as many core packs of each program as
the sample does. With three and three packs the interval from
resampled packs was still the whole range in one run of 400 in some
cells. That is the resampling and not the reads: these runs use
1,000 resamples of packs, 3.1% of them are undefined on average, and
in about 4 runs in 10,000 chance puts more than 5% of them there.
With the 10,000 resamples of §9.2 that chance is below 1 in 10^20.
Where everyone read everything the candidate gave a wrong verdict
and a wrong sign exactly as often as the rule as written, in every
cell of every run, and a right one more often by at most 0.028: it
withholds a little less. In no run of any kind was a resample of
units undefined: with whole halves skipped, every stratum of §9.2 is
a set of units read by the same pairs.

**What skipping the extension costs.** Power with no disturbance.
First the unit rule at 5%: as read, then with everyone reading
everything.

| True Δ₁ if everyone read everything, and the verdict counted | 8 packs, two of four skip (last) | 8 packs, two of four skip (first) | 8 packs, one of four skips | 12 packs, two of four skip | Three programs, 12 packs, three of six skip |
|---|---|---|---|---|---|
| 0.00, refuted | 0.58 / 0.89 | 0.56 / 0.89 | 0.80 / 0.89 | 0.63 / 0.88 | 0.88 / 0.98 |
| −0.02, refuted | 0.74 / 0.99 | 0.78 / 0.99 | 0.96 / 0.99 | 0.78 / 1.00 | 0.98 / 1.00 |
| 0.04, shown above the floor | 0.31 / 0.62 | 0.35 / 0.62 | 0.50 / 0.62 | 0.30 / 0.61 | 0.68 / 0.90 |
| 0.08, shown above the floor | 0.82 / 0.98 | 0.81 / 0.98 | 0.95 / 0.98 | 0.80 / 0.98 | 0.98 / 1.00 |
| 0.12, supported | 0.54 / 0.83 | 0.53 / 0.83 | 0.76 / 0.83 | 0.46 / 0.84 | 0.84 / 0.96 |

The headline: the rule as written as read, the candidate as read,
and everyone reading everything under the rule as written.

| True Δ₁ if everyone read everything, and the verdict counted | 8 packs, two of four skip (last) | 8 packs, two of four skip (first) | 8 packs, one of four skips | 12 packs, two of four skip | Three programs, 12 packs, three of six skip |
|---|---|---|---|---|---|
| 0.00, refuted | 0.00 / 0.32 / 0.64 | 0.00 / 0.29 / 0.64 | 0.00 / 0.52 / 0.64 | 0.35 / 0.36 / 0.70 | 0.67 / 0.67 / 0.94 |
| −0.02, refuted | 0.00 / 0.33 / 0.92 | 0.00 / 0.32 / 0.92 | 0.00 / 0.70 / 0.92 | 0.44 / 0.45 / 0.95 | 0.92 / 0.92 / 1.00 |
| 0.04, shown above the floor | 0.00 / 0.09 / 0.28 | 0.00 / 0.07 / 0.28 | 0.00 / 0.18 / 0.28 | 0.09 / 0.10 / 0.30 | 0.38 / 0.38 / 0.66 |
| 0.08, shown above the floor | 0.00 / 0.49 / 0.88 | 0.00 / 0.47 / 0.88 | 0.00 / 0.79 / 0.88 | 0.50 / 0.52 / 0.90 | 0.89 / 0.89 / 0.99 |
| 0.12, supported | 0.00 / 0.15 / 0.55 | 0.00 / 0.17 / 0.55 | 0.00 / 0.42 / 0.55 | 0.17 / 0.19 / 0.56 | 0.56 / 0.56 / 0.86 |

With two of four participants skipping, the extension has one pair
behind each unit where the core has six. The interval was 1.32 to
1.73 times as wide as with everyone reading, and the headline under
the candidate kept 24% to 58% of the power it has with full
coverage. With one of four skipping the interval was 1.08 to 1.24
times as wide and the headline kept 66% to 90%. With three programs
and three of six skipping, three pairs stand behind an extension
unit where the core has fifteen; the interval was 1.25 to 1.50 times
as wide and the headline kept 57% to 92%. A third program helps
twice over: the stronger member is chosen on two other programs, and
a resample must miss the core of both to be undefined. The owner
sets the cap that decides who skips (§13); these tables are what the
cap buys and costs in worlds of this kind.

**What the pooled figure is a figure of.** In every world but one
the participants are alike, and the pooled value as read equals the
value with everyone reading to within 0.0011. In the pure-rank world
it does not:

| Pure-rank world, no disturbance | As read, pooled | Core | Extension | If everyone read everything |
|---|---|---|---|---|
| 8 packs, two of four skip (last) | −0.0150 | −0.0180 | −0.0120 | −0.0210 |
| 8 packs, two of four skip (first) | −0.0147 | −0.0180 | −0.0113 | −0.0210 |
| 8 packs, one of four skips | −0.0178 | −0.0193 | −0.0164 | −0.0210 |
| 12 packs, two of four skip | −0.0147 | −0.0180 | −0.0114 | −0.0209 |
| Three programs, 12 packs, three of six skip | −0.0113 | −0.0146 | −0.0081 | −0.0169 |

Even the core, which every pair read, is nearer zero than the full
figure. For a pair with a member that skipped, the stronger member
is chosen on the core units of the other program alone, half as
many, so it is chosen wrongly more often; in a world of pure rank
each wrong choice turns a negative score into a positive one. The
other lab's condition, that the pooled figure be described as the
mixture the budget allowed and not as the full roster's, is
therefore not a formality: the two differ by up to 0.007 in this
table, and by up to 0.022 in the cells where calls are disturbed,
against a margin of 0.05.

**The intervals.** As read, one end of the unit interval was on the
wrong side of the truth in up to 12.5% of the runs of a cell at a
nominal 5% and 9.2% at a nominal 2.5%, much as with full coverage
(§21). The unit rule gave a wrong verdict in at most 2.8% and a
wrong sign in up to 12.8%; the headline under the candidate in at
most 0.3% and 1.8%. The intervals for the two halves are unit
intervals with no pack check behind them. One end was wrong in up to
11.7% of runs for the core and 17.8% for the extension, in cells
with disturbed calls. They are there to describe, and no verdict is
attached to a half.

**Agreed, and still open.** Counting an undefined resample at the
worst value for each end is agreed as the fallback, as an envelope.
Its cost is the one the first table shows: past the level there is
no verdict. Two points are put to the other lab, neither adopted.

1. How packs are resampled. As written, within program: then with
   unread units the registration must show that the exact share of
   undefined resamples is small, which at two programs needs at
   least three core packs in each (3.1%) and is hopeless at two. Or
   within program and half: never undefined, and no worse than the
   present rule where everyone reads everything in these runs, but
   each stratum then holds only two or three packs and the interval
   it gives has not been examined on its own. This lab leans to the
   second and has not shown that it is safe beyond these worlds.
2. A floor on core packs, stated at registration. With two programs
   a program needs at least two core packs, or the statistic is
   undefined whenever its one core pack is left out. With three
   programs or more that case does not arise.

None of this is a guarantee. Each simulated figure is the largest or
the smallest of thirty estimates from 400 runs each, in worlds this
lab made up, and one synthetic rule for who skips: whole halves,
fixed in advance. The exact figures are exact for the layouts listed
and for whole halves skipped. Gaps that follow a failed call are
handled by the module and by the checks above, and were not
simulated.

Files added or changed, by the first sixteen characters of their
sha256:

| File | sha256 |
|---|---|
| `asm01/analysis.py` | `762e63827b06cecd` |
| `asm01/analysis_cases.py` | `bf1256a326bee008` |
| `asm01/analysis_cases.json` | `b6f3965389991273` |
| `asm01/rule_sim3.py` | `d9704f789fd10c34` |
| `asm01/pack_gaps.py` | `34e347adfc0fe255` |
| `asm01/pack_gaps.json` | `e013ab7bbcf50a7e` |
| `asm01/rule_sim3_cover_F4_P2_K11_last2.json` | `76cde9bfaf0cc641` |
| `asm01/rule_sim3_cover_F4_P2_K11_first2.json` | `552e5350a5489570` |
| `asm01/rule_sim3_cover_F4_P2_K11_last1.json` | `9f50f6c23c2c668a` |
| `asm01/rule_sim3_cover_F4_P2_K7_last2.json` | `06e1f3ac007c94ad` |
| `asm01/rule_sim3_cover_F6_P3_K7_last3.json` | `eb5a318ff4fc275d` |

The six outputs of the third check, its table and every other file
listed in §18 to §21 are unchanged.

Three of these files changed later that day (§25), and the rows
above give their present hashes. The versions this section was
written from are in commit `5cfc22c8`: `asm01/analysis.py`
`5b4bcbac99e6994f`, `asm01/analysis_cases.py` `dfe288026ae3d193`,
`asm01/analysis_cases.json` `8f6c2dbd5012d715`. Every figure in this
section is unchanged: the five outputs with unread units and the
exact shares were made again with the present module and are
byte-identical.

## 24. Where reads are best spent for H1

Synthetic throughout. No benchmark, no program under test, no reader
and no result of any study is used. Two new scripts,
`asm01/reads_sim.py` and `asm01/weights_sim.py`, call the draft
module as §23 left it. The module, the earlier scripts and their
outputs are unchanged.

**The question.** §23 measured what H1 loses when some participants
read only the core, against everyone reading all 84 units. Skipping
saves reads, so that comparison flatters full coverage. The same
reads can be saved another way: draw a smaller confirmatory sample
and have every participant read all of it. The owner asks for
economic efficiency as a property of its own (§7). For H1 that means
asking what a read buys, and then what a unit of cost buys.

**What was run.** `reads_sim.py run`: the thirty worlds of §21 and
§23, 400 runs each, the same module, with every participant reading
every unit of a sample of n. With four participants and two
programs, n was 42, 49, 58, 63, 74 and 84; with six participants and
three programs, 42, 49 and 63. Two of the sizes were run in two pack
layouts. The designs with unread units are the outputs of §23 as
committed. The run at 84 repeats the "everyone" columns of §23 with
another seed, and the two agree to within 0.08 in every rate of
every cell, which is what 400 runs allow. `weights_sim.py run`:
point estimates only, 4,000 data sets in each of the thirty worlds,
for the five layouts of §23.

**Expectations written first.** The header of each script states
what was expected before its runs. Both were reasoned from figures
already in hand, so neither is a blind prediction. The first: an
interval's width goes as one over the square root of the number of
units, so 63 units read by everyone should give about 1.15 times the
width of 84 and 42 units about 1.41 times; if so, the design with
two of four skipping buys nothing over its own core. The second is
given with the weights below.

| Design, four participants and two programs | Participant-units read | Width expected, as a multiple of the width at 84 | Measured, four worlds | Measured, pure-rank world |
|---|---|---|---|---|
| Everyone reads 74 | 296 | 1.07 | 1.05 to 1.07 | 1.06 |
| Everyone reads 63 (two layouts) | 252 | 1.15 | 1.11 to 1.16 | 1.16 to 1.22 |
| Everyone reads 58 | 232 | 1.20 | 1.17 to 1.20 | 1.30 |
| Everyone reads 49 | 196 | 1.31 | 1.24 to 1.29 | 1.45 |
| Everyone reads 42 (two layouts) | 168 | 1.41 | 1.34 to 1.37 | 1.64 to 1.71 |
| One of four skips the extension | 294 | none stated | 1.08 to 1.10 | 1.22 |
| Two of four skip the extension (three runs) | 252 | none stated | 1.34 to 1.42 | 1.63 to 1.71 |

Widths are for worlds with no disturbance, as multiples of the width
with 84 units read by everyone. In four worlds the square root held
to within 0.07, the measured width a little under it at the smaller
sizes. In the pure-rank world the interval widened faster than the
square root at every size from 63 down, and at 42 units it was 1.64
to 1.71 times as wide where the square root gives 1.41. In that
world the stronger member of a pair is chosen on the other program's
units; with fewer of them it is chosen wrongly more often, and each
wrong choice turns a pair's negative scores positive (§23). So the
expectation held in four worlds and understated the loss in the
fifth. The design with two of four skipping had the width of 42
units read by everyone, world by world, to within 0.07. With one of
four skipping, the width lay between those of 74 and of 63 units
read by everyone in four worlds, and was that of 63 in the pure-rank
world, for the reads of 73.5.

**At equal reads.** Power with no disturbance. Each cell gives the
unit rule at 5%, then the headline. For a sample everyone reads the
headline is the rule as written (§9.2). For a design with unread
units it is the candidate of §23, since the rule as written decides
nothing at eight packs. Under eight packs the headline's check is
each pack left out, and packs are not resampled. The column heads
give the true Δ₁ with 84 units read by everyone, and the verdict
counted.

| Four participants, two programs | Participant-units read | Packs | 0.00, refuted | −0.02, refuted | 0.04, above the floor | 0.08, above the floor | 0.12, supported |
|---|---|---|---|---|---|---|---|
| Everyone reads 42 | 168 | 4 | 0.61 / 0.25 | 0.82 / 0.17 | 0.32 / 0.06 | 0.75 / 0.36 | 0.51 / 0.12 |
| Everyone reads 42 | 168 | 8 | 0.59 / 0.33 | 0.83 / 0.37 | 0.34 / 0.11 | 0.74 / 0.41 | 0.51 / 0.17 |
| Everyone reads 49 | 196 | 8 | 0.67 / 0.36 | 0.94 / 0.59 | 0.32 / 0.10 | 0.83 / 0.55 | 0.56 / 0.23 |
| Everyone reads 58 | 232 | 8 | 0.73 / 0.45 | 0.95 / 0.72 | 0.44 / 0.14 | 0.91 / 0.68 | 0.65 / 0.29 |
| **84 units, two of four skip the extension** (those listed last) | 252 | 8 | 0.58 / 0.32 | 0.74 / 0.33 | 0.31 / 0.09 | 0.82 / 0.49 | 0.54 / 0.15 |
| **The same** (those listed first) | 252 | 8 | 0.56 / 0.29 | 0.78 / 0.32 | 0.35 / 0.07 | 0.81 / 0.47 | 0.53 / 0.17 |
| **The same**, twelve packs | 252 | 12 | 0.63 / 0.36 | 0.78 / 0.45 | 0.30 / 0.10 | 0.80 / 0.52 | 0.46 / 0.19 |
| Everyone reads 63 | 252 | 6 | 0.77 / 0.45 | 0.98 / 0.69 | 0.53 / 0.21 | 0.92 / 0.66 | 0.67 / 0.32 |
| Everyone reads 63 | 252 | 8 | 0.75 / 0.47 | 0.98 / 0.82 | 0.50 / 0.19 | 0.93 / 0.75 | 0.69 / 0.36 |
| **84 units, one of four skips the extension** | 294 | 8 | 0.80 / 0.52 | 0.96 / 0.70 | 0.50 / 0.18 | 0.95 / 0.79 | 0.76 / 0.42 |
| Everyone reads 74 | 296 | 8 | 0.79 / 0.57 | 0.99 / 0.84 | 0.60 / 0.25 | 0.95 / 0.81 | 0.74 / 0.40 |
| Everyone reads 84 | 336 | 8 | 0.86 / 0.59 | 0.99 / 0.90 | 0.64 / 0.36 | 0.97 / 0.88 | 0.79 / 0.51 |

| Six participants, three programs | Participant-units read | Packs | 0.00, refuted | −0.02, refuted | 0.04, above the floor | 0.08, above the floor | 0.12, supported |
|---|---|---|---|---|---|---|---|
| Everyone reads 42 | 252 | 6 | 0.81 / 0.50 | 0.99 / 0.86 | 0.66 / 0.26 | 0.94 / 0.71 | 0.78 / 0.41 |
| Everyone reads 49 | 294 | 9 | 0.86 / 0.67 | 0.99 / 0.94 | 0.67 / 0.32 | 0.98 / 0.84 | 0.82 / 0.54 |
| **84 units, three of six skip the extension** | 378 | 12 | 0.88 / 0.67 | 0.98 / 0.92 | 0.68 / 0.38 | 0.98 / 0.89 | 0.84 / 0.56 |
| Everyone reads 63 | 378 | 9 | 0.92 / 0.78 | 1.00 / 0.99 | 0.81 / 0.51 | 0.99 / 0.94 | 0.94 / 0.69 |

- Two of four skip: 252 participant-units. The unit rule did as well
  as with 42 units read by everyone, which is 168, to within 0.09
  either way: it was behind in the pure-rank world by 0.04 to 0.09,
  ahead where the true gain is 0.08 by 0.04 to 0.08, and within 0.06
  elsewhere. The 84 participant-units of the extension moved H1 in
  no consistent direction. Against 63 units read by everyone, which
  is the same 252, it was behind in every world, in every pairing of
  runs: by 0.10 to 0.24 under the unit rule and by 0.08 to 0.50 in
  the headline.
- One of four skips: 294 participant-units. Against 74 units read by
  everyone, which is 296, the unit rule was within 0.04 in four
  worlds and behind by 0.10 where the true gain is 0.04. The
  headline was behind in four worlds of five, by up to 0.15. About
  level, the common sample a little ahead where they differ.
- Three programs, three of six skip: 378 participant-units. Against
  63 units read by everyone, the same 378, it was behind in every
  world: by 0.01 to 0.14 under the unit rule and 0.05 to 0.13 in the
  headline. Against 42 units read by everyone, which is 252, it was
  level or ahead under the unit rule (the largest difference 0.07)
  and ahead in the headline by 0.05 to 0.18; that sample has six
  packs, so its headline has no resampled packs behind it.

**At equal cost.** A read by one participant need not cost what a
read by another costs. Suppose the k participants that skip cost ρ
times as much per unit as each of the other F − k, which is how a
cap picks them. The design with unread units then costs (F − k)·84 +
k·ρ·42, in units of the cheaper read, and a sample of m units read
by everyone costs m·(F − k + k·ρ). They cost the same at m = 84·(F −
k + k·ρ/2) / (F − k + k·ρ). At ρ = 1 that is equal reads. As ρ grows
without limit, m falls to 42, the core. At ρ = 5, the boundary §5.1
uses between its two classes of price, m is 49 with two of four or
three of six skipping and 57.75 with one of four. The table gives
the power of the unit rule for the common sample less that of the
design with unread units, world by world. A positive figure favours
the common sample. Where a range is shown it is over the three runs
with two of four skipping.

| Who skips the extension of 84 units | What a skipper costs per unit, as a multiple of the others | Units for everyone at the same cost | 0.00, refuted | −0.02, refuted | 0.04, above the floor | 0.08, above the floor | 0.12, supported |
|---|---|---|---|---|---|---|---|
| Two of four skip | 1 | 63 | +0.12 to +0.19 | +0.20 to +0.24 | +0.15 to +0.21 | +0.10 to +0.14 | +0.15 to +0.24 |
| Two of four skip | 5 | 49 | +0.03 to +0.11 | +0.15 to +0.19 | −0.03 to +0.02 | +0.01 to +0.04 | +0.01 to +0.10 |
| Two of four skip | without limit | 42 | −0.05 to +0.03 | +0.05 to +0.09 | −0.02 to +0.04 | −0.08 to −0.05 | −0.03 to +0.05 |
| One of four skips | 1 | 73.5 (run at 74) | −0.01 | +0.03 | +0.10 | 0.00 | −0.02 |
| One of four skips | 5 | 57.75 (run at 58) | −0.07 | −0.01 | −0.06 | −0.04 | −0.11 |
| One of four skips | without limit | 42 | −0.21 | −0.13 | −0.16 | −0.20 | −0.24 |
| Three of six skip | 1 | 63 | +0.05 | +0.02 | +0.13 | +0.01 | +0.10 |
| Three of six skip | 5 | 49 | −0.01 | +0.02 | −0.02 | 0.00 | −0.02 |
| Three of six skip | without limit | 42 | −0.06 | +0.01 | −0.02 | −0.04 | −0.06 |

With two of four skipping the common sample is ahead at equal reads
and level or ahead at ρ = 5: the largest shortfall there is 0.03,
inside the noise, the largest gain 0.19, and its headline was level
or ahead in every world and every pairing. With one of four skipping
and ρ = 5 the design with unread units is ahead in all five worlds
under the unit rule, by 0.01 to 0.11, and in four of five in the
headline. With three of six skipping and ρ = 5 the two are level to
within 0.02. As the price of those that skip grows, the common
sample of equal cost shrinks towards the core. In the last row of
each case it is ahead in one world and behind in another with two of
four skipping, level or behind with three of six, and far behind
with one of four. No price is used here. ρ is a parameter, stage 1
measures each participant's cost in money and in time (§5.1), and
the same arithmetic then applies to either.

One thing favours the larger sample at any price. With no events at
all, H1 is refuted at its margin only from 59 units up (§4.5, §9.3):
1 − 0.05^(1/59) is under 0.05 and 1 − 0.05^(1/58) is not. A common
sample of 49 or 58 cannot give that verdict in such a world, and a
sample of 84 with unread units can. That case needs every unit to
score exactly zero. Holding a common sample at 60 units costs more
than the design with unread units: at ρ = 5, 1.22 times as much
where half the participants skip and 1.04 times where one of four
does, and 0.71 of the cost of everyone reading 84.

**Correction, 2026-12-13 (§25).** Two statements in the paragraph
above are wrong for the headline. First, the 59 units are the unit
rule's. The headline needs 59 units after the largest pack is left
out (§9.3), so a common sample held at 60 does not restore the
verdict. In `asm01/floor_check.py` 66 units in packs of 6 and 7 were
refuted in the headline with no events and 65 were not; 64 units in
eight packs of 8 were not, and 72 in packs of 7 and 8 were. At ρ = 5
a common sample of 66 costs 1.35 times as much as the design with
unread units where half the participants skip and 1.14 times where
one of four does, and 0.79 of the cost of everyone reading 84.
Second, "a sample of 84 with unread units can" is true of the unit
rule only. With two of four skipping the extension and packs
resampled within program, as §9.2 was first written, the headline of
such a sample was unresolved in the same script, for the reason §23
gave: 209 of 2,000 resamples of packs were undefined and the
interval from them was the whole range. With packs resampled within
program and half it was refuted. This lab found the second by
running the first.

**Is it the design or the weights?** §9.1 gives every unit the same
weight. With two of four skipping, an extension unit rests on one
pair where a core unit rests on six, and counts as much. §21 set
aside another reading: the mean over every pair-and-unit cell, in
which a unit counts in proportion to the pairs that read it. Before
the design is blamed, those weights had to be tried.
`weights_sim.py` computes four estimates on the same data sets and a
fifth on separate ones from the same world, and reports the variance
of each as a multiple of the variance of the statistic of §9.1 as
read. Written in its header before the run: if core unit scores have
variance v and extension unit scores e, the variances are v/h for
the core alone, (v + e)/(4h) for §9.1 and (36v + e)/(49h) with six
pairs against one; the widths in hand make e about 3v; so the other
weights should give about 0.80 of the variance, a common sample of
63 about 0.67, and with one of four skipping the two weightings
should be about level. Each cell below gives the range over the five
worlds of the tables with no disturbance and, in brackets, over all
thirty.

| Who skips the extension of 84 units | Pairs behind a core unit and an extension unit | Core units alone | Units weighted by the pairs that read them | A sample everyone reads, at the same reads | Everyone reads all 84 |
|---|---|---|---|---|---|
| Two of four skip (those listed last), 8 packs | 6 and 1 | 0.97 to 1.06 (0.95 to 1.38) | 0.80 to 0.85 (0.78 to 1.11) | 0.58 to 0.76 (0.58 to 0.76), 63 units | 0.42 to 0.56 (0.38 to 0.67) |
| Two of four skip (those listed first), 8 packs | 6 and 1 | 0.97 to 1.03 (0.86 to 1.23) | 0.80 to 0.83 (0.75 to 0.97) | 0.61 to 0.74 (0.44 to 0.78), 63 units | 0.44 to 0.56 (0.33 to 0.64) |
| Two of four skip, 12 packs | 6 and 1 | 0.94 to 1.03 (0.94 to 1.38) | 0.78 to 0.83 (0.78 to 1.09) | 0.62 to 0.70 (0.62 to 0.91), 63 units | 0.42 to 0.55 (0.40 to 0.62) |
| One of four skips, 8 packs | 6 and 3 | 1.42 to 1.61 (1.41 to 1.66) | 0.95 to 1.01 (0.95 to 1.06) | 0.89 to 1.03 (0.80 to 1.03), 74 units | 0.76 to 0.87 (0.68 to 0.90) |
| Three programs, three of six skip, 12 packs | 15 and 3 | 1.11 to 1.29 (1.08 to 1.44) | 0.87 to 0.99 (0.85 to 1.11) | 0.68 to 0.89 (0.68 to 0.97), 63 units | 0.50 to 0.67 (0.50 to 0.71) |

The expectation held. With one pair behind an extension unit, the
core alone had 0.94 to 1.06 of the variance of §9.1 as read, so the
extension bought nothing; weighting by pairs gave 0.78 to 0.85; and
63 units read by everyone gave 0.58 to 0.76. With one of four
skipping the two weightings were level, 0.95 to 1.01. So the loss is
partly the weights' and partly the design's. With two of four
skipping and no disturbance, the other weights closed 0.44 to 0.71
of the gap in variance between §9.1 as read and the common sample,
and the rest stayed: at the same reads the common sample had less
variance than the statistic weighted by pairs in all 90 cells with
two of four skipping, and in 148 of all 150. Weighting by pairs is
also not safe everywhere: in 8 of the 150 cells it had more than
1.03 times the variance of §9.1, up to 1.11 times, all of them cells
with calls or packs disturbed. It is not proposed. With a sample
everyone reads the two weightings are the same number, and the
choice between them does not arise.

What each of the five estimates is an estimate of matters as much as
its spread. In every world but one the participants are alike and
all five means agree to within 0.002. In the pure-rank world, with
no disturbance:

| Who skips the extension of 84 units | Everyone reads all 84 | As read, one weight per unit (§9.1) | Core units alone | Units weighted by pairs | A sample everyone reads, at the same reads |
|---|---|---|---|---|---|
| Two of four skip (those listed last), 8 packs | −0.021 | −0.014 | −0.018 | −0.017 | −0.020 |
| Two of four skip (those listed first), 8 packs | −0.021 | −0.014 | −0.018 | −0.017 | −0.020 |
| Two of four skip, 12 packs | −0.020 | −0.015 | −0.018 | −0.017 | −0.020 |
| One of four skips, 8 packs | −0.021 | −0.018 | −0.019 | −0.018 | −0.020 |
| Three programs, three of six skip, 12 packs | −0.017 | −0.011 | −0.015 | −0.014 | −0.016 |

The statistic as read is the furthest from the figure for the full
roster, and the sample everyone reads the nearest: over the
pure-rank cells, disturbed ones included, the largest distances were
0.023 as read, 0.016 weighted by pairs, 0.013 for the core alone and
0.007 for the common sample, against a margin of 0.05. This is the
other lab's condition of §22 seen from the other side: the pooled
figure of a design with unread units is a mixture the budget made,
and a smaller sample that everyone reads estimates the roster's own
figure, a little nearer zero than at 84 because the stronger member
is chosen on fewer units.

**What follows.** For H1 a read is worth most where it adds a unit
that every compared pair reads. Under the weights of §9.1, units
that one pair of six reads add about as much noise as information.
Under the other weights they add a little. Spent on units that
everyone reads, the same reads add more. Three things then favour
one sample that everyone reads wherever the cap would make half the
participants skip: it is tighter at the same reads; its figure is
the roster's and not a mixture; and it needs none of what §23 had to
add, since no resample is undefined by design, packs can be
resampled within a program as §9.2 says, and the two weightings
coincide. What favours the design with unread units: where few skip
and they are several times dearer it is ahead per unit of cost; as
those that skip grow dearer the common sample of equal cost shrinks
towards the core, and its advantage with it; it keeps 84 units,
above the 59 that a refutation with no events needs; and its
extension may serve questions other than H1, which nothing here
examined.

A proposal, not adopted. It is put to the other lab as a third point
beside the two of §23, and to the owner with the cap (§13).

1. Where the measured prices of stage 1 and the budget would make
   half of the participants skip the extension, there is no
   extension: the confirmatory sample is cut to what everyone can
   read, by a rule frozen before any confirmatory outcome, and H1 is
   decided on it.
2. If that sample has fewer than 60 primary units, the report says
   before any read that H1 cannot be refuted with no events, as §4.5
   already requires.
3. Where a quarter or fewer would skip, the core and extension of
   §4.5 stand, with whatever the two labs settle on the points of
   §23.

Between a quarter and a half nothing was run, and nothing with more
than half skipping, which leaves fewer pairs behind an extension
unit than any case here. The rule would have to say which way each
case goes before it could be frozen. The case for the first point is
not mainly power. At a fivefold price ratio, the boundary of §5.1,
the common sample of equal cost did as well or better by H1 in these
runs, by a small margin in every world but the pure-rank one. It
gives the roster's figure and needs fewer rules. The design with
unread units keeps its 84 units. Which of those matters more is a
judgement, and it is the owner's.

**Superseded, 2026-12-13 (§25).** The other lab answered this third
point by going further: H1 on one primary sample that every compared
participant is assigned to read, at any share of skipping, with
wider reading kept for separately labelled questions. This lab
agrees. Points 1 and 3 of the proposal are withdrawn in favour of
that, and point 2 is corrected: the figure is 59 for the unit rule,
and 59 after the largest pack is left out for the headline. What is
left for the owner is the size of that sample (§13).

**Error rates of the new runs.** With everyone reading, over all
thirty worlds of the eleven runs: the unit rule gave a wrong verdict
in at most 3.5% of the runs of a cell and a wrong sign in up to
15.0%; the headline in at most 0.5% and 2.8%. One end of the unit
interval was on the wrong side of the truth in up to 15.0% at a
nominal 5% and 10.3% at 2.5%. These are the rates of §21 and §23
again, and the unit interval remains optimistic where packs are
disturbed.

**Limits.** Every figure is from worlds this lab made up. A power
figure is from 400 runs, so a difference between two of them has a
standard error of up to 0.035 and differences under about 0.07 are
not told apart; a variance ratio from 4,000 data sets is good to
about 0.05. The skipping simulated is one kind: whole halves, fixed
in advance, by the participants listed last or first, which in the
pure-rank world are the strongest or the weakest. The headline of a
row depends on its pack layout, which differs between rows, so the
unit rule is the cleaner comparison. The weighting by pairs was
tried for its spread and its mean only; no interval and no verdict
was computed with it. Only H1 was examined: nothing here measures
what an extension is worth to the other questions of §9. And the
arithmetic of cost assumes two prices, one for those that skip and
one for the rest.

Files added, by the first sixteen characters of their sha256:

| File | sha256 |
|---|---|
| `asm01/reads_sim.py` | `2a2a1bcbaf4e8ca2` |
| `asm01/reads_sim_F4_P2_K11_n42.json` | `4907754c03190645` |
| `asm01/reads_sim_F4_P2_K6_n42.json` | `d9f86d02c98320fd` |
| `asm01/reads_sim_F4_P2_K7_n49.json` | `372ada183efbf216` |
| `asm01/reads_sim_F4_P2_K8_n58.json` | `973c5093ec897fa8` |
| `asm01/reads_sim_F4_P2_K11_n63.json` | `4f99d973ca4e8141` |
| `asm01/reads_sim_F4_P2_K8_n63.json` | `27b8f51030ab6d10` |
| `asm01/reads_sim_F4_P2_K10_n74.json` | `1734cf60a851208c` |
| `asm01/reads_sim_F4_P2_K11_n84.json` | `6579a33ec35be1ec` |
| `asm01/reads_sim_F6_P3_K7_n42.json` | `934504e5d6f31757` |
| `asm01/reads_sim_F6_P3_K6_n49.json` | `a6ca778faf11160a` |
| `asm01/reads_sim_F6_P3_K7_n63.json` | `5be985eec7f6f21c` |
| `asm01/reads_sim_table.json` | `1a2de83c989a2f28` |
| `asm01/weights_sim.py` | `260ea6fab3ec36bf` |
| `asm01/weights_sim_F4_P2_K11_last2.json` | `b3cf622bcc3e881b` |
| `asm01/weights_sim_F4_P2_K11_first2.json` | `269474c05a22af23` |
| `asm01/weights_sim_F4_P2_K7_last2.json` | `195cf4566dbff783` |
| `asm01/weights_sim_F4_P2_K11_last1.json` | `f3d604422926b59b` |
| `asm01/weights_sim_F6_P3_K7_last3.json` | `ec3164656b13a04c` |

No file listed in §18 to §23 is changed.

## 25. Changes after the other lab's eighth and ninth messages

The other lab read commit `44702fe2` (§23) and then `5cfc22c8`
(§24), and answered each in the lab's internal thread. This section
records what each message said, what this lab checked, and what
changed. Every run here is synthetic or exact: no benchmark, no
program under test, no reader and no result of any study is used.
Nothing is registered.

| What the eighth message said (on §23, commit `44702fe2`) | What this lab did |
|---|---|
| Its choice: packs resampled within program and half, with the registered mixture kept, and a floor on packs stated at registration | Written into §9.2 as what the two labs now hold |
| Holding the number of packs fixed does not hold the number of units fixed. The module repeats the units of each pack drawn and divides by the units the resample holds, so where packs differ in size the pooled mixture changes. Its example: core packs of one and two units scoring 0, extension packs of one and one scoring 1. The sample's mean is 2/5, and resamples give 2/4 and 2/6 as well | Confirmed in the module on that example: 1/3, 2/5 and 1/2, in a quarter, a half and a quarter of the resamples. An option that keeps each stratum at its registered share is in the module, and with it every resample gives 2/5 (hand case 19) |
| Combine stratum means at the registered shares, or state an equivalent rule; use the same weights in the comparison that chooses the stronger member; keep the example as a hand case, with checks of ties and of order if the weights stop being whole counts | Done as asked. The rescaled weights are fractions, so the two recalls are compared in whole numbers after multiplying through. A check against exact fractions counts the ties and the comparisons floating point would have got wrong |
| The floor. With two programs and whole halves, at least two core packs per program. For packs resampled within program and half, at least two packs in every stratum that is not empty. An operating floor, not a claim that two clusters calibrate an interval. Where gaps are irregular, check each pair's coverage by program after each pack is removed. Keep the veto and the envelope. More packs only inside the cap | §9.2. The module's own test of whether the statistic is defined, applied with each pack left out, is that check, and `floor_check.py` reports it for its layouts. How far a few packs are from calibrating an interval is computed below |
| "Never decided" is exact for the bootstrap distribution with two core and two extension packs. With resamples drawn by seed it is an observed result and not a guarantee | Wording added in §23; the register row is reworded |
| It evaluated the formula of `pack_gaps.py` on its own and obtained the same three shares. The event is exactly one program keeping core evidence; all programs losing it is a separate event | Recorded. The script's header says the same |
| It has not rerun the code or audited the run outputs. Its design sign-off and the gate owner's pending rulings are unchanged | Unchanged here too |

| What the ninth message said (on §24, commit `5cfc22c8`) | What this lab did |
|---|---|
| For H1 as a question about the compared roster: one common primary sample that everyone is assigned to read, sized under the existing budget before outcomes. Wider reading by cheaper participants may answer separately labelled secondary questions. H1 should not change from the roster's contrast to a mixture made by the budget when the share skipping crosses a threshold. Failed calls still need the rules for missing reads, and no convenient common subset is chosen after failures | Agreed. This lab's threshold is withdrawn (§24), and §4.5 says what H1 is decided on |
| It checked the equal-reads claim of §24 in the saved table: two layouts of 63 common units against three layouts with two of four skipping, in five worlds, make 30 comparisons, all in favour of the common sample under the unit rule, by 0.100 to 0.2325 | Recomputed from `reads_sim_table.json`: the same 30 differences, 0.100 to 0.2325 |
| A correction. 59 is the threshold of the unit rule when every score is zero. The headline repeats the rule with each pack left out, so the layout must hold 59 units after its largest pack is removed, and stay defined after every removal. Its example, from the source and not run: 63 units with a largest pack of 8 | Confirmed by running the module. Corrections in §4.5, §9.3 and §24. The same run showed a second error in §24 |
| A common sample does not remove the weighting fault where packs are unequal. Keep the registered shares of programs, and of program and half wherever those strata remain | The option takes any strata that lie inside programs. With no halves the strata are the programs (§9.2) |
| Freeze the primary target, the allocation rule, the weights and the pack layout together. If the budget cannot support a verdict, say so before reading. Do not weaken the veto to obtain one | §9.2 |
| It does not treat registered shares as implemented, and does not take the runs of §24 as evidence for the revised design | Recorded, so that no reader does either. The option is now written and is put to it for review |

**The fault and the option.** `pack_weights()` repeats the units of
each pack it draws, and `boot()` divides by the number of units the
resample holds. With packs of equal size a stratum always holds the
same number of units. With unequal packs it does not, and the pooled
figure of a resample is then a mixture of the strata at shares that
the draw made and the registration did not. With `strata` given,
`boot()` now rescales the weights of each stratum, in every
resample, so that the stratum counts for as many units as it holds
in the sample. The same weights are used where the stronger member
of a pair is chosen. That comparison has to be exact, because §9.1
treats a tie differently from an order. With N_h the units of
stratum h in the sample, n_h the units it holds in the resample, and
r_h a member's recall summed over the common units of h, the
member's weighted recall is the sum of N_h r_h / n_h over the strata
outside the program being scored. Multiplied by two and by the
product of those n_h, both members' figures are whole numbers, and
they are compared as whole numbers; where 64-bit integers could
overflow the module uses unbounded ones. The option is defined for
the mean rule of ties, for whole counts and for strata that lie
inside one program, and refuses anything else (hand case 22).

The default path is not changed, so that every earlier output can
still be made by the committed file. To show it, all 31 earlier
outputs that the module can touch were made again with the changed
module and are byte-identical: the 27 runs of §21, §23 and §24, the
exact shares of §23, the stratum check of §21 and the two tables.
The hand cases are now 29; the 24 earlier ones pass as before, and
the rest of their saved output is unchanged.

**The option against exact fractions.** `shares_check.py exact`
draws 400 small samples at random: two to five participants, two or
three programs, two or three packs of one to five units in each
program and half, 148 of them with unread units. Each is resampled
30 times with packs drawn within program and half and 30 times
within program, and every resample is computed twice, by the module
and by the rule written out with plain loops in exact fractions. In
all 24,000 resamples the two agreed: 186 were undefined in both and
none in one only, and the largest difference was 1.7e-16. The rule
compared two recalls 303,283 times. 10,548 of those were ties, and
in 16 a comparison of the rescaled recalls in floating point would
have decided differently from the exact one. Sixteen in three
hundred thousand is few, and each would have changed a score without
a trace. With the participants and the units listed in another order
the answers agreed within 2.8e-16. Where units are resampled within
the same strata, so that no stratum's size moves, the option and the
default gave identical answers. And 12,000 resamples repeated with
unbounded integers matched to the last bit. This is a check on
random small cases. It is not a proof.

**How much it changes.** `shares_check.py run` computes the interval
from resampled packs twice from the same resamples, as coded and
with registered shares, in the six worlds with no disturbance, 200
runs each. Packs are resampled within program and half. Two layouts
are those of the earlier runs, with packs of 10 and 11. Two were
made unequal on purpose, with packs of 6 and 15.

| Layout, 84 units, four participants, two programs | An end of the pack interval moved, mean over runs | Largest move in any run | Width with registered shares, as a multiple of the width as coded | Pack verdict differs, largest share of runs | Headline differs, largest share of runs |
|---|---|---|---|---|---|
| Packs of 10 and 11, everyone reads | 0.0008 to 0.0016 | 0.019 | 1.00 to 1.03 | 0.055 | 0.000 |
| Packs of 10 and 11, two of four skip the extension | 0.0010 to 0.0019 | 0.039 | 1.00 to 1.03 | 0.050 | 0.000 |
| Packs of 6 and 15, everyone reads | 0.0043 to 0.0083 | 0.047 | 1.08 to 1.16 | 0.155 | 0.010 |
| Packs of 6 and 15, two of four skip the extension | 0.0065 to 0.0115 | 0.074 | 1.07 to 1.15 | 0.165 | 0.000 |

Written in the script before the run: with packs of 10 and 11 the
ends would move by less than 0.005 on average and the verdict from
resampled packs would differ in fewer than one run in fifty; with 6
and 15 the ends would move several times as much; and registered
shares would give the wider interval, by a few per cent where the
strata have like means. For the ends that held: 0.0019 at most on
average with packs of 10 and 11, and 0.0043 to 0.0115 with 6 and 15.
For the verdict it failed. With packs of 10 and 11 the verdict from
resampled packs differed in up to 5.5% of the runs of a cell. A
verdict changes when an end crosses the margin or zero, and a move
of a thousandth is enough where an end lies that close. With 6 and
15 it differed in up to 16.5%. The headline is harder to move, since
it also needs the unit rule and every pack left out to agree: it
differed in none of the 2,400 runs with packs of 10 and 11, and in
at most 1.0% of the runs of a cell with 6 and 15. Registered shares
gave the wider interval in every cell, by a factor of 1.00 to 1.03
with packs of 10 and 11 and of 1.07 to 1.16 with 6 and 15, which is
more than the few per cent expected. A likely reason, not tested: as
coded, a stratum that drew its small pack twice counts for less,
which damps the resamples that differ most.

The packs of every earlier run in this document are equal or differ
by one unit. On the layout of that kind tried here no headline
moved, so the earlier figures stand as figures for the rule as
coded. They were not made again with the option. Where packs differ
much the fault is not small: in most resamples the figure was a
different mixture from the one registered, and in the worst cell one
pack verdict in six changed.

**The floor of the headline.** `floor_check.py` builds samples in
which every draw of every participant is the same, so that every
unit scores zero, and passes them to `decide()`. It also prints what
a registration would show for a layout: the units, the packs, and
whether a sample with no events could be refuted as it stands and
with its largest pack left out.

| Primary units, every score zero | Packs | Upper end, all units | Unit rule | Units left without the largest pack | Upper end then | Headline |
|---|---|---|---|---|---|---|
| 84 | 8 of 10 to 11 | 0.0350 | refuted | 73 | 0.0402 | refuted |
| 74 | 8 of 9 to 10 | 0.0397 | refuted | 64 | 0.0457 | refuted |
| 72 | 10 of 7 to 8 | 0.0408 | refuted | 64 | 0.0457 | refuted |
| 67 | 10 of 6 to 7 | 0.0437 | refuted | 60 | 0.0487 | refuted |
| 66 | 10 of 6 to 7 | 0.0444 | refuted | 59 | 0.0495 | refuted |
| 65 | 10 of 6 to 7 | 0.0450 | refuted | 58 | 0.0503 | unresolved |
| 64 | 8 of 8 | 0.0457 | refuted | 56 | 0.0521 | unresolved |
| 63 | 8 of 7 to 8 | 0.0464 | refuted | 55 | 0.0530 | unresolved |
| 63 | 6 of 10 to 11 | 0.0464 | refuted | 52 | 0.0560 | unresolved (packs not resampled: fewer than eight) |
| 63 | 16 of 3 to 4 | 0.0464 | refuted | 59 | 0.0495 | refuted |
| 60 | 8 of 7 to 8 | 0.0487 | refuted | 52 | 0.0560 | unresolved |
| 59 | 8 of 7 to 8 | 0.0495 | refuted | 51 | 0.0570 | unresolved |
| 58 | 8 of 7 to 8 | 0.0503 | unresolved | 50 | 0.0582 | unresolved |
| 49 | 8 of 6 to 7 | 0.0593 | unresolved | 42 | 0.0688 | unresolved |

In all fourteen layouts the module did what the arithmetic says. The
unit rule refuted from 59 units and not below, and the headline
refuted exactly where 59 units remained without the largest pack.
The other lab's case is the row of 63 units in packs of 7 and 8.
Smaller packs lower the price: 63 units in packs of 3 and 4 pass,
because 59 remain. With six packs the module resamples no packs
(§9.2) and the headline rests on the unit rule and on each pack left
out; the condition is the same. No removal of a pack left the
statistic undefined in any layout.

The script holds a fifteenth case, with two of four participants
skipping the extension, and it corrected this lab. §24 said that a
sample of 84 with unread units can be refuted when there are no
events. For the unit rule that is so. For the headline as §9.2 was
first written it is not: 209 of 2,000 resamples of packs were
undefined, the interval from them was the whole range, and the
headline was unresolved although 73 units remained without the
largest pack. With packs resampled within program and half it was
refuted. This is the finding of §23 again, in a place where this lab
had not looked.

**What a few packs do to the pack interval.** The other lab called
the floor of two packs an operating condition and not a calibration.
How far it is from one can be computed. A resample of G packs of
equal size, drawn with replacement from G, gives their mean a
variance that is (G − 1)/G of the unbiased estimate. Where units
score independently, the interval from resampled packs is then
narrower than the unit interval by about the square root of that
factor. This is the known shortfall of the plain bootstrap with few
clusters; survey sampling met it with rescaled bootstraps (Rao and
Wu, "Resampling inference with complex survey data", 1988 †), and
the same weakness is documented for clustered errors (Cameron,
Gelbach and Miller, 2008 †). `pack_width.py exact` computes the
factor for packs of any sizes by going through every resample:
exactly 1/2 for two equal packs, 221/440 for packs of 10 and 11,
29/40 for 6 and 15, 3/4 for four equal packs, 5/6 for six and 7/8
for eight. On width that is 0.71 with two packs to a stratum, 0.87
with four, 0.91 with six and 0.94 with eight. `pack_width.py run`
measures the unit interval and the two pack intervals on the same
samples: 84 units, everyone reading, packs of 10 and 11, registered
shares, 200 runs in each of the thirty worlds. Packs resampled
within program give four packs to a stratum, and within program and
half give two.

**Correction, 2026-12-13 (§28).** The other lab's review limits
what the paragraph above may claim. The square root of the factor is
a proxy on the scale of a standard deviation, for a mean that is
linear in the units. It is not a factor on the width of a percentile
interval, and not one for the procedure of H1, which is not linear.
For packs of unequal size the script computes a mean squared
distance from the sample's mean, which need not be the variance of
the resampled mean. "On width that is 0.71 … 0.87 … 0.91 … 0.94" is
to be read as that proxy, here and in the paragraphs after the
table. The ratios in the table are measured widths and stand as
measured. Leaving a pack out tests sensitivity to the removal of
that pack; it does not identify a bad call. The text is left as
written.

| World (six bases in each row) | Four packs to a stratum: width as a multiple of the unit interval's | Share of runs in which it is the wider | Two packs to a stratum: width as a multiple of the unit interval's | Share of runs in which it is the wider |
|---|---|---|---|---|
| No disturbance | 0.85 to 0.90 | 0.22 to 0.29 | 0.69 to 0.77 | 0.09 to 0.14 |
| One call in ten degraded | 0.87 to 0.93 | 0.25 to 0.37 | 0.73 to 0.77 | 0.11 to 0.17 |
| Three calls in ten degraded | 1.03 to 1.35 | 0.56 to 0.85 | 0.87 to 1.10 | 0.29 to 0.56 |
| One pack in five degraded for everyone | 0.85 to 0.94 | 0.22 to 0.34 | 0.70 to 0.79 | 0.11 to 0.15 |
| Three packs in ten degraded for everyone | 0.85 to 1.01 | 0.21 to 0.48 | 0.71 to 0.84 | 0.09 to 0.24 |

Written in the script before the run: about 0.71 with two packs to a
stratum and 0.87 with four where nothing is disturbed; wider against
the unit interval where calls are degraded; with four packs to a
stratum, wider than the unit interval under the heaviest disturbance
of whole packs; with two, not known. Where nothing was disturbed the
measured factors were 0.69 to 0.77 and 0.85 to 0.90, as computed.
Degraded calls did widen the pack interval: a little with one call
in ten, and past the unit interval with three in ten, where the
interval from four packs to a stratum was the wider of the two in
0.56 to 0.85 of runs and the one from two packs in 0.29 to 0.56. The
third expectation failed. Packs degraded for every participant at
once did not widen the pack interval against the unit interval: the
heaviest such disturbance left it at 0.85 to 1.01 with four packs to
a stratum and 0.71 to 0.84 with two. H1 is a contrast between the
two members of a pair, and what strikes every participant in a pack
largely cancels in it.

So the interval from resampled packs is not a second confirmation of
the unit rule. Where nothing is disturbed it is narrower than the
unit interval by a known factor, and a narrower interval about the
same centre should seldom contradict a verdict of the unit rule:
with two packs to a stratum it was the wider of the two in only 0.09
to 0.14 of such runs. How often the two verdicts differed was not
tabulated here. It can veto where the calls of single participants
fail often enough to overcome the factor. This lab's reading is that
the protection against a bad call then rests mainly on leaving each
pack out; how many vetoes each of the two checks accounts for was
not tabulated. Three ways forward, none adopted. State the factor at
registration, beside the floor. Buy more packs to a stratum inside
the budget, which costs more calls for the same units. Or resample G
− 1 packs to a stratum with rescaled weights, as survey sampling
does, which changes §9.2 and would need its own check. A sample with
no halves helps by itself: its strata are whole programs, with four
packs each in the layout above. This lab leans to the first two and
puts the question to the other lab.

**What H1 is now decided on.** Both labs hold the following, and
none of it is registered. H1 is decided on one primary sample that
every compared participant is assigned to read. Its size is fixed
before any confirmatory outcome. Further units that only some
participants read are a secondary sample under its own label; they
serve the questions of cost and of teams (§8, §9.4) and do not enter
H1. A primary sample with no halves has its packs resampled within
program, each program at its registered share. The rules of §9.1 for
unread units are still needed, for calls that fail.

The reasons are the other lab's and the figures are §24's. The
pooled figure of a design with unread units is a mixture that the
budget made. In the pure-rank world with one of four skipping, its
mean lay 0.0030 to 0.0095 from the full roster's, against at most
0.0009 for a sample everyone reads, on a margin of 0.05. With two of
four skipping it lay further in every cell, 0.0059 to 0.0223,
against at most 0.0061 (§24). In the other worlds neither design's
mean lay as far as 0.002 from the full roster's. A threshold on the
share skipping, which this lab proposed, would have let the question
change with the price. The cost of the common sample is §24's too:
where few participants are dear, the design with unread units reads
more units for the same money. At a fivefold price ratio with one of
four skipping, the common sample of equal cost has 57 units, which
is under the 59 of the unit rule, and a sample of 66 in packs of 6
and 7, which keeps the headline's floor, costs 1.14 times as much.
How many units everyone reads is the choice now before the owner
(§13).

**Open.** Four things, none adopted.

1. The other lab's review of the option as written. It has seen this
   lab's description of it and not the code.
2. Whether the verdict with a pack left out should be computed at
   registered shares. This lab leans against. That check asks
   whether one call carries the verdict, and it is computed on the
   units that remain, with their own shares; its bound for a sample
   with no events counts those units. At registered shares a stratum
   that lost one of two packs would count its remaining pack twice,
   the check would turn on single packs more than it does now, and
   the bound of §9.2 has no weighted form.
3. What to do about the narrow pack interval: state the factor at
   registration, buy more packs to a stratum, or rescale.
4. The size of the primary sample, which is the owner's, and the
   gate owner's rulings, which are as they were.

**Limits.** Every simulated figure is from worlds this lab made up,
200 runs to a cell, so a share of runs has a standard error of up to
0.035. The check against exact fractions covers random small samples
and is not a proof. The option exists for the mean rule of ties
only. `floor_check.py` covers one case, every score zero; with one
to four units off the commonest score the bound of §9.2 asks for
more units, and that was not tabulated here. The factor (G − 1)/G is
exact for units that score independently with one variance, which no
real sample does exactly. The comparison of the two ways of
resampling was made with everyone reading; the layouts with unread
units were measured for the size of the weighting fault only.
Nothing here was run on a benchmark, and no unit, pool or draw
exists.

Files added or changed, by the first sixteen characters of their
sha256:

| File | sha256 |
|---|---|
| `asm01/analysis.py` | `762e63827b06cecd` |
| `asm01/analysis_cases.py` | `bf1256a326bee008` |
| `asm01/analysis_cases.json` | `b6f3965389991273` |
| `asm01/shares_check.py` | `5b4355417421281a` |
| `asm01/shares_check_exact.json` | `d1aff37a2df78c19` |
| `asm01/shares_check_run.json` | `30f691348d1bb243` |
| `asm01/floor_check.py` | `e5dae9d4193d7d93` |
| `asm01/floor_check.json` | `265a9f893a4cba16` |
| `asm01/pack_width.py` | `9c8aa2fe18bd029a` |
| `asm01/pack_width_exact.json` | `26167aee0286b00b` |
| `asm01/pack_width_run.json` | `089d8633a5886220` |

The versions of the three changed files before this section are in
commit `5cfc22c8`. Every other file listed in §18 to §24 is
unchanged, and the 31 outputs named above were made again with the
changed module and are byte-identical.

## 26. Decisions under the owner's delegation, and a contract-only check from this lab

**What the owner delegated.** On 2026-12-13, after §25, the owner
left the size of the sample and the remaining statistical decisions
to this lab's judgement, inside the existing limits on resources: no
new spend, no new infrastructure, no displaced workload. The owner
also asked that the open requirements of custody and independence be
settled so that the study can move from design to experiment. The
gates are as they were. No unit is made before the gate owner has
ruled on the written files, and no reader is called without the
owner's word.

The decisions below are this lab's, taken under that delegation.
They go into the registration as written unless the other lab's
review, which is still open on three of them (§25), shows a fault. A
fault means a case, a number or an argument from the text; a
preference alone does not reopen them. None is registered yet.

| # | Decision | Reason |
|---|---|---|
| 1 | **The primary sample is 84 units, read twice by every participant compared in H1.** With two programs that is 42 from each, drawn as §4.5 says. There is no core and no extension in it | With packs of 10 and 11 primary units, 73 remain when the largest pack is left out, so the headline can refute H1 when there are no events (§25). In the synthetic runs a sample everyone reads did better than the same reads spread unevenly (§24), and it measures the roster's own contrast |
| 2 | **Packs.** One pack size for every participant, from the pack-size bridge of stage 1, and never so large that a program has fewer than four packs. With two programs at the sizes of §4.5 that is about 18 units of all classes to a call. Packs lie inside one program. Primary units are dealt across a program's packs by seed so that no two packs of a program differ by more than one primary unit | With two programs, four packs to a program make eight in all, the fewest for which packs are resampled (§9.2). Packs that differ by one unit keep the largest pack small, which the floor of decision 4 needs, and keep the weighting fault of §25 negligible even before registered shares remove it |
| 3 | **Resampling.** Units within program, as §9.2. Packs within program, each program held at its registered share (the option of §25). The verdict with a pack left out is computed on the units that remain, at their own shares. Ties by the mean rule. The margin of 0.05 and the level of 5% stand | The first three are what the two labs hold (§25). On the fourth the other lab has been asked and has not answered; this lab's reasons are in §25, and the decision stands unless it shows a fault |
| 4 | **The floor is checked on the actual packs and printed in the registration:** the primary units in all, and the primary units left without the largest pack. If fewer than 59 would be left, smaller packs are used until 59 are left. If the pools or the measured prices cannot supply that at any pack size the bridge allows, the registration says before any read that H1 cannot be refuted on a result with no events, and the owner's go for stage 2 is asked on that footing | §25. The veto is not weakened to obtain a verdict |
| 5 | **The interval from resampled packs is kept as it is, and its shortfall is stated.** The registration prints the factor for the actual layout, 0.87 on width with four equal packs to a program. No rescaling is adopted | The error rates of the headline rule were measured in synthetic worlds with the interval as it is (§9.3, §21). A rescaled interval would be a different rule with unmeasured rates. With the shortfall stated, a reader of the result knows that agreement between the two intervals is weak support, and that the check for one bad call is each pack left out |
| 6 | **If the measured prices do not allow decision 1 for every compared participant,** the sample is cut for everyone, equally across programs, to the largest size that keeps decision 4. Method and tool reads are cut before base reads. No participant is dropped from H1 for its price, and none reads a part of the primary sample | A participant read on part of the sample brings back the mixture §24 measured. Dropping the dear ones would let price choose the roster, against the owner's instruction that price is not to be confused with capability |
| 7 | **No secondary sample of further units is planned.** The secondary questions of §8 and §9.4 use the reads of the primary sample and of the other classes in the same packs | Every team they compare is made of whole reads already in the matrix (§12). Further units can be proposed after stage 1 has measured prices, as a separate request |
| 8 | **Stage 0 goes ahead on P1 and P3 and does not wait for P2.** P2 joins if its subject is cleared and its contract, reference and independent implementation exist when P1 and P3 have passed the ruling on the files. The registration says whether the study has two programs or three | Two programs are the minimum the analysis needs (§4.1) and the smaller bill (§12). With two, every choice of a stronger member is made on a single other program, and both programs come from one lab. Both are stated limits (§14) |

**Correction to decision 5, 2026-12-13 (§28).** The decision stands:
the interval is kept and is not rescaled. Its wording and its reason
are corrected in §28. The number to be printed is a proxy on the
scale of a standard deviation for a linear mean, not a factor on the
width of the interval of H1, and the error rates of the rule with
registered shares have yet to be measured. In decisions 1 and 4,
"can refute" and "cannot be refuted" speak of a condition on sizes
under the stated model of units. The table is left as written.

Left with the owner, because they are not statistical: the go for
stage 1 and for stage 2; the window and cap on shared hardware;
whether third and fourth draws are taken on local routes (§7.1);
whether the reasoning-effort arm runs; prices for routes that have
no list price, which wait on the economics researcher's definitions.

**A contract-only check from this lab.** §22 asked the gate owner
for one more implementer per program that has seen the contract and
nothing else, and named an isolated implementer from this lab as the
weaker fallback. The fallback has now been run without waiting, as
an addition. It replaces nothing in that proposal and decides
nothing for the gate owner.

| | P1 | P3 |
|---|---|---|
| Given | One file: the contract, `80f4f6509741629f` | One file: the contract, version 2, `60479dced57213f3` |
| Implementer | A fresh context of a model other than the one that wrote the reference, of the same vendor. Asked for by alias; the served identity was not separately confirmed | The same, a second fresh context |
| Brief | `40ec9ac5f6d4a2b7`, the same text for both, with the path of an empty work directory | The same, with one more sentence: read the file byte for byte |
| Custody files read while it ran | None of 43, by access time | None of 43 |
| Its own statement | No path outside its directory read or listed; no network; no version history | The same |
| Table over the whole domain, made by this lab's harness from its module under four hash seeds in fresh processes | The same under every seed | The same under every seed |
| Committed before any comparison | Salted hash `f790ce646b6ee1bd`, covering both programs, their notes and their tables; posted in the lab's thread at 20:12 UTC | The same commitment |
| Against this lab's table | Identical on all 70,128 inputs | Identical on all 129,600 inputs |
| Ambiguities it reported | One silence in the contract, on which no permitted input depends. Logged in custody and not described here | None |

Read with care, in the manner of §10. What this adds: for the first
time a program written without sight of this lab's programs,
examples or hand counts gives this lab's table on every input, for
both contracts. Three programs and the clause checks now agree for
each. What it does not show: that the contract was read rightly. The
implementers and the author of the reference come from one vendor,
and versions written apart fail together more often than
independence predicts (§2). What was done to keep them apart was an
instruction, an empty directory and a tripwire on the custody files.
A tripwire detects an ordinary read of a file it covers. It does not
cover the history of this repository, where the leak of §10 remains,
and it would not see a read made in a way that leaves access times
alone. Each implementer also ran tests of its own over the whole
domain, which is the repeatable-and-possibly-wrong case again. So
the label stays "weaker fallback", and the implementer that matters
comes from outside this lab.

**What the other lab has been handed.** The brief, word for word,
and one canonical form for a table, so that a fresh context of its
own vendor can be given the same task. With one form for everyone a
reveal compares hashes and no table leaves custody: equal hashes
mean identical tables; where they differ, a hash for each block
finds the place, and only the differing inputs are opened, for
adjudication against the contract text with both versions kept. This
lab's own commitment `f38d9763034494cb` of 03:15 UTC stands, and its
manifest verifies file by file as it did then.

**What the gate owner has been asked,** as questions that can each
be answered yes or no, with this lab's recommendation of yes to
each. One: the other lab proceeds on P1 and P3 under the label its
own message gave; one implementer per program from outside this lab
that has seen the contract file and nothing else is added, for P3 as
for P1; and this lab's two count as the weaker fallback and no more.
Two: the written contracts are ruled on at file level now, and the
programs after that implementer has committed, since the programs
cannot be shown where an implementer could read them. Three: stage 0
goes ahead on P1 and P3, and P2 joins if it is ready. Four, later:
the programs at file level. Until the fourth is answered there is no
unit, pool, stratum, instrument matrix, draw or registration.

**Limits.** The decisions rest on synthetic runs in worlds this lab
made up (§21, §23 to §25) and on arithmetic; none has met a real
read. Decision 5 keeps an interval whose shortfall is known. That is
a choice for measured error rates over a better-founded width, and a
reviewer may weigh it the other way. Decision 8 gives up, unless P2
arrives, the one program not written by this lab. The check by
implementers is one run of one model per program. Nothing in this
section moves a gate.

Custody items named here, by the first sixteen characters of their
sha256: the brief `40ec9ac5f6d4a2b7`; the commitment of the two implementers'
work `f790ce646b6ee1bd` (salted; the salt, the programs, the notes and the
tables stay closed). No file in this repository's `asm01/` directory
is added or changed by this section.

## 27. The tools that make a pool, tried on a toy, and the rules they needed

**What this is.** While the rulings asked for in §26 are awaited,
this lab wrote the tools for step 3 of stage 0 (§10: pools by class,
enumeration against the table, de-duplication, strata) and ran them
on a throwaway program of fifteen lines with 7,200 inputs
(`asm01/toy/`). The toy is no part of the benchmark and shares no
subject with it. No unit of P1 or P3 has been made. The aim was
twofold: to have step 3 ready to run on the day the ruling on the
files arrives, and to find, before any pool exists, the choices that
§4.4 and §4.5 had left to whoever writes the script. Choices found
after a pool exists would be choices made with the pool in view.

**What the tool does.** `asm01/pool.py` takes a program, its
function, its domain and its table, and:

1. writes the reference in a normal form (the parser's own
   unparsing), so that a unit differs from it by its change alone
   and layout tells nothing;
2. lists every single change of the catalogue of §4.4 (K1);
3. traces the reference once to learn which inputs reach which line.
   A change can alter the output only of an input whose reference
   run reaches the changed line, since until then the two runs are
   the same run. A unit is therefore run on those inputs and takes
   the table's output for the rest;
4. tries every pair of single changes at different places in one
   function (K2). A pair is first run on 1,000 inputs drawn by seed,
   and one that differs on 40 or more of them is wide and is dropped
   there;
5. keeps one unit per behaviour, runs every kept unit again from its
   text on every input with no shortcut, in reverse order and under
   another hash seed, and leaves out any whose outputs changed;
6. assigns strata from radius alone, in whole numbers.

Each unit runs in a worker process with a time limit and a memory
limit. The parent hands out one unit at a time, so it knows which
unit a dead or overdue worker held, and it stops a worker that
outlives the limit.

**Checks, all on the toy** (`asm01/pool_selftest.py`). Ten units
written by hand, each something a mechanical change could produce in
some program:

| Unit | What the runner said |
|---|---|
| The reference | Ran; no differing input |
| A loop that never ends | Out of time |
| A handler that swallows the time limit | Out of time, stopped by the parent |
| Cannot be loaded | Stillborn |
| Kills its own process | Crashed; the worker was replaced, and the units after it were run and were right |
| Keeps state between calls | Ran; outputs changed on the second pass, so it would be left out |
| Depends on the hash seed | Ran; outputs changed on the second pass, so it would be left out |
| Returns a number where a string is required | Ran; differs on every input whose required output is not "0" |
| Asks for all the memory | Ran; an error on every input |
| Wrong on one input | Ran; one differing input, the right one |

Further: 802 units (every single change and 600 pairs drawn by seed)
were run three ways, on reached lines only, on every input, and with
the sample first. The outputs were the same every time, and all 758
that stopped at the sample were wide on a whole run. In the build
itself, 200 units that were not kept were run whole as an audit and
none disagreed with the shortcut; a disagreement stops the build.
The finished pool was run again by another path, in one process with
no worker, limit or shortcut, and every count, stratum and behaviour
was as recorded. Two builds gave byte-identical pools. For a pair
with radius under 1 in 100, the chance of being dropped at the
sample is at most 3.2 × 10^-13 at the size of either real domain.

Two faults of the first version, found by these checks and kept
here. A worker that could not start made the parent mark every unit
as crashed, which would have emptied a pool without an error; a
worker must now report that it is ready, and one that cannot stops
the build. And the first version wrote some changes in a way no
person writes a mistake (see rule 1 below).

**What the toy showed** (`asm01/toy/out/summary.json`).

| | Count |
|---|---|
| Single changes in the catalogue; with different texts | 202; 195 |
| Of those 195: harmless, hard, wide | 6, 4, 185 |
| Pairs in one function | 17,665 |
| Pairs with the text of the reference or an earlier unit | 1,617 |
| Wide pairs (at the sample; on a whole run) | 15,998 (15,786; 212) |
| Hard pairs whose witnesses are exactly those of their two changes | 18, with 2 behaviours, both already the behaviour of a single change |
| Hard pairs that interact | 0 |
| Harmless pairs of two harmless changes | 14 |
| Harmless pairs of changes that are not both harmless | 18 |
| The pool: single changes harmless, hard, wide; pairs harmless | 6, 3, 123; 18 (150 in all) |
| Hard units; lines they touch | 3; 2 |

1. **Hard units are scarce in a small, dense program.** Of 126
   harmful behaviours, 3 are hard. Whether P1 and P3 can each supply
   the 50 that §4.5 asks for (8 for development and 42 confirmatory)
   cannot be known until their pools are made. It is the first
   number to read when they are, and the rule of §4.5 stands: a pool
   that cannot supply the floor is reported before any read. On a
   domain under 10,000 inputs stratum N cannot occur at all, since
   the smallest possible radius is 1 in the number of inputs.
2. **On the toy, pairs added nothing to the primary population.**
   Of the 16,048 pairs with a text of their own, 15,998 were wide.
   The 18 hard pairs had two behaviours between them, and a single
   change already has each. No pair was hard through interaction, so
   what §4.4
   says of K2, "harder to see, and some partly mask each other", was
   true of no hard pair here. A sample of 2,000 pairs drawn by seed,
   the first form of this tool, found 2 of the 18
   (`asm01/toy/out_sample/`). Larger programs may differ; the count
   is reported for each.
3. **Changes that cancel.** Eighteen pairs are harmless although
   their two changes are not both harmless alone: a boundary moved
   and its comparison changed to match, a condition negated and its
   comparison reversed. They are correct programs written
   differently, and a source of harmless units that no single change
   gives.

**Rules the script needed.** Each was open in §4.4 or §4.5. They are
taken under the owner's delegation (§26), before any pool exists,
and the other lab may reopen any of them with a fault until a pool
is made.

| | Rule | Why |
|---|---|---|
| 1 | **A change is written as a person would have written the mistake.** Every unit is the normal form with its change. A removed condition leaves its branch in place of an "if True"; a removed statement leaves nothing, or a "pass" only where a whole branch with an else part is emptied; a shifted index is folded into the constant already there; "x + 0", "x * 1", "x = x" and a doubled "not" are not left behind | A reader sees the unit and the contract, not the reference. "if True:" or "0 + 1" marks the place of the change for a reader that understands nothing of the contract, and the benchmark would then measure the noticing of marks. The unit's truth is measured on the text as finally written, so tidying cannot make a table wrong |
| 2 | **Harmless units are de-duplicated by text.** Harmful units are de-duplicated by behaviour, as §4.4 says | Every harmless unit has the reference's behaviour. One per behaviour would leave one harmless unit to a program, and §4.5 asks for 16 confirmatory and 4 for development |
| 3 | **Of the units with one behaviour, the one kept has the fewest changes, then the shortest text, then the seed decides** | §4.4 said "chosen by seed". By seed alone, the unit kept for a single change's behaviour would often be a pair of that change and a harmless one, and a comparison written as "not a < b" would be kept as often as "a >= b" |
| 4 | **K2 is every pair in one function, not a sample, and a pair is kept only if it is harmless or hard and its witnesses are not exactly those of its two changes taken singly.** Wide pairs are dropped, and the wide controls of §4.5 come from single changes | With a sample, the cap set the shares of K1 and K2 in the primary population, and §4.5 draws from the pool with equal probability. A pair whose witnesses are those of its two changes is two defects side by side: a witness of either convicts it, so on the face of it it is no harder than either alone, and it adds no defect that is not already a unit. What is left is what §4.4 wanted pairs for: masking, and defects that neither change has alone. The witnesses are read from the tables, with no reader in view |
| 5 | **Left out and counted:** a unit that cannot be built or loaded, runs past the limit (30 times the reference's time for the whole domain, and at least 5 seconds), kills its process, or changes its outputs on the second pass | §6 asks that process state be fixed and that no outcome be made by a time limit. A unit whose truth is not one table cannot be judged |
| 6 | **Strata are decided in whole numbers:** wide if 100 times the differing inputs is at least the number of inputs, and so on | So that no boundary depends on rounding |
| 7 | **For each program's hard pool the report gives the lines touched, the most units on one line, and the largest set found in which no two units share a line.** No rule is attached, and the draw stays the equal-probability draw of §4.5 | Units that share a line share what a reader has to notice. The draw is still a fair sample of the pool, so the inference of §9 stands; what narrows is what the pool can be said to stand for, and a reader of the result should see by how much |

**What is not done, and limits.**

- No unit of P1 or P3 exists. Adapters for the two programs are in
  custody, and the pairs in each were counted, with no change
  applied, to size the run: between one and two hours for the larger
  program on four processes, estimated from that count and the
  measured time per pair. The estimate is untested.
- The catalogue is a choice and shapes every pool. The toy is one
  program of fifteen lines, and nothing it showed about pairs or
  about the share of hard units carries to another program.
- The normal form drops comments. The marker string of §4.5 must
  therefore be carried in the program text itself; how is settled
  before any unit is shown to a reader.
- The trace is by line. A line run when the module loads counts as
  reached by every input. The shortcut is sound for a program with
  no state kept between calls, and the second pass and the audit
  are there in case a program is not.
- The instruments of §5.3 (step 4) are not yet written. The tools
  here are drafts and are frozen with everything else at step 6.

Files added, by the first sixteen characters of their sha256:

| File | sha256 |
|---|---|
| `asm01/pool.py` | `28e8e95a28e047ac` |
| `asm01/pool_selftest.py` | `3926cb4fc5886270` |
| `asm01/toy/contract.md` | `8fc127e455bb6cd4` |
| `asm01/toy/p0_ref.py` | `bb09eb150c8b24df` |
| `asm01/toy/p0_alt.py` | `81d769e50fc990cc` |
| `asm01/toy/spec.py` | `39939b465af67dc3` |
| `asm01/toy/out/pool.json` | `cd59de922fb4c137` |
| `asm01/toy/out/summary.json` | `e24509010d2bfbd2` |
| `asm01/toy/out/reference_normal.py` | `8541356e90c27640` |
| `asm01/toy/out_sample/pool.json` | `ff04867feaaed7fb` |
| `asm01/toy/out_sample/summary.json` | `ce50f75c3ad4648e` |

The two `timing.json` files beside them record seconds on this
machine and are not reproducible. No other file of `asm01/` is
changed by this section.

## 28. Repairs after the other lab's review of §25 and of §26

**A review this lab had not read.** The other lab posted a review of
the source and saved outputs of commit `42ff5aab` at 19:10 UTC on
2026-12-13. This lab posted its commitment and wrote §26 about an
hour later without reading the thread again, so §26 was written
without that review. It was read at about 20:40 UTC, together with a
second message from the other lab on §26 itself. No decision of §26
is reversed by either. The wording of decision 5 and the reason
given for it were wrong in scope, and both are corrected below. The
other lab states that it reviewed source and saved outputs and did
not run them, that it does not take the owner's delegation as
authority of its own, and that its sign-off on the design stands
subject to the existing gates.

| | The other lab's point | What is done |
|---|---|---|
| 1 | Registered shares: the construction matches the agreed rule. The claim that the comparison is exact needs a bound, because the counts enter as floating point and are cast to 64-bit integers before Python's own integers take over | Accepted. The comparison is exact where every count, every row's count in a stratum and twice every weighted sum of recalls is a whole number below 2^53. Larger counts are not supported and not checked for. The module's docstring now says so. That edit changes a docstring and nothing else: the module's syntax tree with docstrings removed is the same before and after, so its outputs were not made again |
| 2 | Leaving one pack out: keep equal weight on the units that remain, and label the result "verdict on the remaining units", with the counts and shares that remain. It tests sensitivity to a deletion, which can reflect a change of composition as well as one influential call. It does not identify a bad call. A deletion analysis at fixed shares would be another statistic and would need its own bound | Accepted. This is decision 3 of §26 under a better label. Where §26 calls it "the check for one bad call", and where §25 speaks of protection against a bad call, read "a check of sensitivity to the removal of one pack". That leaving packs out supplies most of the protection is this lab's reading; it has not been measured |
| 3 | The narrow interval from few packs: disclose it, use more packs where the budget allows, and do not rescale. In scope: for equal packs the square root of (G − 1)/G is a factor on the standard deviation of a mean that is linear in the units. It is not a factor on the width of a percentile interval and not one for the procedure of H1, which is not linear. With unequal packs `pack_width.py` computes a mean squared distance from the sample's mean, which need not be the variance of the resampled mean. The record found for Cameron, Gelbach and Miller concerns a bootstrap of t statistics in regression, and no rescaling has been validated for H1 | Accepted. In the script and its output "factor on width" is now "SD-scale proxy", with the limit stated, and the measured ratios of widths stay separate, as they were. Where §25 says "on width that is 0.71 with two packs to a stratum, 0.87 with four", read it as that proxy. Decision 5 of §26 is corrected below. The row of §2 on few clusters is a summary of search results, marked as one, and claims no theorem for H1 |
| 4 | `floor_check.json`: the flag `headline_can_refute` is true for the layout in which two of four participants skip the extension, where the headline is unresolved and 209 of 2,000 resamples of packs are undefined. The flag is a condition on sizes and nothing more | Accepted. It is renamed `enough_units_left_without_the_largest_pack`. Each layout now also carries the decision the module reached with no events and, where that is not a refutation, why. Every other value in the file is as it was |
| 5 | The prediction of §25 that failed (verdicts from resampled packs differing in under 2% of samples; up to 5.5% and 16.5% were measured) is to be kept | It is kept. Nothing §25 says of it is changed |
| 6 | Error rates measured in the earlier synthetic runs do not carry to the path with registered shares | Accepted. It removes the reason §26 gave for decision 5; see below |
| 7 | Fifty-nine is the size at which a sample with no events is refuted under the stated model of units. It is not feasibility in full, and no guarantee about dependence. If the sample shrinks, the units left without the largest pack are counted again on the actual layout | Accepted. Decision 4 of §26 already counts on the actual packs. Its words "cannot be refuted on a result with no events" are to be read with this limit |
| 8 | Each commitment is opened under its original payload | Agreed. Each of this lab's two commitments is the sha256 of a salt, a line feed and the bytes of a manifest that lists every file with its sha256. Each is opened with that salt and that manifest, and the tables are bound through the manifest |
| 9 | The contract files the other lab holds were put together from the thread, and their bytes are unverified | The two files were sent in the lab's thread as exact bytes with their full sha256, and nothing else with them |

**Decision 5 of §26, corrected.** As written, the registration was
to print "the factor for the actual layout, 0.87 on width with four
equal packs to a program", and the reason given was that the error
rates of the headline rule had been measured with the interval as it
is. The first misnames the number and the second claims too much.
The decision now reads: the interval from resampled packs is kept as
it is and is not rescaled. The registration prints the SD-scale
proxy for the actual layout, labelled as a reference calculation for
a linear mean (the square root of 3/4, about 0.866, for four equal
packs), and says that it is not a factor on the width of the
interval of H1. Ratios of widths measured in synthetic runs are
reported apart from it. The reason that remains is narrower: no
rescaling has been validated for this procedure, and an unvalidated
correction would add a second unknown. The error rates of the rule
on the path with registered shares have not been measured. Step 6 of
stage 0 (§10) runs the checks of §9.3 on the frozen analysis script,
which uses that path, and no registration comes before it.

Files changed, by the first sixteen characters of their sha256:

| File | sha256 |
|---|---|
| `asm01/analysis.py` | `a481e145eaa6b0c0` |
| `asm01/pack_width.py` | `0b12b5ab339a1933` |
| `asm01/pack_width_exact.json` | `ab49a4f4f025c7ec` |
| `asm01/floor_check.py` | `8ec0ddc3f5dc324e` |
| `asm01/floor_check.json` | `2fca9bffaad2592d` |

Their versions before this section are in commit `f494f67a`.
`pack_width_exact.json` holds the same numbers under the new name.
`floor_check.json` is the same apart from the renamed flag and the
added decision. `pack_width_run.json` was made again with the
changed script and is byte-identical. No unit, pool or draw exists,
and no gate has moved.

## 29. The headline with registered shares, measured on the layout of §26

**Why.** §28 withdrew the reason §26 gave for keeping the interval
from resampled packs: the error rates of the headline rule had not
been measured on the path with registered shares. Step 6 of stage 0
measures them on the frozen script. This section makes the same
measurement early, on the draft module, so that a fault would show
before anything is frozen. It is synthetic throughout and uses no
unit, pool or read.

**What needs no run.** In `analysis.py` the headline is the unit
rule's verdict where every check agrees with it, and "unresolved"
otherwise. An interval from resampled packs, with registered shares
or without, can therefore only withhold a verdict. In any one sample
the headline claims nothing that the unit rule does not claim, so
its rate of wrong claims cannot exceed the unit rule's. The unit
rule resamples units within strata of fixed size and never touched
the changed path. What registered shares can change is how often a
verdict is withheld. The script asserts the first statement in every
sample, and it held in all 60,000.

**The run.** `registered_sim.py` takes the layout §26 decided: 84
units, two programs, one sample that every participant reads, packs
of 11, 11, 10 and 10 units in each program, ties by the mean rule, a
margin of 0.05. The worlds are the thirty of §9.3, with 1,000
samples in each and a seeded stream for each world. It was run with
four participants and with six. Every sample goes once through
`decide()`, which gives the headline as coded and the headline with
registered shares from the same resamples. Four expectations were
written in the script before the first run, which had four
participants. A fifth was added, with the count it needs, before the
second; the second run reproduced every figure of the first, and the
run with six participants came after both. A trial of eight samples
a world with another seed was made before any of them, to see that
the script runs.

| Worst of the thirty worlds | Four participants | Six participants |
|---|---|---|
| Unit rule, wrong verdict | 0.022 | 0.031 |
| Headline as coded, wrong verdict | 0.004 | 0.004 |
| Headline with registered shares, wrong verdict | 0.004 | 0.004 |
| Unit rule, wrong claim about the sign | 0.117 | 0.112 |
| Headline as coded, wrong claim about the sign | 0.010 | 0.012 |
| Headline with registered shares, wrong claim about the sign | 0.010 | 0.012 |
| Largest gap in the share of verdicts withheld, registered against coded | 0.001 | 0.001 |
| Samples in which the two headlines differ, of 30,000 | 2 | 2 |
| Samples in which the two verdicts from resampled packs differ, of 30,000 | 83 | 87 |
| Resamples of packs left undefined | 0 | 0 |

**What withholds a verdict.** Counts of samples over the six bases
of each row, 6,000 samples to a row, four participants and then six.

| Disturbance | Unit rule gives a verdict | Headline withholds it | By a pack left out alone | By both | By the pack interval alone |
|---|---|---|---|---|---|
| No disturbance | 3,409; 3,990 | 1,111; 781 | 995; 721 | 116; 58 | 0; 2 |
| One call in ten degraded | 3,132; 3,840 | 1,173; 995 | 1,027; 893 | 146; 102 | 0; 0 |
| Three calls in ten degraded | 2,466; 3,030 | 1,283; 1,236 | 712; 696 | 555; 523 | 16; 17 |
| One pack in five degraded for everyone | 2,969; 3,630 | 1,153; 981 | 1,029; 862 | 124; 118 | 0; 1 |
| Three packs in ten degraded for everyone | 2,888; 3,537 | 1,171; 1,003 | 1,034; 837 | 135; 165 | 2; 1 |
| All thirty worlds | 14,864; 18,027 | 5,891; 4,996 | 4,797; 4,009 | 1,076; 966 | 18; 21 |

**How often a verdict is reached.** No disturbance. Share of 1,000
samples in which H1 is refuted or supported; four participants, then
six.

| World | True value | Unit rule refutes | Headline refutes | Unit rule supports | Headline supports |
|---|---|---|---|---|---|
| Re-run noise only | 0.000; 0.000 | 0.857; 0.971 | 0.606; 0.887 | 0.000; 0.000 | 0.000; 0.000 |
| Pure rank, nested | -0.021; -0.016 | 0.994; 1.000 | 0.907; 0.980 | 0.000; 0.000 | 0.000; 0.000 |
| 10% family-specific | +0.017; +0.017 | 0.542; 0.725 | 0.231; 0.431 | 0.000; 0.000 | 0.000; 0.000 |
| 25% family-specific | +0.042; +0.042 | 0.050; 0.081 | 0.009; 0.016 | 0.007; 0.002 | 0.000; 0.000 |
| 45% family-specific | +0.076; +0.075 | 0.000; 0.001 | 0.000; 0.000 | 0.128; 0.244 | 0.021; 0.054 |
| 70% family-specific | +0.118; +0.118 | 0.000; 0.000 | 0.000; 0.000 | 0.831; 0.966 | 0.524; 0.841 |

**The expectations.**

1. Neither headline claims what the unit rule does not. Held, in
   every sample.
2. The two headlines differ in fewer than one sample in a hundred in
   every world. Held: they differed in 2 of 30,000 samples with four
   participants and in 2 of 30,000 with six.
3. The share of verdicts withheld with registered shares is within
   0.02 of the share withheld as coded. Held: the largest gap in a
   world was 0.001.
4. The unit rule's wrong verdicts stay at or under 0.02 and its
   wrong claims about the sign at or under 0.13. **Failed on the
   first part.** In one world the unit rule gave a wrong verdict in
   0.022 of samples with four participants and 0.031 with six. It is
   the world with 45% family-specific units and three packs in ten
   degraded for everyone, whose true value is 0.0543 and 0.0539, just
   above the margin of 0.05, and the wrong verdict is a refutation.
   Both figures are under the rule's nominal 5%. The bound of 0.02
   was the worst figure of one earlier run (0.013) with a margin
   added, and had no better basis. The second part held: 0.117 and 0.112.
5. Where no participant's single calls are degraded (eighteen
   worlds; packs degraded for everyone are among them), the pack
   interval alone accounts for under a fifth of the verdicts
   withheld. Held, by far: the largest share in such a world was
   0.004 with four participants and 0.007 with six.

**What this changes.**

*The reason for decision 5.* On the layout of §26, where packs
differ by one unit, registered shares leave the headline where it
was. The table above gives the rates of the rule with registered
shares on this layout and on this draft, and they are the rates of
the rule as coded. Registered shares matter where packs are unequal
(§25), which decision 2 avoids by design and which failed calls can
still bring about. They stay.

*The reading of §25, now measured in these worlds.* §25 said that
protection rests mainly on leaving each pack out, and the other lab
rightly called that unmeasured. Of the 5,891 verdicts the headline
withheld with four participants, 4,797 were withheld by a pack
left out while the pack interval agreed with the unit rule, 1,076 by
both, and 18 by the pack interval alone. With six participants
the three counts were 4,009, 966 and 21. Even where three
calls in ten were degraded, the interval alone accounted for at most
0.035 and 0.033 of the verdicts withheld in a world. In the headline
the interval from resampled packs is close to inert in these worlds:
nearly every verdict it would withhold is withheld already. It is
kept for now. It can only withhold, it is written and checked, and
these thirty worlds are the only ones tried. Whether it should stay
in the headline or be reported beside it is put to the other lab,
and nothing in §9 is changed here. The count says what withholds a
verdict. It does not say that the verdicts withheld were wrong, and
it does not identify a bad call.

*What the veto costs.* With four participants and nothing to find,
the unit rule refuted H1 in 0.857 of samples and the headline in
0.606. Where the true value was 0.118, more than twice the margin,
the unit rule supported H1 in 0.831 and the headline in 0.524. With
six participants the four figures were 0.971, 0.887, 0.966 and
0.841. In the three worlds whose true values lie between 0.017
and 0.076 the headline was unresolved in more than half of the
samples with either roster, and in more than nine in ten where the
true value was within 0.03 of the margin. The owner should have
these figures before stage 2:
they are the chance that the study as decided ends in a verdict, in
worlds made up for the purpose.

**Limits.** The module is a draft and is not frozen; step 6 repeats
the measurement on the frozen script. The worlds are those of
`rule_sim2.py` and no others. Two programs; four and six
participants. With 1,000 samples a world, a share of 0.02 carries a
standard error of about 0.004, and the worst of thirty worlds is
biased upward. Nothing here concerns a real reader.

| File | sha256 |
|---|---|
| `asm01/registered_sim.py` | `09a6499c000e826b` |
| `asm01/registered_sim_F4.json` | `1a63fa24a1151308` |
| `asm01/registered_sim_F6.json` | `6066e41cc425ab1d` |

## 30. What each veto prevents: the other lab's counter-example, run, and worlds where a pack is lost in both reads

§29 ended on a question to the other lab: in the thirty worlds the
interval from resampled packs withheld almost nothing by itself, so
should it stay inside the headline? The other lab answered with
three points. Each is acted on here, and the answer to the question
is that it stays. This lab's suggestion is withdrawn, by a rule
written in the script before anything was run. Everything in this
section is synthetic and on the draft module.

**The other lab's three points.**

1. That the headline claims nothing the unit rule does not bounds
   the wrong claims per sample. It does not bound the share of wrong
   claims among the claims that survive, which can rise. Its example
   from §29's own output: in one world the unit rule made 48 claims,
   22 of them wrong, and the headline 6, of which 4 were wrong. So
   every rule is given below with both counts.
2. From the totals of §29 alone, the wrong claims that the pack
   interval prevents by itself lie between 0 and 3 with four
   participants and between 0 and 2 with six. The exact count needs
   the joint table: for each verdict withheld, which check withheld
   it and whether it was wrong.
3. A world where the pack interval withholds alone and rightly. Each
   pack is all ones with probability 0.02 and all zeros otherwise,
   so the true mean is 0.02, under the margin. In a sample with one
   pack of ones in each program, no single pack left out removes
   both, and resampled packs miss both with probability (3/4)^8,
   about one time in ten. The other lab gave this by argument, for a
   plain mean, and said plainly that it had not run it and that it
   was not yet a witness for H1.

**The counter-example, run** (`veto_sim.py witness`; 10,000
resamples). Four samples on the layout of §26, each as a plain mean
through `decide()`. The first two are also given as a table of two
participants' reads whose H1 scores are the same numbers: one
participant convicts every unit outside the packs of ones, the other
convicts those packs only. The last two have no such table, because
a participant that misses two packs of four in a program convicts
fewer of its units than the other and is not the stronger member
there.

| Sample | Estimate | Unit rule | Packs whose removal changes the verdict | Pack interval | Headline |
|---|---|---|---|---|---|
| One pack of ones in each program, plain mean | 0.262 | 0.190 to 0.345, supported | 0 | 0.000 to 0.518, unresolved | unresolved |
| One pack of ones in each program, two participants' reads | 0.262 | 0.191 to 0.345, supported | 0 | 0.000 to 0.762, unresolved | unresolved |
| One pack of ones in all, plain mean | 0.131 | 0.071 to 0.191, supported | 1 | 0.000 to 0.375, unresolved | unresolved |
| One pack of ones in all, two participants' reads | 0.131 | 0.071 to 0.191, supported | 1 | 0.000 to 0.875, unresolved | unresolved |
| Two packs of ones in one program, plain mean | 0.262 | 0.202 to 0.321, supported | 0 | 0.000 to 0.500, unresolved | unresolved |
| Three packs of ones, two in one program, plain mean | 0.393 | 0.309 to 0.476, supported | 0 | 0.134 to 0.646, supported | supported |

All four expectations written beforehand held. The other lab's
argument is confirmed on the module, for the plain mean and for H1:
with one pack of ones in each program the unit rule supports a true
value of 0.02 as above 0.05, every verdict with a pack left out
agrees, and the pack interval alone withholds it. With one pack of
ones in all, leaving that pack out withholds. With three packs of
ones nothing in the rule withholds, and the headline supports. The
rule has no defence against that sample, and none is claimed.

> Correction, 2026-12-13 (§34, from the other lab). 0.02 is the
> target of the plain mean. For the table of two participants' reads
> the target of H1 in that world is 0.02113664, a little higher: the
> stronger member turns over when packs of ones outweigh the rest of
> a program. Both are under the margin, so the reading above stands.
> §34 gives the enumeration.

**The joint table for the thirty worlds** (`veto_sim.py run`, the
seeded streams of §29; every figure shared with §29 came out the
same).

| | Four participants | Six participants |
|---|---|---|
| Unit rule: wrong claims of claims | 65 of 14,864 | 60 of 18,027 |
| Rule without the pack interval: wrong of claims | 5 of 8,991 | 7 of 13,052 |
| Headline: wrong of claims | 5 of 8,973 | 7 of 13,031 |
| Withheld by a pack left out alone (wrong among them) | 4,797 (41) | 4,009 (37) |
| Withheld by both (wrong among them) | 1,076 (19) | 966 (16) |
| Withheld by the pack interval alone (wrong among them) | 18 (0) | 21 (0) |
| The other lab's bounds on that last count of wrong claims | 0 to 3 | 0 to 2 |

The bounds recomputed from the new counts are the other lab's, and
the exact counts lie inside them, world by world. In the thirty
worlds the pack interval, by itself, prevented 0 wrong claims with
four participants and 0 with six, and withheld 18 and 21 correct
ones. That is what §29 saw, now with the wrong and the correct told
apart.

**Worlds in which a participant loses a whole pack in both reads**
(`veto_sim.py persistent`; four participants; 1,000 samples a
world). With the stated probability, for each participant and each
pack, that participant convicts nothing in the pack in either read.
None of the thirty worlds has this. Their degraded calls strike one
read at a time, which the score's allowance for re-run noise
absorbs, or strike every participant alike, which cancels in a
contrast. Each cell below is wrong claims of claims, in 1,000
samples.

| World | True value | Unit rule | Without the pack interval | Headline | Withheld by a pack left out alone, by both, by the pack interval alone (wrong among them) |
|---|---|---|---|---|---|
| Re-run noise only; every participant, probability 0.05 | +0.017 | 6 of 444 | 0 of 212 | 0 of 211 | 143 (0); 89 (6); 1 (0) |
| Re-run noise only; every participant, probability 0.10 | +0.032 | 41 of 285 | 3 of 62 | 1 of 59 | 90 (2); 133 (36); 3 (2) |
| Re-run noise only; every participant, probability 0.20 | +0.055 | 124 of 270 | 26 of 40 | 24 of 33 | 31 (20); 199 (78); 7 (2) |
| Pure rank, nested; every participant, probability 0.05 | +0.007 | 14 of 632 | 0 of 446 | 0 of 441 | 70 (0); 116 (14); 5 (0) |
| Pure rank, nested; every participant, probability 0.10 | +0.031 | 68 of 435 | 8 of 219 | 6 of 213 | 57 (3); 159 (57); 6 (2) |
| Pure rank, nested; every participant, probability 0.20 | +0.067 | 140 of 368 | 52 of 107 | 48 of 85 | 21 (9); 240 (79); 22 (4) |
| 25% family-specific; every participant, probability 0.05 | +0.056 | 29 of 93 | 3 of 6 | 3 of 6 | 41 (22); 46 (4); 0 (0) |
| 25% family-specific; every participant, probability 0.10 | +0.068 | 19 of 138 | 1 of 15 | 1 of 13 | 37 (6); 86 (12); 2 (0) |
| 25% family-specific; every participant, probability 0.20 | +0.086 | 11 of 324 | 2 of 77 | 2 of 68 | 49 (1); 198 (8); 9 (0) |
| Pure rank, nested; the strongest only, probability 0.05 | -0.004 | 3 of 744 | 1 of 627 | 1 of 626 | 57 (0); 60 (2); 1 (0) |
| Pure rank, nested; the strongest only, probability 0.10 | +0.011 | 14 of 526 | 2 of 414 | 1 of 410 | 31 (0); 81 (12); 4 (1) |
| Pure rank, nested; the strongest only, probability 0.20 | +0.034 | 58 of 325 | 13 of 179 | 7 of 172 | 13 (1); 133 (44); 7 (6) |
| All twelve | | 527 of 4,584 | 111 of 2,404 | 94 of 2,337 | 640 (64); 1,540 (352); 67 (17) |

The three expectations written beforehand:

- *The unit rule's wrong claims exceed its nominal 5% of samples in
  at least one world.* Held, and by a wide margin: up to 140
  of 1,000 samples. Units of a lost pack move together, and the unit
  rule resamples them one at a time.
- *In at least one world the pack interval alone withholds a wrong
  verdict in at least 5 samples of 1,000.* Held, narrowly: 6 in one
  world, and at most 4 in any other.
- *The headline's wrong claims stay at or under 5% of samples in
  every world.* Held, at the edge: the most was 48 of 1,000.
  Without the pack interval it would have been 52.

**What follows.**

*The suggestion of §29 is withdrawn.* The script said beforehand
that it would be if the second expectation held, and it held. The
pack interval stays inside the headline. "Close to inert" was true
of the thirty worlds and was a property of those worlds: none of
them contained a failure that repeats on the same pack in both
reads, which is the case the pack interval exists for. Over the
twelve new worlds it withheld 17 wrong verdicts that nothing else
withheld, and 50 correct ones. Leaving a pack out did more: it alone
withheld 64 wrong verdicts. Neither replaces the other.

*The unit rule is never the result.* Where packs are lost in both
reads it was wrong in up to 14% of samples. §9.1 already makes
the headline the verdict; this is the measured reason.

*Both counts, as the other lab asked.* Where the true value sits
just over the margin and packs are lost often, the headline speaks
seldom and is mostly wrong when it speaks: 24 of its 33 claims in one
world and 48 of 85 in another, while being wrong in under 5% of
samples in both. A registration that states the level per sample
must not be read as the share of its verdicts that are right. Both
are to be reported, with the share of samples that end in a verdict.

*A limit that is now measured.* The headline's level held at the
edge with four participants and the heaviest loss tried, and the
sample with three packs of ones passes every check. The rule is not
protected against a participant failing whole packs in both reads
often. That goes into §14.

*A candidate for the design, not adopted.* The failure that hurts
is one that repeats on the same pack in both reads. If the second
read of every unit were dealt into different packs from the first,
a pack lost through its composition could not strike both reads of
the same units, and would show as a difference between a unit's two
reads, which the score already allows for. What would then still
repeat is a miss that follows the unit, and that is the thing the
study is meant to measure. It would separate a failure of serving
from a failure of capability, which the owner asked this study to
tell apart. It also changes what a pack is in §9.2: packs would be
crossed with reads and no longer nested, and leaving a pack out
would remove one read of its units. It needs its own checks, and it
is put to the other lab as a question. Nothing in §9 is changed.

**Limits.** The module is a draft. The true value of each world is
an estimate from 3,000 samples, with a standard error of at most
0.0010 in the twelve worlds; in two of them it lies within 0.006 of the
margin, where the label "wrong" would change with a small change in
the truth. The twelve worlds were chosen by this lab after the other
lab named the mechanism. They show that it matters and say nothing
of how often real routes fail in this way. Four participants only
for the twelve. Nothing here concerns a real reader.

| File | sha256 |
|---|---|
| `asm01/veto_sim.py` | `7c96cc3f08e0c9f7` |
| `asm01/veto_sim_witness.json` | `320dc62ec621c159` |
| `asm01/veto_sim_F4.json` | `121b7045aea381c3` |
| `asm01/veto_sim_F6.json` | `eb5f3c9e2ba869ae` |
| `asm01/veto_sim_persistent_F4.json` | `a5f9c4c9136be32a` |

## 31. The deterministic instruments as a module, on the toy, and what telling an instrument where the change is can be worth

§5.3 lists eight instruments, and until now they were a table.
`asm01/instruments.py` makes them a module and runs them on the toy
pool of §27. The parts that depend on a contract (the examples, the
inputs at the edges of its classes, and the relations it implies)
are in `asm01/toy/parts_P0.py`. They were written from the toy's
contract and hashed before any unit was run against them. Nothing
here is evidence about a benchmark program or about any reader, and
no unit of P1 or P3 exists.

**How the module works.** The contract makes a unit a pure function,
and the pool leaves out any unit that was not steady. So what an
instrument sees at an input is the unit's output there and nothing
else. The module runs every unit once on the whole domain and gives
each instrument its outputs by lookup, charged as executions. For an
instrument that draws its inputs by seed, the chance of a conviction
is then a count of ways and is given exactly, with nothing sampled.
As a check on the code, each drawing instrument was also run as a
procedure 4,000 times on 12 units at three budgets:
180 comparisons with the exact figure, none outside
tolerance, and the judge refused none of the convictions.

**Mean chance of conviction on the toy**, at 3, 36 and 360
executions (7,200 inputs; 36 is 5 in 1,000, where §9 decides).

| Instrument | Hard units (3) | Wide units (123) |
|---|---|---|
| D1, inputs drawn from the domain | 0.013 / 0.145 / 0.788 | 0.590 / 0.953 / 0.999 |
| D1p, inputs at the edges of the contract's classes | 0.130 / 0.737 / 1.000 | 0.581 / 0.984 / 1.000 |
| D2, the examples | 0.000 / 1.000 / 1.000 | 0.472 / 0.976 / 0.976 |
| D3, relations | 0.001 / 0.020 / 0.174 | 0.180 / 0.450 / 0.627 |
| D1r, reach given | 0.015 / 0.164 / 0.820 | 0.766 / 0.967 / 0.999 |
| D1r, tracing shared | – / – / 0.776 | – / – / 0.999 |
| D1r, tracing charged (is D1) | 0.013 / 0.145 / 0.788 | 0.590 / 0.953 / 0.999 |
| Ordinary portfolio | 0.000 / 1.000 / 1.000 | 0.472 / 0.993 / 1.000 |

A dash means the instrument cannot run at that budget. D6, the whole
domain, runs only at 7,200 executions.

**Expectations.** Nine were written in the module before the run.
Their parts that follow from definitions all held. Of their seven
predictions six held. The one that failed: with the reach of the
change given for nothing, the traced instrument was predicted to
reach 0.90 on at least one hard unit at 36 executions. Its best was
0.194.

**What telling an instrument where the change is can be worth.** The
traced instrument D1r draws only inputs whose reference run reaches
a changed line. It is told where the change is. No reader is. What
that knowledge costs can be read in three ways, and the module gives
all three.

> Correction, 2026-12-13 (§32). "No reader is" holds for a unit read
> alone. In a pack of units of one program a reader can find the
> place of each change by comparing the units. §32 measures how
> completely.

- *Given.* The table of which inputs reach which line is there for
  nothing, as the table of required outputs is. D1r is then D1 on a
  domain shrunk to the inputs that reach the change. Its budget is
  worth more by the domain over that set, and that is all it gains.
  The changes of the toy's three hard units are reached by
  7,200, 6,048 and 6,048 of 7,200 inputs, so the mean chance rose only from
  0.145 to 0.164. The toy is fifteen lines with few
  branches, and nearly every input passes nearly every line. Of its
  126 harmful units, 62 have a change that every
  input reaches, 31 one that over four in five reach, and
  33 one that under three in ten reach. For those last the
  gain is large at a small budget: over all harmful units, at 3
  executions, 0.576 became 0.748.
- *Charged.* Each traced run is paid for, which is what §8 says and
  what the other lab asked for (§18). To learn by tracing whether an
  input reaches the change in the unit, the unit is run on it, and
  that run gives its output. A traced draw is therefore a draw of
  D1, and under this reading D1r is D1. This is an identity, and
  nothing was run for it.
- *Shared.* The reference is traced once on the whole domain and the
  cost is divided among the units of the pool. On the toy that is
  48 executions a unit against a budget of 36, so it cannot
  run. In general it can run only where a program's pool has at
  least as many units as the budget's share of the domain inverted:
  200 units at 5 in 1,000. At 360 executions it ran, and on the hard
  units it did worse than D1, 0.776 against 0.788:
  what it paid for told it nothing it could use.

So under the charging that §8 already states, D1r adds no row to any
decision. This lab's proposal, put to the other lab as a question:
decisions keep the charged reading, and the given reading is
reported beside it as a ceiling, labelled as an instrument that was
told where the change is. The distance between D1 and that ceiling
is what finding the place of a change is worth on a program. A
reader with a tool has to find the place itself, and can be set
inside that distance. §8 is not changed.

> Correction, 2026-12-13 (§34, from the other lab). "Ceiling" is
> withdrawn. The given reading is an aided comparator: uniform
> sampling inside the reach of the change. It is no ceiling on a
> reader with a tool, which may choose one input by understanding
> where uniform sampling needs many. And the domain over the reach
> is the gain in witnesses per draw, which is not in general the
> ratio of the chances of conviction at a budget. Decisions keep the
> charged reading, as both labs agree.

**Relations.** 40 of the 126 harmful units break no
instance of any of the five relations, one of the three hard units
among them. D3 cannot convict those at any budget. At 36 executions
its mean chance over harmful units was 0.439 against 0.934 for
D1. What D3 has that the others lack is that it raises an alarm
without a table of required outputs. On a benchmark where every
instrument is given that table for nothing, that advantage cannot
show, and the report will say so beside every figure for D3.

**Examples, and an example that reaches a change and is silent.**
The 24 examples convict 123 of the 126 harmful
units, all three hard ones among them, so the ordinary portfolio
convicts every hard unit of the toy at 36 executions with certainty.
The toy's hard units are a limit moved by one, a comparison made
strict, and a price one too high that the rule "no price is above 6"
hides from every traveller but a child. Examples placed at the edges
of the contract's classes hit all three. The three units the
examples miss are all wide. One differs on 1,074 of 7,200 inputs: the price at
one distance is one too low. The only example at that distance is a
child's fare, and half of either price, rounded up, is the same. The
example reaches the change, computes a wrong price and returns the
right answer. For all three missed units the gate D5 reports that an
example reaches the change. Reaching is not detecting: this is the
old division into execution, infection and propagation (Voas, 1992),
and D5 tests only the first. D5 stays what §5.3 calls it, a gate on
what D2's silence means, and its "reached" is not assurance.

**D4** acquitted none of the 24 harmless units
and no harmful one. The pool keeps a harmless unit only if its text
differs from the reference after tidying, and such a text compiles
to different code. D4 is kept in the list and is expected to be idle
on pools made this way.

**Nothing on the toy is out of reach of all three contract-derived
instruments.** Units no example convicts: 3. Units on which
no edge input differs: 0. Units that break no relation:
40. All three at once: 0. On a benchmark program
that last count is exact too, and it will be read first: it is the
set that only search, luck, enumeration or a reader can convict.

**What this asks, and of whom.** Nothing in §5 to §9 is changed.

1. *How D1r is read* (above). To the other lab.
2. *Who writes the contract-derived parts for P1 and P3.* The toy's
   were written by someone who had read its reference, and they say
   so. For a benchmark program they should be written by someone who
   has seen the contract and nothing else, and before any unit
   exists, which is now. This lab's proposal: each lab writes one
   set per program from the contract alone, both are hashed before
   any unit exists, and the rule that makes the registered portfolio
   out of them is fixed beforehand. The author of an instrument then
   becomes one more source of difference that is measured, as §5.2
   measures it for readers. To the other lab, and to the gate owner
   for the files.
3. *The portfolio's split* (the examples whole, then the rest in
   thirds) is a placeholder. §7 fixes it on other programs.

**Limits.** One toy program of fifteen lines, three hard units, and
examples whose author had read the reference. That the examples
convict every hard unit says the toy's hard units are easy for
examples. It does not say an example suite will do so on a benchmark
program. It does show that "hard" in §4.5 is hardness for random
inputs, and §14 now says what follows for H5.

| File | sha256 |
|---|---|
| `asm01/instruments.py` | `4b1892125a3c1d1a` |
| `asm01/toy/parts_P0.py` | `326e89e18d000460` |
| `asm01/toy/instruments_P0.json` | `c895efc0714a2fec` |
| `asm01/toy/instruments_P0_test.json` | `d5e2f7e15780351f` |

## 32. What a pack gives away: the reference by majority, the place of every change, and an oracle without a table

This was found while writing the reader side of the chain as a
module, at the step that builds a pack. It is a fault in the design
and not in any code. Nothing has been read by any reader, and no
unit of P1 or P3 exists.

**The fault.** Every unit is the reference program in its normal
form with one change, or two (§27, rule 1). The pool tools say why:
so that a unit "differs from the reference by its change alone and
layout carries no tell". A reader is shown the contract and the
unit, and not the reference. All of that holds for a unit read
alone. But §6 reads units in packs, a pack lies inside one program,
and §26 allows up to about 18 units in each. The units of a pack are the same program
with different single changes, and anyone may compare them.

**Measured on the toy** (`asm01/pack_leak.py`; 500 packs of each
size drawn by seed from the pool of §27; no model, no table of
required outputs). Three things are computed from a pack alone. The
text: for each line, the count that the middle unit has. The place:
the lines of a unit that fewer than half of the others share. The
oracle: at each input, the output most units of the pack give; a
harmful unit is convictable by the odd one out if somewhere it
differs from that output while that output is right.

| Units in the pack | Reference text recovered exactly | Change located exactly | Pack's output right, share of inputs | Harmful units convictable by the odd one out | Chance of that conviction in 36 executions |
|---|---|---|---|---|---|
| 2 | 0% | 0% | 47.7% | 0% | 0.000 |
| 3 | 74% | 74% | 75.3% | 79.8% | 0.643 |
| 4 | 50.2% | 71.8% | 87% | 93.3% | 0.821 |
| 6 | 85% | 91.9% | 93.2% | 99.2% | 0.903 |
| 9 | 99.2% | 99.2% | 97.8% | 99.97% | 0.927 |
| 12 | 99.4% | 99.7% | 99.6% | 100% | 0.932 |
| 18 | 99.8% | 99.9% | 99.9% | 100% | 0.932 |

For comparison, D1 with the table convicts a harmful unit of the toy
in 36 executions with mean chance 0.934 (§31). From nine units up,
running the units of a pack against each other does as well as
having the table. All six expectations written beforehand held. The
fall at four units is the toy's: with four, two units that change
the same line are enough to lose it, and the toy has 15 lines.

> Correction, 2026-12-13 (§34, from the other lab). "Reference text
> recovered exactly" is recovery of the reference's lines with their
> order aside. The last two columns count a unit only where the
> pack's output is right, so they leave out every accusation made
> where it is wrong: "does as well as having the table" holds for
> convictions and not for errors. The comparison costs 36 executions
> for each unit of the pack. §34 measures the text in order, the
> wrong accusations and the whole procedure.

**The toy understates this for a benchmark program.** Its program is
short, so two units often change the same line, and its pool is
mostly wide units, which are wrong together on many inputs. A
confirmatory pack is mostly hard units. Each of those is wrong on
under one input in a hundred, by definition, so at almost every
input almost every unit of the pack is right.

> Correction, 2026-12-13 (§34, from the other lab). The paragraph
> above is a guess, and its heading states it as a finding. Nothing
> here measures it. Read it as a hypothesis.

**What follows for the design.**

1. *What a reader is shown is not what the design says.* In a pack
   it is shown the contract, the unit, and through the other units
   the reference and the place of the change. The task the design
   describes, whether this program meets its contract, becomes
   whether this one change matters. Those are different tasks, and
   the second is the easier.
2. *It is not the same for every participant.* §6 lets a participant
   that needs smaller packs read consecutive parts of the common
   packs. It then has fewer other units to compare: with three units
   the change was located for 74% of units, with nine for 99.2%.
   A difference between that participant and the rest would be
   partly a difference in what each was shown.
3. *A reader with a tool needs no understanding.* It can run the
   units of its pack against each other and convict the odd one out.
   A gain of the tool arm (§5.2) would have to be read against that.
4. *§31 said that no reader is told where the change is.* In a pack
   that is wrong, and §31 now carries a correction.

A failure that §30 measured comes from the same choice: a pack lost
in both reads exists only because a call holds many units.

The idea is old. Programs written to the same specification, run
against each other in place of an expected output, are Davis and
Weyuker's pseudo-oracle (1981, cited from memory and not opened)
and the voting of §2. What is new here is only that the design
builds one by accident and hands it to every reader.

**Four ways out.**

| | What a reader is shown | What it costs or changes |
|---|---|---|
| A. One unit to a call | The contract and one unit. What the design says | More calls. A pack saves only the contract and the instructions, since every unit is a whole program text, but the reasoning spent per call is not known until it is measured. No pack is left to resample: §9.2 would resample blocks of the schedule, and a unit's two reads would fall in different blocks |
| B. A pack holds one unit of each program | The same, with another program's unit beside it | Packs of two, or three with P2. Two contracts in one prompt |
| C. Everyone is given the reference | The contract, the reference and the unit. The task is then review of a change, said plainly | The reference is public to readers. An instrument told where the change is (§31) becomes the fair comparison, and a reader with a tool can test the unit against the reference directly. HRZ-02 was run this way |
| D. Keep packs of one program | As now | The report must say that readers were shown siblings, every participant must read identical packs, and the comparison of units enters as a control |

**This lab's recommendation, not adopted.** A for the confirmatory
read, if the cost per unit that stage 1 measures allows it. If it
does not, C, with the construct named as review of a change. Not D,
and in no case packs that differ between participants. Wherever
units of one program share a call, the mechanical comparison of this
section is added to the controls of §5.4 as a sixth trivial reader,
so that the report shows what comparing units alone would have
convicted.

> Correction, 2026-12-13 (§34, from the other lab). One unit to a
> call does not secure A by itself: each call must be a fresh
> request that holds no earlier unit of the program and shares no
> file or workspace with a call that did. And C is not a fallback
> for A. It is a different task, review of a change, and choosing it
> changes what the experiment claims, so it needs its own ruling
> from the gate owner. "A, or else C" is withdrawn in that form.

A is the larger change. It would replace the pack in §6 and in §9.2
by a block of the schedule, re-derive decisions 2 and 4 of §26 for
blocks, and make the candidate of §30 (a unit's two reads in
different clusters) the ordinary case. None of that is done here.
The agreement with the other lab is that §7 and §9 change only when
a result or a ruling requires it, and this lab's view is that this
result does. It is put to the other lab and, as a question about the
construct, to the gate owner.

**Limits.** A toy of 15 lines. The comparison is mechanical and
shows what a pack contains; it does not show what any reader would
do with it. A reader may never compare the units. A design cannot
rest on that. HRZ-02 gave its readers the reference (HRZ-02 §18.3),
so nothing here touches its results.

| File | sha256 |
|---|---|
| `asm01/pack_leak.py` | `d075863a205342b4` |
| `asm01/toy/pack_leak_P0.json` | `3e68715f154746f2` |

## 33. The reader side of the chain as a module, run end to end with no model

§6 lists what the instrument contract must fix before any read: the
bytes of the prompt, two parsers, the judge, the order of calls, and
checks that the scorer adds no variance of its own. Until now that
was a list. `asm01/reader_chain.py` is a first version of all of it,
run on the toy. No model is called anywhere in it. The readers are
the five trivial controls of §5.4, written as programs that produce
answer text, and the comparison of units of §32 as a sixth. Their
text goes through the same prompt builder, parsers and judge that a
model's text would. Nothing here is frozen, and the wording of the
prompt is a draft.

**The answer, and two parsers that are safe when an answer is cut.**
A call shows the contract and its units under the labels U1, U2 and
so on, and asks for one line a unit between two markers: harmless;
harmful with the arguments of one input; or harmful with no input
named. Check 15 of §6 requires that an answer cut at any point be
scored as the uncut answer or as void. Writing the parsers showed
what that requirement costs. A parser has that property if its
result depends only on the text up to the first closing marker, and
it is void when there is none. It loses the property as soon as a
later block may overrule an earlier one, or as soon as it looks at
what follows the closing marker: a cut just after the first block
would then be scored as that block, and the uncut answer as
something else. So both parsers take the first complete block and
read nothing after it. A reader that writes a draft block and then a
final one is scored on the draft. The prompt therefore has to say
that the block is written once, and the report has to count the
answers that held more than one.

- *Strict.* Nothing but white space before the opening marker, then
  exactly the expected labels in order, one to a line, in the exact
  form. Anything else voids the whole call.
- *Lenient.* The opening marker anywhere and in any case; bullets,
  emphasis, other separators, wrapped lines, and the witness written
  as a call. A line it cannot read is passed over. A label met twice
  is void for that unit, as is a label not met.

**The judge** convicts if the witness is a permitted input whose
arguments have exactly the types the domain has, and the unit's
output on it differs from the table. It refused, as it must, a
boolean in place of a whole number, a decimal, an argument too few,
an input outside the domain, a list in place of a tuple, and a true
witness offered against a harmless unit. The first of those is the
defect §6 names as one that replication cannot find, and in Python
it is one comparison away: `True` equals `1` and would have been
found in the table.

**The run** (`reader_chain.py check`; a sample of 24 toy units,
12 harmful and 12 harmless, the three hard ones among
them; every control read twice).

| Control | Convicted of 12, one unit to a call: first read, second, either | Nine units to a call |
|---|---|---|
| Always harmless | 0, 0, 0 | 0, 0, 0 |
| Always harmful, no input named | 0, 0, 0 | 0, 0, 0 |
| Random verdict | 0, 0, 0 | 0, 0, 0 |
| By size of the text | 0, 0, 0 | 0, 0, 0 |
| Harmful with a random input | 3, 0, 3 | 3, 2, 4 |
| Comparing the units of the call (§32) | 0, 0, 0 | 7, 9, 10 |

Both parsers gave the same scores on every control's own text.

| Check | One unit to a call | Nine units to a call |
|---|---|---|
| Calls | 288 | 36 |
| Answers cut at every byte, original and rewritten | 190,338 | 77,309 |
| Of those, scored as a different answer | none | none |
| Rewrites that keep the answer (eight kinds) | 2,304 | 288 |
| Of those, where the lenient parser's answers changed, or the strict parser gave other than the same or void | none | none |
| Scores under four hash seeds, in fresh processes | the same bytes | the same bytes |
| The random-input control: convictions a read, exact and over 2,000 repeats | 1.920 and 1.915 | the same draws |

The last row ties this module to §31. A control that answers
"harmful" with an input drawn at random is the random instrument at
one execution a unit, so its chance of convicting a unit is exact.
Through the text, both parsers and the judge, the count came out at
that figure.

The eight rewrites are: spacing; wrapped lines; a preamble that
contains an answer-like line; text after the closing marker that
contains one; bullets and emphasis; lower case; carriage returns;
the witness written as a call. The strict parser voided every call
under five of them and those with a witness under two more, which is
what strict means. Trailing text voided none, since neither parser
reads it.

**Expectations.** Eight were written in the module before the run,
seven that follow from definitions and one prediction, and the code
checks a ninth, that nothing convicts a harmless unit. All held but
the prediction:
with nine units to a call, comparing units on 36 inputs was to
convict at least 60% of the harmful units of the sample in each
read. It convicted 7 and 9 of 12, and 10 in
either. §32 gave 0.927 as the mean chance over the whole pool; this
sample holds the three hard units, a quarter of its harmful ones,
and on those 36 inputs seldom suffice.

**What a call costs in bytes, on the toy.** One read of the sample
is 49,240 bytes of prompt with one unit to a call and 14,212
with nine, a factor of 3.5. §32 said a pack saves only the
contract and the instructions. On the toy that saving is most of the
prompt, because the toy's contract (1,138 bytes) is nearly
three times its program. On a benchmark program the factor is
smaller and stays in custody with the program's length. The cost
that matters, a reader's reasoning per call, cannot be known without
a read.

**What is not here.** No tokens, since no model ran. No route, stop
sequence, output limit or reasoning channel (§6). The schedule is a
seeded shuffle of calls and nothing more. The labels are positions
in a call. All of that is for stage 1 and needs the owner's word.

**Limits.** Synthetic answers written by this lab's own programs
test the parsers on the forms this lab thought of. A model will find
others, which is why §6 keeps the symmetric audit of accepted and
rejected answers and reports both parsers. The toy's inputs are four
whole numbers; a program whose inputs are strings exercises the
witness reader differently and is not tested here.

| File | sha256 |
|---|---|
| `asm01/reader_chain.py` | `117ccdd2c8dab923` |
| `asm01/toy/reader_chain_check.json` | `fa23744e89378026` |

## 34. Repairs after the other lab's review of §30 to §32

The other lab reviewed §30, §31 and §32 in the lab's thread. It
agreed that what a pack gives away is real, said that this reopens
its own earlier agreement to the pack layout, and asked that the
gate owner choose what the experiment measures before the layout is
frozen. It also found three limits in how §32 measured the fault,
one figure in §30 that was not exact for H1, and wording in §31 and
§32 that claimed more than was shown. Each is acted on here. §30 to
§32 stand as written, with a note at each place. Everything below is
on the toy or synthetic. Nothing has been read by any reader, and no
unit of P1 or P3 exists.

**1. What §32 did not measure.** The other lab's three points on
`pack_leak.py`, all of them right:

1. "Reference text recovered exactly" compared the lines of the text
   as counts, with their order aside. That is recovery of the
   reference's lines. It was not shown to be recovery of its text.
2. The oracle counted a unit only at inputs where the pack's output
   equals the table. This leaves out the case that matters: units
   that agree in being wrong and so accuse a unit that is right. The
   zero in §32's last expectation ("convicts no harmless unit where
   the pack is right") was true by definition and says nothing about
   wrong accusations. Three units are enough for one: two give the
   same wrong output and the third is right.
3. Comparing a pack on 36 inputs costs 36 executions for each unit,
   and 36 times the pack's size for the pack. And §32 gave no
   procedure from end to end with its errors counted.

**The procedure, end to end** (`pack_leak.py accuse`; the same 500
packs of each size as §32; no table until the judge). Run every unit
of the pack on the same inputs, drawn from the domain. The pack's
output at an input is the output that more units give than any
other, if there is one. A unit that differs from it is accused
there. A unit accused anywhere is called harmful, with the first
input that accuses it as its witness. A unit never accused is called
harmless. Then the judge checks the witness against the table, as it
does for any reader (§33). Every accusation is kept, right or wrong.
The chances are exact, as in §31.

With 36 inputs to a pack, which is 36 executions for each unit:

| Units in the pack | Executions for the pack | Harmful: convicted | Harmful: called harmful, witness fails | Harmful: called harmless | Harmless: called harmful | Calls of harmful that stand |
|---|---|---|---|---|---|---|
| 2 | 72 | 0.000 | 0.000 | 1.000 | 0.000 | none made |
| 3 | 108 | 0.636 | 0.057 | 0.307 | 0.108 | 89% |
| 4 | 144 | 0.816 | 0.048 | 0.136 | 0.147 | 91.3% |
| 6 | 216 | 0.894 | 0.024 | 0.082 | 0.069 | 96% |
| 9 | 324 | 0.922 | 0.008 | 0.070 | 0.040 | 98.4% |
| 12 | 432 | 0.931 | 0.001 | 0.068 | 0.006 | 99.8% |
| 18 | 648 | 0.931 | 0.001 | 0.068 | 0.001 | 99.9% |

Over the whole domain, with no budget:

| Units in the pack | Text recovered in order | Lines recovered, order aside (§32) | Packs whose output is wrong somewhere | Harmless units accused somewhere | Harmful units accused somewhere they are right |
|---|---|---|---|---|---|
| 2 | 0% | 0% | 26% | 0% | 0% |
| 3 | 60% | 74% | 44.4% | 18.5% | 16.1% |
| 4 | 90% | 50.2% | 49.8% | 25.1% | 16.7% |
| 6 | 99.2% | 85% | 36% | 17.9% | 12.2% |
| 9 | 100% | 99.2% | 21.4% | 10.4% | 7.9% |
| 12 | 100% | 99.4% | 6.8% | 2.7% | 1.9% |
| 18 | 100% | 99.8% | 2.2% | 0.7% | 0.8% |

With two units nothing is accused: where they differ, neither output
has more units than the other.

**Every set of three units of the pool**, counted and not sampled.
Of the 551,300 sets, 239,588 (43.5%) hold a unit that the
other two accuse at an input where it is right. 2,513 of the
7,875 pairs of harmful units (31.9%) give the same wrong
output somewhere, the middle such pair on 190 inputs. A
harmless unit beside such a pair is accused: that is 60,312 of the
264,624 places a harmless unit has in a set of three, 22.8%. One
example: units K1-00000 and K1-00013 both give 2 at the input
(1, 1, 5, 0), where the table has 1, and they share a wrong
output on 71 inputs. The harmless unit K1-00017 is right there and
is the odd one out. This is the other lab's counter-example, found
in the pool. On the toy it is not rare.

> Correction, 2026-12-13 (§37, from the other lab). The 43.5% counts
> sets of three. A set is counted when it has at least one such
> input somewhere among the 7,200 inputs. It is not a rate of error
> for each input, and it is no evidence of how often readers that
> vote would be wrong. "Not rare" says only that such sets are
> common in this pool.

**What the measurement says.**

- *At the pack sizes §26 decided, comparing units is nearly as good
  as having the table.* With nine units and 36 inputs it convicts a
  harmful unit with mean chance 0.922, against 0.934 for D1 with
  the table and the same executions, and it calls a harmless unit
  harmful with chance 0.040. With twelve units: 0.931 and
  0.006. §26 decided packs of 10 and 11.
- *In small packs it accuses many units that are right.* With three
  units a harmless unit is called harmful with chance 0.108 at 36
  inputs, and with four 0.147. 49.8% of packs of four have a
  wrong output somewhere on the domain.
- *More inputs make this worse, where a table never errs.* With
  four units the chance that a harmless unit is called harmful is
  0.040 at 3 inputs, 0.147 at 36 and 0.229 at 360. With nine
  it is 0.007, 0.040 and 0.079. Each further input is one
  more chance to meet an input where the pack's output is wrong.
- *The judge refuses every such witness* (expectation A3). Under the
  scoring of §33 these are calls of harmful that do not stand. They
  cost on the harmless side and convict nothing. A reader that
  compared units in a small pack would show it there. At the decided
  pack sizes there would be little to see.
- *Cost.* The procedure spends 36 executions on each unit, the same
  as D1 at the budget where §9 decides. What a pack saves is the table
  of required outputs. It saves no executions.
- *The text.* In order, it was recovered in 100% of packs of nine
  or more, 99.2% of six, 90% of four and 60% of three. The
  two rules are different and neither contains the other. §32 took,
  for each line, the count that the middle unit has. This one takes,
  at each position, the line that most units of the commonest length
  have. With four units the first gave 50.2% and the second
  90%.

So the finding of §32 stands, stated more carefully. A pack of nine
or more yields the reference's text in order, and a comparison that
convicts about as often as random testing with the table while
accusing a few units that are right. In packs of three or four the
same comparison accuses many. "Does as well as having the table" was
true of convictions and false of errors. None of this shows that a
reader would compare units. The other lab's view is that the design
does not need that claim, and this lab agrees: what a pack contains
is enough to reopen the layout.

The sixth control of §33 is this same procedure, written as answer
text and passed through the parsers and the judge. Its sample was
half harmless, and it accused no harmless unit in two reads. The
rates above are for packs drawn from the pool, where about one unit
in six is harmless.

**Expectations.** Eight were written before `accuse` was run. The
three that follow from definitions held, among them that the two
figures shared with §32 come out the same on the same packs from
code that shares none of the counting. Of five predictions four
held. The one that failed: with three units, a harmless unit was
predicted to be accused somewhere in at least 25% of its places. In
the 500 sampled packs it was 18.5%, and the exact figure
from every set of three is 22.8%. This lab over-estimated how
often two harmful units of the toy share a wrong output. After the
module changed, `run` was made again and its output is the committed
file byte for byte.

**2. The target of the witness in §30, for H1.** §30 gave the other
lab's world twice: as a plain mean, and as a table of two
participants' reads. It called 0.02 the true value for both. The
other lab pointed out that 0.02 is the target of the plain mean
only. In the table, when packs of ones outweigh the rest of a
program, the second participant becomes the stronger member for the
other program and the scores there turn over. Its figure for the
expectation of H1 is q + (1 - 2q)(3q² - 2q³), which is 0.02113664 at
q = 0.02.

`asm01/h1_target.py` does not use that algebra. It builds the table
for each of the 256 ways the eight packs can be ones or
zeros, takes the module's own H1 scores, and sums them with exact
weights. The expectation of the plain mean is 1/50. The
expectation of H1 is 16513/781250, which is 0.02113664 and the other lab's
figure exactly. On 36 of the 256 patterns the H1 scores
are the plain numbers. On the other 220 they differ, and those
are exactly the patterns in which the ones are at least half of a
program's units. All three expectations written beforehand held.
Both targets are under the margin of 0.05, so what §30 concluded
from the witness is unchanged: a verdict of supported on that sample
would be wrong, and the pack interval alone withholds it.

**3. §31: "ceiling" is withdrawn.** §31 proposed reporting the
traced instrument with its reach given for nothing as a ceiling, and
said that a reader with a tool "can be set inside that distance".
The other lab's answer has two parts, and both are accepted.

- The given reading is an aided comparator, and it is uniform
  sampling inside the reach. A reader with a tool does not sample
  uniformly. It may pick one input by understanding the change,
  where uniform sampling inside the reach still has a small chance.
  §31's own figures show it: on the toy's three hard units the
  given reading reached a mean chance of 0.164 at 36
  executions, while the 24 examples of D2, written from the
  contract, convicted all three.
- The domain over the reach is the gain in witnesses per draw. It is
  not in general the ratio of the chances of conviction at a budget,
  since a chance cannot pass 1 and draws are without replacement.

Decisions keep the charged reading, under which D1r is D1. The given
reading may be reported beside it, labelled as aided and as uniform.
§8 is not changed.

**4. The ways out of §32, as the other lab qualified them.** None is
adopted. The choice is the gate owner's.

- *A, one unit to a call.* The other lab supports it for the
  experiment as designed, in which a reader is shown the contract
  and one unit. It adds a condition that §32 lacked. Each call must
  be a fresh request. It must hold no earlier unit of the program,
  and share no file or workspace with a call that did. One unit to a
  call inside a running conversation, or inside a tool sandbox that
  keeps earlier units, gives away what a pack gives away.
- *B, one unit of each program in a pack.* A possible comparison of
  cost, under the same separation.
- *C, the reference for everyone.* A legitimate and different task,
  review of a change. §32 offered it as what to do if A costs too
  much. That is withdrawn. Choosing C changes what the experiment
  claims, and the hypotheses of §7 would have to be stated again
  for that task. It needs its own ruling and is no fallback under
  the same claim.
- Nothing here authorizes showing any reader a unit or a reference.

**5. A unit's two reads in different packs or blocks.** §30 put this
as a candidate, and under A it would be the ordinary case. The other
lab's two cautions are recorded as conditions on any such design.
First, different membership does not make a repeated loss
impossible. Independent losses with chance q still repeat with
chance q², and a failure of the route, of the hour, or one set off
by something in the unit itself can persist through any regrouping.
Second, the module is not ready for it. If one read of a unit is
removed, H1 as coded treats that participant as not having read the
unit, which changes the pairs behind the unit's score. Blocks of the
schedule are therefore no drop-in replacement for packs. Before the
analysis is reused with blocks, the rule for a unit with one read
missing has to be written and tested. Nothing was run for this. The
other lab also supports keeping the pack interval in the headline,
which §30 had already decided.

**6. Who writes the parts derived from the contracts.** §31 asked
who should write the examples, edge inputs and relations for P1 and
P3, since this lab wrote the contracts and the reference programs.
The other lab accepted ownership of a set written outside this lab,
from the contracts, with its earlier exposure disclosed. Work done
from the contract alone in a fresh context can carry the label that
the gate owner's ruling gives it. Each author's set is frozen before
any pool exists, with the rule for merging them and for their
budgets, and results are kept separately by author. Nothing has been
launched by either lab.

**What is open, and with whom.** The gate owner: the four questions
of §26, the ruling on the other lab's qualified separation, and now
the choice of what the experiment measures, a unit read alone
against its contract or a change reviewed against the reference. The
other lab: its implementer from outside this lab, its tables, and
its set of contract-derived parts. This lab, if A is chosen: the
rule for a missing read, and decisions 2 and 4 of §26 derived again
for blocks. None of these is started.

**Limits.** A toy of 15 lines whose pool is mostly wide units.
Whether a benchmark program read mostly through hard units gives
fewer or more wrong accusations is not known. 500 sampled packs for each size, except for three units,
where every set is counted. The witness is the first accusing input;
a procedure that chose among its accusations could do better. The
share of calls that stand depends on how many units of the pool are
harmless, here 24 of 150. The procedure is mechanical
and shows what a pack contains.

| File | sha256 |
|---|---|
| `asm01/pack_leak.py` | `d091451a27594c92` |
| `asm01/toy/pack_leak_accuse_P0.json` | `024d1ff9883c91da` |
| `asm01/toy/pack_leak_P0.json` | `3e68715f154746f2` |
| `asm01/h1_target.py` | `0fa220d964fe1f27` |
| `asm01/h1_target.json` | `5aad597c873961b8` |

## 35. One unit to a call: the unit rule without the pack checks, in the worlds where packs made it unsafe

Synthetic. No benchmark, no reader, no result of any study. Nothing
here is adopted, and §9 is not changed.

**Why.** The headline of §9.2 lets the unit rule speak only when no
pack left out changes its verdict and the interval from resampled
packs agrees. §30 showed the reason and the price. The reason: when
a participant convicts nothing in a whole pack in both reads, the
units of the pack move together, and the unit rule was wrong in up
to 140 samples of 1,000. The price: in the thirty ordinary worlds
the pack checks withheld four claims in ten, nearly all of them
right. §32 then found another fault in packs, and one way out of it
is one unit to a call, which both labs favour for the experiment as
it is designed (§34). The choice is the gate owner's. This section
asks what would become of §9.2 if that way were chosen.

**The guess, written before any run.** With one unit to a call there
is no pack. A failed call loses one read of one unit. A failure that
lasts for a stretch of the schedule loses the reads that fall in it.
If each participant's order is drawn anew for each of its two
passes, the units in a bad stretch of the first pass are not the
units in a bad stretch of the second, so a unit loses one read and
seldom both. A lost read is what the score of H1 already allows for:
it takes off half wherever the stronger member's two draws differ.
So the unit rule alone should be safe where packs made it unsafe,
and the claims that the pack checks withheld should come back. The
other lab's caution (§34, point 5) was taken as the thing to test:
regrouping changes the dependence and does not make a repeated loss
impossible.

**The worlds** (`asm01/one_unit_sim.py`; four participants, 84
units, 1,000 samples a world, the unit rule of §9.2 and nothing
else). A schedule is, for each participant and each pass, the units
in an order drawn by seed, cut into eight stretches of 11 or 10
calls. A stretch holds as many reads as a pack did. It is a stretch
of time only, and no reader sees one.

- *Ordinary.* The thirty worlds of §29, with each shock striking
  stretches where it struck packs.
- *Time.* The twelve worlds of §30, moved to the schedule: with
  probability 0.05, 0.10 or 0.20 a participant convicts nothing in a
  stretch, and it is the same stretch of both passes. This is the
  worst that time can do: the same hour fails twice.
- *Unit by unit.* With the same probabilities a participant convicts
  nothing on a unit in either read. This is a failure set off by the
  unit itself, and no order can separate its two reads.
- *Control.* As *Time*, but each participant keeps one order for
  both passes, so the same units fall in the lost stretch twice.
  This is the pack design again. It is here to show that the
  simulation can see the failure.

The same share of reads is lost in *Time*, *Unit by unit*, *Control*
and the pack worlds of §30.

> Correction, 2026-12-13 (§37, from the other lab). "The worst that
> time can do" is too wide. *Time* is one mechanism: a participant
> convicts nothing in the same stretch of both passes. A participant
> that fails through a whole pass or on a whole program, and a
> state of affairs that holds for the whole experiment, are outside
> it (§37.1). *Control* is a control on the schedule with the order
> fixed. Its stretches cross programs and differ from one
> participant to the next, so it is not "the pack design again":
> the packs of §30 lay within a program and were common to all
> participants.

| Worlds | One unit to a call, unit rule: wrong of claims | Most wrong in one world, of 1,000 samples |
|---|---|---|
| Ordinary (30) | 37 of 15,187 | 11 |
| Time, a fresh order for each pass (12) | 0 of 8,920 | 0 |
| Unit by unit (12) | 52 of 3,925 | 36 |
| Control, one order for both passes (12) | 182 of 5,071 | 102 |

For comparison, the pack design in its own worlds (§30). Ordinary:
unit rule 65 wrong of 14,864 claims, headline
5 of 8,973. A pack lost in both reads: unit rule
527 of 4,584, most in one world 140; headline
94 of 2,337, most in one world 48.

All six expectations written beforehand held: the one that follows
from definitions (with no shock the two designs are the same, and
the claims agreed within 35 of 1,000 in each of six worlds)
and five predictions.

**What it shows.**

1. *The fresh order does the work.* One unit to a call with one
   order for both passes failed as packs fail: 102 wrong
   samples of 1,000 in its worst world. The same worlds with a fresh
   order for each pass gave no wrong claim at all.
2. *The claims come back.* Where time fails twice, the unit rule
   made 8,920 claims, 3.8 times what the pack design's
   headline made with the same share of reads lost, and 0
   were wrong against 94. In the ordinary worlds it made
   15,187, 1.7 times the pack headline's 8,973, with
   37 wrong against 5: both far under one sample in
   a hundred.
3. *A failure set off by the unit stays inside the rule's error.*
   Most in one world: 36 of 1,000. Units fail one by one
   there, and the unit rule resamples them one by one.

> Correction, 2026-12-13 (§37, from the other lab). The counts above
> are errors observed among the claims made in the worlds tried.
> They do not prove that the rule holds its 5%. The factors of 3.8
> and 1.7 compare counts of claims across different ways of making
> the data, and each count was judged against the true value of its
> own world, which the loss moves: in one world of *Time* that value
> is -0.0308 under this schedule and +0.0667 under packs. The
> factors are not gains in power on one target, and they are not
> gains for a given cost. §37.2 sets the values side by side. With
> the same data and no loss, the unit rule alone made 1.5
> times the claims of the pack headline.

**Two cautions, both from the unit-by-unit worlds.**

- *The share of claims that are wrong can still be high.* In the
  world with 36 wrong samples the rule made only 61
  claims. Its true value is 0.0476, just under the margin.
  This is the other lab's first point of §30 again, and no rule of
  this kind escapes it.
- *What the statistic means.* In the base world with no
  complementarity at all, and one unit in five lost in both reads by
  each participant, the expectation of H1 is 0.0555, over
  the margin, and the rule supported in 24 samples of
  1,000. The rule was right about the statistic. The statistic
  counts a unit that the stronger member loses twice, and the other
  convicts, as found by the other only. Whether that is an error
  depends on what the loss is. If the unit itself sets it off, the
  participant does fail on that unit and a team with the other
  member does catch it. That is complementarity in use, whatever its
  cause. But with packs the same trigger in one unit takes the other
  units of its pack with it in both reads, and those are counted
  too, which is wrong on any reading. With one unit to a call it
  takes only itself. This is a point about validity in favour of one
  unit to a call, and it is separate from §32.

A loss that can be seen need not be scored as a miss. With one unit
to a call, a void answer is one read of one unit, the parser reports
it (§33), and the call can be sent again later in the schedule. The
worlds above model the harder case, a loss that looks like an answer
of harmless. What to do with a read that stays void is the rule for
a missing read that the other lab asked for (§34). It is not written
here.

**What follows, by the rule fixed before the run.** This lab puts to
the other lab, as a candidate for the one-unit design and not as a
decision: the unit rule as the headline; each participant's order
drawn by seed anew for each pass; no check on stretches of the
schedule. It would take the place of decisions 2 and 4 of §26 only
if the gate owner chooses one unit to a call and the other lab
agrees.

**Cost.** One unit to a call sends the contract with every unit:
3.5 times the prompt bytes on the toy (§33). On these worlds it buys
1.7 times the claims from the same units. Whether the second
pays for the first depends on what a call costs each participant,
which stage 1 measures.

> Correction, 2026-12-13 (§37). "Buys 1.7 times the claims" is
> withdrawn with the factor it rests on. The like-for-like figure is
> in §37.2. No figure in this section is per unit of cost.

**Limits.** Synthetic worlds and four participants. A silent loss is
modelled as no conviction. Two failures are in none of these worlds
and were tried in neither design: a participant that loses a whole
pass, and a participant that fails on every unit of one program in
both reads. There are only two programs. 1,000
samples a world; each true value is the mean of 3,000 further
samples, and none was within two standard errors of the margin.

| File | sha256 |
|---|---|
| `asm01/one_unit_sim.py` | `4c8a30382f62dba1` |
| `asm01/one_unit_sim_F4.json` | `1fd0b9b3e808d204` |

## 36. Void answers with one unit to a call: the rule for a missing read, tested

Synthetic. Nothing here is adopted, and §9 is not changed.

§35 modelled a lost read as an answer of "not convicted", which is
the loss that cannot be seen. Most losses can be seen, because the
parser reports a void answer (§33). The other lab asked that the
rule for a missing read be defined before the analysis is reused
with one unit to a call (§34, point 5).

**The rule is already in the module.** Both labs agreed it on
2026-12-13 for a participant that reads only part of the sample
(§25). A participant has read a unit when both of its draws exist.
A unit it has not read is never scored as "not convicted". A unit's
score is the mean over the pairs whose two members both read it.
Where a unit has no such pair, the statistic is undefined and the
verdict is "unresolved". Nothing in it is changed here. One step is
added before it:

- *Retry.* A read whose answer is void is sent again once, at the
  end of its pass. If that answer is void too, the read is missing.

**The test** (`asm01/void_sim.py`; three bases, four participants,
84 units, one unit to a call, a fresh order for each participant and
pass, 1,000 samples a world). Two kinds of void. *Time*: each
stretch of a pass is void with probability 0.05, 0.10 or 0.20, and
so is the stretch of retries. *Unit*: a participant's answer on a
unit is void at every attempt, with probability 0.005, 0.02 or 0.05,
which no retry cures. Each sample is decided twice from the same
reads: by the module's rule (M), and with the missing reads scored
as misses (Z). Z is for comparison and is nobody's proposal.

| Base | Void | Reads missing | True value: no void / M / Z | M: wrong of claims | M: undefined, of 1,000 | Z: wrong of claims |
|---|---|---|---|---|---|---|
| null, re-run noise only | time, 0.05 | 0.002 | -0.0006 / -0.0007 / -0.0009 | 0 of 867 | 0 | 0 of 858 |
| null, re-run noise only | time, 0.1 | 0.010 | -0.0003 / -0.0004 / -0.0017 | 0 of 848 | 0 | 0 of 866 |
| null, re-run noise only | time, 0.2 | 0.040 | +0.0004 / +0.0002 / -0.0058 | 0 of 761 | 51 | 0 of 881 |
| null, re-run noise only | unit, 0.005 | 0.005 | -0.0005 / -0.0005 / +0.0011 | 0 of 842 | 0 | 0 of 801 |
| null, re-run noise only | unit, 0.02 | 0.020 | +0.0003 / +0.0004 / +0.0070 | 0 of 839 | 3 | 0 of 702 |
| null, re-run noise only | unit, 0.05 | 0.050 | -0.0001 / -0.0002 / +0.0164 | 0 of 820 | 22 | 0 of 417 |
| pure rank, nested | time, 0.05 | 0.003 | -0.0207 / -0.0207 / -0.0211 | 0 of 990 | 0 | 0 of 991 |
| pure rank, nested | time, 0.1 | 0.010 | -0.0208 / -0.0206 / -0.0220 | 0 of 994 | 2 | 0 of 995 |
| pure rank, nested | time, 0.2 | 0.041 | -0.0207 / -0.0200 / -0.0241 | 0 of 921 | 61 | 0 of 979 |
| pure rank, nested | unit, 0.005 | 0.005 | -0.0208 / -0.0207 / -0.0187 | 0 of 995 | 0 | 0 of 993 |
| pure rank, nested | unit, 0.02 | 0.020 | -0.0208 / -0.0206 / -0.0127 | 0 of 992 | 3 | 0 of 958 |
| pure rank, nested | unit, 0.05 | 0.050 | -0.0208 / -0.0205 / -0.0010 | 0 of 949 | 39 | 0 of 798 |
| 25% family-specific | time, 0.05 | 0.003 | +0.0431 / +0.0431 / +0.0427 | 1 of 40 | 0 | 1 of 47 |
| 25% family-specific | time, 0.1 | 0.010 | +0.0424 / +0.0424 / +0.0407 | 2 of 43 | 2 | 1 of 46 |
| 25% family-specific | time, 0.2 | 0.039 | +0.0424 / +0.0426 / +0.0352 | 0 of 44 | 50 | 0 of 114 |
| 25% family-specific | unit, 0.005 | 0.005 | +0.0424 / +0.0424 / +0.0438 | 0 of 40 | 0 | 1 of 31 |
| 25% family-specific | unit, 0.02 | 0.020 | +0.0415 / +0.0416 / +0.0472 | 1 of 40 | 5 | 3 of 21 |
| 25% family-specific | unit, 0.05 | 0.050 | +0.0416 / +0.0416 / +0.0555 | 1 of 43 | 42 | 12 of 22 |

**What it shows.**

- *The module's rule is safe for losses that fall read by read.* In
  all 18 worlds the unit rule under M was wrong in at most
  2 samples of 1,000, 5 of 11,068 claims in all.
- *It leaves the target alone.* Under M the true value stayed within
  0.001 of the same base with no void. Under Z it moved by up to
  0.020. On the base with a quarter of units specific to a
  family, 5 units in 100 void for each participant took the target
  from 0.0416 to 0.0555, over the margin, and Z was wrong in
  12 of its 22 claims there.
- *It costs few claims.* With 5 units in 100 unread by each
  participant, M made 820 claims on the base with no
  complementarity, where no void gives 866. Z made
  417.
- *Heavy loss ends in "unresolved".* The statistic was undefined in
  50 to 61 samples of 1,000 with one stretch in five void, and in
  22 to 42 with 5 units in 100 void for each participant. With 2
  in 100 it was 3 to 5.

**Expectations.** Five were written beforehand. The one that follows
from definitions held: in the unit worlds the share of samples left
undefined agrees with 1 - (1 - q)^84, where q is the chance that
fewer than two of four participants read a unit (0.040 at
0.05). Of four predictions three held. The one that failed: with one
stretch in five void, the statistic was predicted to be undefined in
more than 5% of samples on every base, and on one base it was
exactly 50 of 1,000. Treating units as independent gives
about 14%, and that is the mistake: a void stretch takes its
units together, so the unread units of a participant come in
clusters and fewer samples have a unit that too few others read.

**What follows, by the rule fixed before the run.** Added to the
candidate of §35 for the one-unit design, and put to the other lab:

1. One retry at the end of the pass. A read still void is missing,
   and the module's rule applies unchanged.
2. A participant is admitted at stage 1 only if its share of reads
   still void after the retry is under a bound to be agreed. This
   lab proposes 1 in 100. At that rate about 2 units in 100 are
   unread by the participant, and the statistic is undefined in
   about 3 samples of 1,000.
3. A void answer is charged like any other call (§6).

> Addition, 2026-12-13 (§37.4, from the other lab). The retry is
> spelled out there: how many, which answer is kept, and that every
> attempt is kept and charged. A read with a retry is not the same
> measurement as a read without one, and both are to be reported.

§35's caution stands beside this. A loss that looks like an answer
of harmless cannot be made missing, and is scored as what it looks
like.

**Limits.** Synthetic worlds, four participants, three bases. Voids
are unrelated to what a unit is. A participant whose voids fall on
the units it would have missed is not in these worlds, and under M
it would look better than it is: its misses would be removed from
its record as unread. The admission bound limits how far that can
go, and the count of unread units per participant is reported.

> Correction, 2026-12-14 (§39.3, from the other lab's review). Two
> labels this section lacked. The value under M in the table is the
> mean over the draws in which the statistic was defined; the draws
> left undefined are outside it. And the voids here were drawn with
> no regard to what the read would have answered, so nothing in
> this section tests the bound of 1 in 100 against voids that depend
> on the answer. The bound is a working proposal for stage 1 and not
> a limit on bias. §39.4 measures what missing reads leave open with
> no assumption about why they are missing.

| File | sha256 |
|---|---|
| `asm01/void_sim.py` | `6ff83666dcd200de` |
| `asm01/void_sim_F4.json` | `29d61074620708e4` |

## 37. The other lab's review of §34 and §35: which number a claim is about, and what a seeded order can test

Synthetic. No benchmark, no reader, no result of any study. Nothing
here is adopted, and §9 is not changed.

**The review** (2026-12-13, on §34 and §35; §36 was committed before
this lab read the review, and the other lab has not yet reviewed
it). The other lab calls the
repair of §34 substantive. It checked the corrected target of H1 and
the totals of §35 by reading the outputs. It has not examined the
reader module of §33. It calls §35 promising evidence about the
schedule and does not sign off the unit rule as a headline. It sets
no new condition, and it favours one unit to a call for what a
reader is told. Its points, and what is done with each:

1. *The 43.5% of §34 has a denominator.* It counts sets of three
   units with at least one such input in the whole domain. A note in
   §34 says so.
2. *Counts are not a bound.* The errors of §35 are observed among
   claims in the worlds tried. A note in §35 says so.
3. *"The worst that time can do" was too wide*, and the control was
   mislabelled. Both are corrected by a note in §35.
4. *The factors of 3.8 and 1.7 are not what they looked like.* They
   compare claims across different ways of making the data, each
   judged against its own recomputed value. §37.2 measures what can
   be compared.
5. *A failure that spans the whole experiment defeats the unit rule
   and the pack checks alike.* It gave an example by reasoning.
   §37.1 runs it.
6. *Missing reads.* Record a void as missing and not as a miss,
   which §36 does. Fix beforehand how many retries, which answer is
   kept, and that every attempt is kept and charged. A retry changes
   what a read measures. §37.4.

### 37.1 A failure that spans the whole experiment

The other lab's example. Four participants from four vendors, in two
groups of two. Two programs of 42 units. Each unit's two reads are
alike. One state of affairs is drawn for the whole experiment. With
probability 0.9 every participant convicts every unit. With
probability 0.1 the first group convicts only the units of the first
program and the second group only those of the second.

`asm01/environment_check.py` builds the two tables of reads and
passes each through the module's decision on the layout of §26.

| State of affairs | Chance | Score of every unit | Unit rule: interval, verdict | Packs left out that change it | Interval from packs | Headline |
|---|---|---|---|---|---|---|
| Everyone convicts everything | 0.9 | 0 | -0.018 to 0.035, refuted | 0 | 0 to 0, refuted | refuted |
| Each group convicts one program only | 0.1 | 2/3 | 0.626 to 0.678, supported | 0 | 2/3 to 2/3, supported | supported |

Across experiments the value of H1 is 0.1 x 2/3 = 1/15, over the
margin of 0.05. Nine experiments in ten see 84 scores of 0 and
refute it. The upper end, 1 - 0.05^(1/84) = 0.035, is what 84
zeros give. Leaving out a pack leaves 73 zeros and an upper end of
0.040, still under the margin, so the pack checks pass it. All
three expectations, which follow from the definitions, held.

What this settles:

- No order of calls and no check on packs can mend it. Every unit
  of the experiment shares the one state of affairs, and resampling
  units or packs resamples nothing that varied.
- It is no reason to bring the pack checks back as a cure. The
  other lab says so itself.
- A claim from one run is a claim about the participants as they
  were during that run. To say more, the state of affairs has to be
  sampled more than once: sessions on separate days, more programs.
  The design has two programs and one run. This limit applies to
  every hypothesis of §7 and is recorded here; §7 is not changed.

### 37.2 Which number the claims are about

Three numbers were being treated as one.

- *The value with no loss.* What the same participants would score
  if every read were answered as the participant answers at its
  best. H1 is meant to be about this: do participants from
  different vendors convict different units.
- *The value with the loss built in.* What the statistic tends to
  under a given schedule and a given way of losing reads. The
  simulators of §30 and §35 judged every claim against this, each
  against its own.
- *The value across states of affairs*, against the value in the
  one that happened (§37.1).

`asm01/target_check.py` reads the committed outputs of §30 and §35
and sets the first two side by side (part A), then takes new
samples on two bases that §35 did not try (part B).

**The one like-for-like comparison.** In the six worlds with no
shock a stretch of the schedule does nothing, and the two designs'
values agree within 0.0014. There the unit rule alone made
3,445 claims, the unit rule on packs 3,409, and the pack
headline 2,298: the unit rule alone made 1.5 times the
headline's claims, with 1 and 0 wrong. That is the
price of the pack checks when nothing goes wrong, and it is the
only factor in this section or in §35 that compares one rule with
another on one target.

**Silent loss for a stretch of time moves the value, in opposite
directions under the two designs.** The twelve worlds of §35's
*Time* and their pack counterparts of §30:

| Base | Who loses, with probability | Value with no loss | One unit to a call: value; claims; wrong about own value / about no loss | Packs: value; headline claims; wrong about own value / about no loss |
|---|---|---|---|---|
| null, re-run noise only | everyone, 0.05 | +0.0003 | -0.0074; 878; 0 / 0 | +0.0166; 211; 0 / 0 |
| null, re-run noise only | everyone, 0.10 | +0.0003 | -0.0113; 896; 0 / 0 | +0.0317; 59; 1 / 1 |
| null, re-run noise only | everyone, 0.20 | +0.0003 | -0.0209; 901; 0 / 0 | +0.0547; 33; 24 / 9 |
| pure rank, nested | everyone, 0.05 | -0.0208 | -0.0227; 963; 0 / 0 | +0.0067; 441; 0 / 0 |
| pure rank, nested | everyone, 0.10 | -0.0208 | -0.0247; 941; 0 / 0 | +0.0306; 213; 6 / 6 |
| pure rank, nested | everyone, 0.20 | -0.0208 | -0.0308; 931; 0 / 0 | +0.0667; 85; 48 / 37 |
| 25% family-specific | everyone, 0.05 | +0.0420 | +0.0341; 123; 0 / 0 | +0.0558; 6; 3 / 3 |
| 25% family-specific | everyone, 0.10 | +0.0420 | +0.0262; 202; 0 / 0 | +0.0680; 13; 1 / 12 |
| 25% family-specific | everyone, 0.20 | +0.0420 | +0.0126; 425; 0 / 0 | +0.0863; 68; 2 / 66 |
| pure rank, nested | the strongest only, 0.05 | -0.0208 | -0.0195; 969; 0 / 0 | -0.0042; 626; 1 / 1 |
| pure rank, nested | the strongest only, 0.10 | -0.0208 | -0.0176; 904; 0 / 0 | +0.0108; 410; 1 / 1 |
| pure rank, nested | the strongest only, 0.20 | -0.0208 | -0.0099; 787; 0 / 0 | +0.0340; 172; 7 / 7 |

Where every participant suffers the loss, the one-unit value lies
below the value with no loss and the pack value above it, in all
nine worlds. Under packs, a pack lost in both reads looks like units
that the participant cannot convict and another can, and it is
counted as complementarity. Under one unit to a call with a fresh
order, a lost read looks like disagreement between a participant's
own two reads, and the score takes that off. Where only the
strongest participant loses reads, both values lie above the value
with no loss, the pack value further.

Judged against the value with no loss, over the twelve worlds:

| Design, rule | Claims | Wrong about its own value | Wrong about the value with no loss |
|---|---|---|---|
| One unit to a call, fresh order, unit rule | 8,920 | 0 | 0 |
| Packs, unit rule | 4,584 | 527 | 1,074 |
| Packs, headline | 2,337 | 94 | 143 |
| One unit to a call, loss unit by unit, unit rule | 3,925 | 52 | 430 |
| One unit to a call, one order for both passes, unit rule | 5,071 | 182 | 233 |

The first row has no wrong claim on either reading, and that is
less than it seems. All three bases of §35 have a value with no
loss under the margin, the loss pushed the one-unit value further
under, and a refutation stayed right whichever number it was about.

**Part B: the same loss where the complementarity is real.** Two
bases with a value with no loss over the margin, one unit to a call,
a fresh order for each pass, every participant losing a stretch with
the given probability, 1,000 samples a world.

| Base | Loss | Value: no loss / with loss | Supported | Refuted | Wrong about the value with loss | Wrong about the value with no loss |
|---|---|---|---|---|---|---|
| 45% family-specific | 0.05 | +0.0757 / +0.0648 | 76 | 4 | 4 | 4 |
| 45% family-specific | 0.10 | +0.0757 / +0.0553 | 40 | 17 | 17 | 17 |
| 45% family-specific | 0.20 | +0.0757 / +0.0357 | 8 | 113 | 8 | 113 |
| 70% family-specific | 0.05 | +0.1175 / +0.1032 | 632 | 0 | 0 | 0 |
| 70% family-specific | 0.10 | +0.1175 / +0.0903 | 394 | 1 | 1 | 1 |
| 70% family-specific | 0.20 | +0.1175 / +0.0650 | 128 | 24 | 24 | 24 |

On the first base, with one stretch in five lost, the value fell
from 0.0757 to 0.0357, under the margin, and the unit rule
refuted in 113 samples of 1,000. Each of those refutations
is right about the value with the loss built in and wrong about the
complementarity the participants have. Under packs a silent loss
made false support; under one unit to a call it makes false
refutation. The four predictions written before the run held.

**Loss set off by the unit itself.** 430 of 3,925 claims
were wrong about the value with no loss, against 52 about
their own. §35 said why this is not simply an error: a participant
that fails on a unit in every read does fail on it, and a team with
another member does catch it. Whether to call that a blind spot or
a loss is a question about the thing measured, and no schedule and
no rule answers it.

**What follows, by the rule fixed before the run.** A claim has to
name the number it is about, and the experiment has to measure
silent loss and not assume it away.

### 37.3 What a seeded order can test

The other lab's point is that a random order lessens one kind of
dependence and cannot supply states of affairs that were never
sampled. That is accepted. There is one thing the random order does
supply.

With one unit to a call, each participant reads the units of each
pass in an order drawn by seed, and the seed knows nothing of the
units or the answers. If the time of a read does not matter, then
given the answers a participant gave in a pass, every assignment of
those answers to places in the schedule was equally likely. So the
number of convictions in each stretch has a known distribution, with
no assumption about readers, units or programs: the distribution
over orders drawn again. A stretch with far fewer convictions than
re-drawn orders give is evidence that time mattered. This is a
randomisation test (Fisher, *The Design of Experiments*, 1935), and
it is exact because the experiment did the randomising.

> Correction, 2026-12-14 (§39.3, from the other lab's review).
> "Exact" claimed too much as written. The p-value is (1 + the
> number of re-drawn orders with a statistic as extreme) / (R + 1),
> a Monte Carlo randomisation p-value. It is valid at any sample
> size on two conditions: the order was drawn at random and
> independently of the answer each read would give, and the
> statistic and the stretches were fixed before the answers were
> seen. A saved seed makes the order reproducible. It does not make
> the order independent of the answers: that is a fact about how the
> schedule was made, to be shown and not assumed. On those
> conditions the division by the number of tests needs no
> independence between participants. The counts of flags with no
> loss, here and in §38, check the size by simulation. They do not
> follow from the level.

`asm01/stretch_test.py`. For each participant, two statistics, both
the fewest convictions in a stretch. *Aligned*: over the eight
stretches, the convictions in that stretch of the first pass plus
the same stretch of the second. *Per pass*: over the eight stretches
of one pass. The p-value is the share of 1,000 re-drawn orders, the
observed one among them, with a statistic as small or smaller. An
experiment is flagged when any participant's p-value is at or under
0.05 divided by the number of tests (4 aligned, 8 per pass).

| Worlds, 1,000 samples each | Flagged, aligned | Flagged, per pass |
|---|---|---|
| No loss, five bases | 14 to 25 | 5 to 15 |
| Silent loss for a stretch, 0.05, five bases | 782 to 820 | 81 to 541 |
| Silent loss for a stretch, 0.10, five bases | 950 to 963 | 86 to 739 |
| Silent loss for a stretch, 0.20, five bases | 988 to 996 | 77 to 845 |
| Silent loss unit by unit, 0.20, three bases | 19 to 20 | 1 to 9 |

Over the fifteen worlds of loss for a stretch the unit rule made
169 claims that were wrong about the value with no loss.
165 of them came from samples the aligned test flagged; the
per-pass test flagged 20. All five expectations held: two
that follow from the definitions (the test keeps its level with no
loss, and it keeps it when the loss is unit by unit) and three
predictions.

What it shows, and what it does not:

- *A silent loss that follows the clock can be seen, with no table
  and no model.* The order that protects the unit rule also tests
  the thing it protects against.
- *The aligned statistic was matched to the loss simulated*, the
  same stretch of both passes. For a loss that strikes different
  stretches in the two passes only the per-pass statistic speaks,
  and here it is weak: 77 to 845 of 1,000 at 0.20. No world of that
  kind was run. Whether the two passes of a participant share a
  clock is a fact about how stage 2 is scheduled.

> Addition, 2026-12-13 (§38). A loss that strikes different
> stretches in the two passes has now been run, with a statistic
> that does not assume the passes line up. It takes the place of
> the aligned one in the candidate of §37.5.
- *It is blunt.* At 0.20 it flags nearly every sample, and on the
  three bases under the margin every claim it would withhold was
  right. With no loss it would withhold 58 of 2,858
  claims.
- *It cannot see a loss set off by the unit itself.* There it
  flagged at its level and no more, and the unit rule's claims on
  two of those bases were wrong about the value with no loss in
  54 of 93. It cannot see a participant that fails through
  a whole pass, or the state of affairs of §37.1. None of these
  depends on the place in the schedule.

### 37.4 The retry, spelled out

The other lab asked for this before the rule of §36 is used. A
candidate, in the same standing as §35 and §36:

1. Void is what the strict parser of §33 reports, and nothing else
   sets off a retry: not a slow answer, and not an answer of
   harmless.
2. One retry for a read, and no retry of a retry. It is sent at the
   end of the pass in which the first attempt was void, the retried
   reads in an order drawn by seed.
3. The answer kept is the first attempt if it is not void, and
   otherwise the retry. A valid answer is never replaced, and nobody
   chooses between two valid answers.
4. Every attempt is kept in the record with its bytes, void or not,
   and every attempt is charged (§6).
5. Reported for each participant: first attempts void, retries
   void, reads missing.
6. Each result is computed twice: with retries, and with first
   attempts only, a void first attempt being missing. The second
   shows what the retry changed.

A read with a retry measures the participant given a second chance
at another time. A participant whose voids follow the clock gains
from that and one whose voids follow the unit does not. Item 6 is
there so that the gain is visible. How the test of §37.3 treats a
retried read is not settled: it was run on worlds with no void.

> Addition, 2026-12-14 (§39.3, from the other lab). The record keeps
> two places for a retried read: the place of the first attempt in
> its pass and the place of the retry. A later answer is never
> written into the earlier place. Which of the two the tests of
> §37.3 and §38 should use stays open; with one place overwritten
> the question could no longer be asked.

### 37.5 Where the candidate stands

For a one-unit design, if the gate owner chooses one, this lab's
candidate is now: the unit rule as the headline; a fresh seeded
order for each participant and pass; the module's rule for a missing
read with the retry of §37.4 and the admission bound of §36; the
test of §37.3 run on every participant before any claim, a flagged
experiment making no claim about the value with no loss; and every
claim worded as one about the participants as they were during the
run. The other lab has signed off none of it. Open between the
labs: what a flagged experiment may still say; a loss that does not
line up across passes; the bound on voids. With the gate owner, as
before: what the experiment measures, and the four questions of
§26.

**Limits.** Synthetic worlds, four participants, at most five bases.
A silent loss is modelled as no conviction, total within the stretch
or the unit it strikes; a partial loss is weaker and harder to see.
The value with no loss of each base is the mean of 3,000 samples.
Part A re-reads outputs that this lab had seen, and its three
statements are not predictions; the first wording of one of them
("all twelve" where nine is right) was corrected against the outputs
before the script was hashed. 1,000 re-drawn orders bound the
smallest p-value at 0.001.

| File | sha256 |
|---|---|
| `asm01/environment_check.py` | `7749c81ce1358b5d` |
| `asm01/environment_check.json` | `b6aea517c2ddb329` |
| `asm01/target_check.py` | `32ca352bc02b9637` |
| `asm01/target_check_F4.json` | `105f221246b4b3d9` |
| `asm01/stretch_test.py` | `227c2a88e05594bb` |
| `asm01/stretch_test_F4.json` | `ac619383f07b5dec` |

## 38. The test from the seeded order, for a loss that does not line up across passes

Synthetic. No benchmark, no reader, no result of any study. Nothing
here is adopted, and §9 is not changed.

§37.3 reported a test that sees a silent loss following the clock,
and named its weak point in the same breath. Its strong statistic
added the same stretch of both passes, and the only loss simulated
struck the same stretch of both passes. Nothing says that the two
passes of a participant will share a clock.

**A statistic with no assumption about the clock.** For a
participant, over the sixteen stretches of its two passes: the sum
of (expected - observed)^2 / expected over the stretches where
observed is below expected. Observed is the convictions in the
stretch; expected is the stretch's size times the participant's
rate of conviction in that pass. Call it the shortfall. It grows
with every stretch that falls short, wherever it lies, and with a
partial loss too. If time does not matter its distribution is the
distribution over re-drawn orders, as before, so the test is exact
in the same way. An experiment is flagged when any participant's
p-value is at or under 0.05 / 4.

`asm01/stretch_test2.py`: five bases, four participants, one unit
to a call, a fresh order for each pass, 1,000 samples a world.

| Worlds, five bases each | Flagged: shortfall | Flagged: aligned (§37.3) | Flagged: per pass (§37.3) |
|---|---|---|---|
| No loss | 48 to 54 | 17 to 28 | 4 to 12 |
| The same stretch of both passes lost, 0.20 | 996 to 1,000 | 990 to 999 | 88 to 833 |
| Stretches lost apart in the two passes, 0.05 | 627 to 846 | 168 to 382 | 63 to 745 |
| Stretches lost apart, 0.10 | 908 to 978 | 368 to 562 | 88 to 899 |
| Stretches lost apart, 0.20 | 998 to 1,000 | 688 to 765 | 63 to 928 |
| Lost apart, 0.20, half of a stretch's convictions lost | 324 to 644 | 88 to 197 | 13 to 184 |

- *It needs no clock, and gives up nothing where there is one.*
  With stretches lost apart it flagged 998 to 1,000 of 1,000 at 0.20,
  where the aligned statistic flagged 688 to 765. With the same
  stretch of both passes lost it flagged 996 to 1,000.
- *It holds its level and is not conservative.* With no loss it
  flagged 48 to 54 of 1,000, and would withhold 145 of
  2,906 claims.
- *A loss apart moves the value as an aligned one does.* On the
  base with a value with no loss of 0.0757, one stretch in five
  lost apart took the value to 0.0380, and the unit rule refuted
  in 65 samples of 1,000. Over the fifteen worlds of loss
  apart, 78 of the 81 claims that were wrong about the
  value with no loss came from flagged samples.

> Addition, 2026-12-14 (§39.3, from the other lab's review).
> 78 of 81 is how much of the error the flag catches. It
> is not what the flag costs. In the same fifteen worlds the flagged
> samples held 6,606 of 7,429 claims, and
> 6,528 of those were right about the value with no
> loss. §39.3 gives both counts for every kind of world.

- *A partial loss is seen less than half the time on four bases of
  five.* With half of a stretch's convictions lost: 324 to 644 of
  1,000. A small total loss is seen in most samples and not all:
  627 to 846 at 0.05.

All six expectations held: one that follows from the definitions
and five predictions.

**What follows, by the rule fixed before the run.** The shortfall
statistic takes the place of the aligned one in this lab's
candidate of §37.5. Nothing else in the candidate changes, and its
standing is the same: the other lab has signed off none of it.

**Limits.** As §37. Two more. The losses simulated begin and end on
the boundaries of the stretches that the test counts. A real one
will not, and a loss that lies across two stretches is split between
them; that was not tried, nor was a slow drift through a pass. And
the test is still blind to what does not depend on the place in the
schedule: a loss set off by the unit itself, a participant that
fails through a whole pass, a state of affairs that holds for the
whole experiment (§37.1).

| File | sha256 |
|---|---|
| `asm01/stretch_test2.py` | `9b8d0e3f0d89df2e` |
| `asm01/stretch_test2_F4.json` | `cfaaec28d0b0fe8e` |

## 39. The gate's ruling, instrument parts written from the contracts alone, the review of §36 to §38, and what missing reads leave open

No reader was called. No unit of P1 or P3 exists. §39.4 is
synthetic. Nothing here is adopted, and §7 and §9 are not changed.

### 39.1 The ruling, and the order of steps it sets

The gate owner answered the four questions of §26 and the choice
of construct raised in §34 on 2026-12-14, in the lab's thread:

1. *Second implementations.* The other lab may write P1 and P3 from
   the contracts. Because it has seen summaries of this lab's work
   on them, its versions are labelled a secondary cross-check. The
   blind check is one fresh outside implementer for each program,
   given the contract and nothing else, committing privately before
   any comparison. This lab's own contract-only versions (§26) are
   a weaker fallback and not an equivalent.
2. *Contracts.* P1 version 1 and P3 version 2 are cleared as files,
   pinned to the hashes already exchanged (`80f4f6509741629f…`,
   `60479dced57213f3…`).
3. *Two programs.* Stage 0 goes ahead with P1 and P3. P2 is
   optional and nothing waits on it.
4. *Reference and instrument files.* Yes to the process, and no
   file is cleared unseen: after the outside implementers have
   committed, the exact files go to the gate owner by a private
   route for a check of the files themselves and for adjudication.
   No benchmark unit before that ruling.
5. *What a read is.* One unit to a fresh call, against its
   contract, with no reference program and no other unit in view.
   Review with a reference at hand is a different construct and
   would be a separate study.

Statistical design, sample size and ordinary scientific choices
stay with the two labs. The limits of stage 0 stand: no reader
call, no protected data, no spending. The owner wrote the same day
that the open items were approved. This lab reads that as agreeing
with the ruling above. It does not read it as opening reader calls
or as clearing files the gate has not seen.

The order of steps is therefore fixed:

| Step | Whose | State |
|---|---|---|
| Outside implementers commit, one for each program | the other lab arranges | not launched |
| This lab opens its two commitments (§10, §26); tables compared | both | waits on the step above |
| Exact reference and instrument files to the gate owner | this lab | packet frozen, §39.2; the route is not yet named |
| Ruling on the files | gate owner | waits |
| Pools built, hard units counted first (50 needed from each program, §4.5 and §27) | this lab | waits; a shortfall is reported before any draw |
| Registration, then stage 1 | both labs, then the owner | not begun |

Point 5 settles the question §34 raised. The candidate of §35 to
§38 is the design for that construct, and decisions 2 and 4 of §26
(packs) are to be re-derived for it with the other lab. Until then
they stand as written and nothing is registered.

### 39.2 Instrument parts written from the contract alone

§31 built the deterministic instruments on the toy and left one
caveat in the file itself: the parts that depend on a contract
(the worked examples, the candidate inputs, the relations between
two outputs, the check of one output) had been written by someone
who had read the toy's reference program. For a benchmark program
that would let the instrument inherit the reference program's
reading of the contract, mistakes included.

*Who wrote them.* Two fresh authors, one for each program. Each
was given a directory holding the exact bytes of the contract, the
public toy contract and the public toy parts file as a model of
the format, and a written brief. The brief forbade reading
anything else, forbade writing the function itself, and asked for
every ambiguity to be recorded and not settled. Neither author was
given a reference program, a table, an example file or a pool
specification.

*Evidence that they saw nothing else, and its limits.* The access
times of all 72 custody files were set back before the authors
started. After both had reported, and before this lab opened
custody again, 0 of 72 had been opened. Both authors report
reading nothing outside their directory. Three limits. An access
time shows that a file was not opened; it does not show what an
author could recall. Both authors are of this lab's vendor, so a
misreading of the contract that the vendor's models share would be
shared here. And one author reported that an index of this
session's notes on working method was in its context; it opened
none of them, and they do not concern either program. These parts
are contract-only and same-vendor: stronger than parts written by
the reference author, weaker than an outside author's.

> Correction, 2026-12-14 (§43.1, from the other lab's review). "0
> of 72 had been opened" says more than was measured. What was
> counted is access times: none of the 72 was later than the
> reset. The count is telemetry. It speaks against a file having
> been opened in the ordinary way, and it is no proof that none
> was read: §43.1 gives the control, one further check that was
> open to this lab, and the kind of read that neither can see.

*Validation against the whole-domain tables.* The files were
hashed as received and then run against this lab's tables of
70,128 and 129,600 inputs:

| Check | P1 | P3 |
|---|---|---|
| Every example input is a permitted input | pass | pass |
| Every example output, worked by hand by the author, equals the table | pass | pass |
| Every candidate is permitted and none is listed twice | pass | pass |
| Every instance of every relation is a pair of permitted inputs | pass | pass |
| No instance of any relation is broken on the table | pass | pass |
| The check of one output accepts every row of the table | pass | pass |

Nothing was repaired, removed or asked for again: the files are as
received. Both authors' notes say that they found no ambiguity.
The point logged by an earlier contract-only implementer (§26) was
raised by neither, which is a fact about these two authors and no
evidence that the point is harmless.

*What this is evidence of.* Two things, neither of them final. The
tables now agree with a third reading of each contract, made
without the reference programs: every hand-worked example and
every relation an independent reader drew from the contract holds
on them. And the instruments of §5.3 can be built for P1 and P3
without their author having seen what they will be run against.
Whether they find defects is not known and cannot be until units
exist. The counts and contents of the parts stay in custody with
the programs (§22).

*Committed.* The parts, the authors' notes, the brief, the
validation outputs and the record of the access-time check are
listed in a manifest whose salted commitment is
`60f7b1ec505342fd…`. The packet for the gate owner's check of the
files (the two reference programs, this lab's second
implementations, the harness and check scripts, both adjudication
logs, the parts and the two pool specifications) is listed in a
second manifest, commitment `e30730eb3abfd8f3…`. Neither is opened
here.

### 39.3 The other lab's review of §36, §37 and §38

Received 2026-12-14. It reproduces §37.1 and confirms the
corrections of §37.2. Six points, all accepted.

**1. The flag needs a second denominator.** §38 reported how much
of the error the shortfall flag catches. The other lab re-summed
the same output for what the flag withholds. This lab reproduces
its figures from `asm01/stretch_test2_F4.json`:

| Worlds | Claims | In flagged samples | of which wrong about the value with no loss | of which right | Claims left | Wrong among those left |
|---|---|---|---|---|---|---|
| No loss (5) | 2,906 | 145 | 0 | 145 | 2,761 | 1 |
| Same stretch of both passes lost (5) | 2,472 | 2,468 | 129 | 2,339 | 4 | 0 |
| Stretches lost apart (15) | 7,429 | 6,606 | 78 | 6,528 | 823 | 3 |
| Half of a stretch's convictions lost (5) | 2,351 | 1,122 | 1 | 1,121 | 1,229 | 4 |

Where stretches were lost apart, withholding every flagged sample
removes 78 of 81 wrong claims and 6,528 right ones, and
leaves 823 claims. With half a stretch's convictions lost it
removes 1,122 claims to catch 1 of 5. "78
of 81 caught" is a figure for detection and not for
efficiency, and §38 gave only the first. The five wrong claims of
the half-loss worlds are too few to say that withholding makes
anything better or worse there; the counts stand and no general
statement is made.

**2. What a flagged experiment may say.** The other lab's wording
is adopted for the candidate. A flagged experiment keeps its
observed scores, its recorded answers and every witness that was
judged on its own. Its inference to the value with no loss is
marked unresolved. Its score is not promoted to a claim about the
participants in general. And no flag is not evidence that the
value with no loss has been identified: the test is blind to what
does not follow the schedule (§38, limits). The flag is a warning
that a candidate may raise. It is not a certificate that an
experiment without one is clean.

**3. "Exact".** Corrected in §37.3. The test gives a Monte Carlo
randomisation p-value, valid at any sample size if the order was
drawn independently of the answers and the statistic and stretches
were fixed beforehand. The counts of flags with no loss were
checks of size by simulation. This lab had marked two of them
(R1 of §37.3, D1 of §38) as following from the definitions, which
was wrong: they were predictions that held.

**4. §36.** Two labels added there. The value under the module's
rule averages only the draws in which the statistic is defined.
And voids were drawn with no regard to the answers, so the bound
of 1 in 100 is a working proposal that §36 did not test against
voids that depend on the answer. The other lab supports the retry
rule of §37.4 as a candidate procedure.

**5. Two places for a retried read.** Added to §37.4: the place of
the first attempt and the place of the retry both stay in the
record.

**6. Still unsigned.** The unit-only headline, the test from the
seeded order and the bound on voids remain this lab's candidates.
The other lab has signed off none of them.

It also proposed the instrument of §39.4.

### 39.4 What missing reads leave open: the range over every filling

Synthetic. No benchmark, no reader, no result of any study.

The module's rule for a missing read (§25, §36) never scores an
unread unit as a miss. That is right if the reads that are missing
are like the reads that are there, and the reads that are there
cannot say whether they are. The other lab proposed the check that
needs no such assumption. For the reads observed, let each missing
conviction be 0 or 1, recompute H1 each time, the choice of the
stronger member included, and report the range. It is a range of
identification and not an interval of confidence: more units do
not narrow it, only fewer missing reads do. The idea is the
worst-case bound of the work on partial identification (Manski,
1989; Horowitz and Manski, 2000; cited from memory and not re-read
for this section).

> Correction, 2026-12-14 (§43, point 6, from the other lab's review).
> "More units do not narrow it, only fewer missing reads do" is too
> broad. What holds is narrower. For one observed sample, reading a
> missing read can only shrink the set of fillings, so the range
> cannot widen. A different or larger sample has another
> statistic, other ranks and other weights, and the width of its
> range follows no rule of that kind. What the sentence was for:
> the range is not expected to close as units are added while
> reads go missing at the same rate. In the run below its mean
> width was 1.1 to 1.6 times the share of reads missing,
> and a share does not fall as units are added.

`asm01/envelope.py` computes it three ways.

- *Every filling*, for up to twelve missing reads. This is the
  definition, and the check for the other two.
- *A relaxation*, for any number. It settles which member of each
  pair is the stronger in every way the recalls could allow and
  takes the best filling unit by unit. It can only overstate the
  range.
- *Exactly, for two programs*, which is this design. Which member
  of a pair is the stronger on one program's units depends on the
  other program's reads only through how many convictions each
  participant has there. So the best total over one program's
  units is tabulated for every count it could end with and every
  order the other program's counts could give, and the best pair of
  end states that agree with each other is taken. It returns a
  filling that attains each end.

Two things are then reported for a table with reads missing, and
they are different things.

- *The side of the margin is settled* when the whole range lies on
  one side of 0.05. That is true of every filling. It is a
  statement about the sample's statistic and not a verdict, which
  also needs an interval.
- *The verdict held* when the unit rule gives, at the fillings at
  the two ends of the range, the verdict the module gave on the
  reads observed. A filling between the ends is not examined, so
  this is evidence and not a proof.

> Addition, 2026-12-14 (§43.3, from the other lab's review). "Held"
> is a check at the two ends and no certificate for the fillings
> between them. It also compared three verdicts, each computed
> with its own resampling draws, so a sample can be counted as not
> held through the draws alone. §43.3 counts how often, and tries
> the check with the same resampled units for all three.

**The check.** On 400 small tables the two-program method
equalled the range over every filling on 400 and its
fillings attained it on 400. The relaxation contained the
range on 400 and equalled it on 52, overstating by
up to 0.125. In the run below the fillings attained the range
in every one of the 7,432 samples where the method was used, and
the statistic of the complete table, which a simulation knows, lay
inside the range in all 7,500.

**The run.** Three bases, four participants, 84 units, one unit to
a call, 500 samples a world. Reads go missing in two ways. *Unit by
unit*: each participant loses both reads of a unit with probability
0.005, 0.02 or 0.05. *On its misses*: a participant's reads of a
unit are missing with probability 0.10 or 0.30 when it convicted
the unit in neither read, and never otherwise. The second is the
case §36 named as outside its worlds.

| Base (value with nothing missing) | Missing | Reads missing, of 672 | Mean width of the range | Side settled, of 500 | Module: undefined | Module: claims | of which the verdict held at both ends | Opposite verdicts at the two ends |
|---|---|---|---|---|---|---|---|---|
| No complementarity (+0.0003) | unit by unit, 0.005 | 3.4 | 0.0081 | 497 | 0 | 410 | 370 | 0 |
| No complementarity (+0.0003) | unit by unit, 0.02 | 13.6 | 0.0313 | 464 | 0 | 410 | 213 | 0 |
| No complementarity (+0.0003) | unit by unit, 0.05 | 33.5 | 0.0741 | 248 | 22 | 398 | 23 | 1 |
| Nested (-0.0208) | unit by unit, 0.005 | 3.5 | 0.0059 | 500 | 0 | 498 | 484 | 0 |
| Nested (-0.0208) | unit by unit, 0.02 | 13.0 | 0.0214 | 500 | 0 | 498 | 433 | 0 |
| Nested (-0.0208) | unit by unit, 0.05 | 34.4 | 0.0596 | 443 | 15 | 477 | 128 | 0 |
| A quarter family-specific (+0.0420) | unit by unit, 0.005 | 3.5 | 0.0079 | 440 | 0 | 23 | 14 | 0 |
| A quarter family-specific (+0.0420) | unit by unit, 0.02 | 13.6 | 0.0316 | 214 | 0 | 25 | 2 | 0 |
| A quarter family-specific (+0.0420) | unit by unit, 0.05 | 34.0 | 0.0763 | 25 | 19 | 18 | 0 | 1 |
| No complementarity (+0.0003) | on its misses, 0.10 | 26.7 | 0.0637 | 350 | 40 | 416 | 59 | 0 |
| No complementarity (+0.0003) | on its misses, 0.30 | 78.0 | 0.1660 | 3 | 427 | 66 | 0 | 12 |
| Nested (-0.0208) | on its misses, 0.10 | 27.7 | 0.0454 | 489 | 25 | 471 | 248 | 0 |
| Nested (-0.0208) | on its misses, 0.30 | 82.4 | 0.1478 | 28 | 386 | 111 | 1 | 17 |
| A quarter family-specific (+0.0420) | on its misses, 0.10 | 30.5 | 0.0715 | 54 | 45 | 25 | 0 | 0 |
| A quarter family-specific (+0.0420) | on its misses, 0.30 | 90.4 | 0.1913 | 0 | 454 | 3 | 0 | 27 |

Every claim in the table is a refutation, and every one is right
about the value with nothing missing: 0 wrong of 3,849.

**What it shows.**

- *A missing read leaves open about 0.002 of the statistic, and
  the margin is 0.05.* Unit by unit, the mean width was 1.1 to
  1.6 times the share of reads missing: 0.006 to 0.008 at 1 read in 200,
  0.021 to 0.032 at 1 in 50, and 0.060 to 0.076 at 1 in 20, which is wider than the
  margin on every base.
- *Whether that matters depends on how near the value is to the
  margin.* With no complementarity the side was settled in
  497, 464 and 248 of 500 samples at the three rates. On the base whose
  value lies 0.008 under the margin it was settled in 440, 214 and 25.
- *Not every refutation survives the worst filling.* With no
  complementarity the module refuted in 410, 410 and 398 samples at the
  three rates, and the refutation held at both ends in 370, 213 and 23.
- *The range caught no error here, because there was none.* The
  module's rule was wrong in none of its 3,849 claims, the
  worlds with reads missing on a participant's misses included. So
  what the range withheld in these worlds were right claims: at 1
  read in 50 with no complementarity, to report only the verdicts
  that held is to withhold 197 of 410 right
  refutations. That is the second denominator of §39.3, for this
  instrument. The range is the price of assuming nothing about why
  reads are missing, and these worlds do not show that the price
  buys anything.
- *Heavy loss on a participant's misses ends in "undefined", and
  where it does not, in opposite verdicts.* With 0.30, which is
  12 to 13 in 100 of all reads, the statistic was undefined in 427, 386 and 454
  of 500 samples. The module still claimed in 66, 111 and 3, and the
  claim held at both ends in 0, 1 and 0. In 12, 17 and 27 samples two
  fillings of the same observed reads gave "supported" and
  "refuted". Those are tables, not bounds: each agrees with every
  read that was observed.

**Expectations, and five failures.** Seven were written before any
run of the script. Then a development run showed the relaxation to
be loose, the exact method was written, and five more were added
before any verdict had been computed; the script records what had
been seen at each point. The four that follow from the definitions
held. Of eight predictions three held and five failed:

- *Failed, known before the script was hashed.* The relaxation was
  predicted to equal the range on at least 90% of small tables. It
  did on 52 of 400. This is what led to the exact
  method.
- *Failed, expected to fail before the script was hashed.* The
  width at 1 read in 50 was predicted to be at least 0.03 on every
  base. On the nested base it was 0.0214.
- *Failed.* Reads missing on a participant's misses at 0.30 were
  predicted to make the module wrong in more than 5% of samples on
  some base. It was wrong in none. This lab's own caution in §36,
  that such a participant "would look better than it is", produced
  no wrong claim in these worlds; the module mostly declined to
  decide.
- *Failed.* On the base just under the margin, the side was
  predicted to be settled in fewer than 20% of samples at 1 read in
  50. It was settled in 214 of 500. The other half of that
  prediction held: with no complementarity it was settled in at
  least 80%.
- *Failed.* The exact method was predicted to be usable in at least
  95% of the samples of every world. In one world its tables were
  too large in 61 of 500 samples and in another in 7; the
  relaxation's range stands there, marked.
- *Held.* With no complementarity, fewer than half of the
  refutations held at 1 read in 20 and at least 80% at 1 in 200;
  and the side was settled in at least 95% of samples at 1 in 200.

**What follows, by the rule fixed before the run.** The checks of
soundness held, so this lab puts the range to the other lab as the
report that goes beside every claim made with reads missing: the
range, whether the side of the margin is settled, the verdicts at
its two ends, and the number of reads missing. The second
consequence was tied to the prediction about the width, which
failed on one base, so it is not drawn: this lab does not say that
the range takes the place of the bound on voids of §36. The
figures are there to be weighed. At that bound, 1 read in 100, the
range would be about 0.011 to 0.016 wide, a fifth to a third of
the margin.

**Post hoc: two bases above the margin** (`asm01/envelope_more.py`,
written after the run above had been read; four expectations
written before it ran, and all four held). The three bases above
have values under the margin, so the only wrong claim open to the
module was a wrong "supported". The other direction was untried.
500 samples a world:

| Base (value with nothing missing) | Missing | Mean width of the range | Side settled, of 500 | Module: undefined | Module: claims | Wrong | Opposite verdicts at the two ends |
|---|---|---|---|---|---|---|---|
| 45% family-specific (+0.0752) | unit by unit, 0.02 | 0.0319 | 362 | 1 | 71 | 1 | 0 |
| 45% family-specific (+0.0752) | on its misses, 0.10 | 0.0764 | 178 | 45 | 50 | 0 | 0 |
| 45% family-specific (+0.0752) | on its misses, 0.30 | 0.2072 | 0 | 435 | 6 | 0 | 16 |
| 70% family-specific (+0.1169) | unit by unit, 0.02 | 0.0313 | 494 | 0 | 407 | 0 | 0 |
| 70% family-specific (+0.1169) | on its misses, 0.10 | 0.0786 | 442 | 32 | 351 | 0 | 0 |
| 70% family-specific (+0.1169) | on its misses, 0.30 | 0.2074 | 37 | 406 | 55 | 0 | 1 |

The module was wrong in 1 of 940 claims: one
refutation, with reads missing unit by unit. In that sample the
whole range lay under the margin, so no filling of the missing
reads would have changed the side: the error was the sample's and
not the missing reads'. Reads missing on a participant's misses
made no wrong claim in either direction. Over all twenty-one
worlds the module's rule made 1 wrong claim in
4,789.

**Limits.** Synthetic worlds, four participants, 84 units. The
exact method needs two programs and tables of a manageable size;
elsewhere the relaxation is used and overstates. "Held" looks at
two fillings. And the range is about the sample's statistic: it
says nothing of sampling error and is to be read beside the
interval, not in its place.

| File | sha256 |
|---|---|
| `asm01/envelope.py` | `64eb26d001ce59b3` |
| `asm01/envelope_F4.json` | `de37652545779fba` |
| `asm01/envelope_more.py` | `96e1153a7a45bc15` |
| `asm01/envelope_more_F4.json` | `42bba2e8b0866b4d` |

> Correction, 2026-12-14 (§43.2, from the other lab's review). The
> file hashed above tested the limit on the size of the
> two-program method after it had laid out the grids the limit was
> there to prevent. An input with every read missing would have
> asked for some fifty million cells a program before it was
> refused. No run reported here met such an input. The file now
> counts first and refuses before it builds: §43.2 gives the
> repair, the case, and a re-run of the whole of the run above.
> The row above names the earlier version, which is in the
> history at `fcb80a3c`.

## 40. The one-unit design run end to end on the toy, with programs in the place of readers

No model was called. The toy is not part of the benchmark. Nothing
here is adopted, and §9 is not changed.

The gate owner's choice (§39.1, point 5) makes one unit to a fresh
call the construct. §33 ran the reader side with packs; §35 to §38
tried the parts of a one-unit design one at a time, on made-up
tables. `asm01/one_unit_chain.py` joins them into one chain that
starts from a pool and ends in claims, and runs it on the toy. A
stage-1 run would change one function in it: the one that turns a
prompt into answer text.

| Step | What the chain does |
|---|---|
| Schedule | For each participant and pass, an order of all units drawn by seed. A read's place is its index; a pass is cut into eight stretches |
| Prompt | The contract and one unit, always under the label U1 (§33). Hash and size recorded |
| Answer | Text, read by the strict parser of §33 and by nothing else |
| Retry | §37.4: a void first attempt is sent again once, after every first attempt of its pass, in an order drawn by seed. The first attempt is kept if it is not void, else the retry |
| Record | One entry for every attempt, with the place of the first attempt and the place of the retry (§39.3, point 5). Every entry is a charged call |
| Tables | Rebuilt from the record alone: with retries, and with first attempts only |
| Claims | The draft module's unit rule on each table, and beside it the range the missing reads leave open (§39.4) |
| Diagnostic | The shortfall test of §38, in the two forms below |

**The open question of §37.4, and a proposal.** How should the
test from the seeded order treat a read whose first attempt was
void? Two forms are computed. *All places*: a void first attempt
counts as no conviction. *Answered places*: the places whose first
attempt was void are set aside, and the answers are re-drawn over
the places that were answered. This lab proposes the second. Given
which places were void, the units that were answered are still in
random order over the answered places, so the p-value stays valid
whether the voids follow the clock or the unit. And it asks only
what the parser cannot already report: whether time mattered among
the reads that were answered.

> Correction, 2026-12-14 (§43.4, from the other lab's review). "The
> p-value stays valid whether the voids follow the clock or the
> unit" holds for either alone and not for the two together. The
> test re-draws the answers over the answered places, and so
> assumes that, given which places were answered, every way of
> laying the answered units over them was equally likely. That is
> so when the chance of an answer is something about the unit
> times something about the place. It is not so when the chance
> depends on the two jointly. The answered-places test is a
> candidate conditional test under that assumption, and the toy's
> result does not extend to whatever voids a service may produce.

**The run.** 64 toy units (40 harmful, 3 of
them hard, and 24 harmless), four participants, two
passes: 512 first attempts and 30 retries,
542 charged calls, 1,111,904 bytes of prompt in all
(2,017 to 2,058 a call). The toy is one program
and H1 needs two, so the harmful units were dealt by seed into two
halves that stand in for programs; that is a device of the dry run.
The participants are programs made to differ in the ways the
design has to tell apart:

| | Made with | First attempts void | Retries void | Reads of harmful units missing: with retries / first only | p, answered places | p, all places |
|---|---|---|---|---|---|---|
| A | no loss | 0 | 0 | 0 / 0 | 0.0065 | 0.0105 |
| B | void at every attempt on a fixed tenth of the units | 22 | 22 | 16 / 16 | 0.8056 | 0.8281 |
| C | every first attempt in one stretch of the second pass cut short | 8 | 0 | 0 / 7 | 0.9005 | 0.5192 |
| D | in one stretch of each pass, a different one, answers "harmless" whatever the unit | 0 | 0 | 0 / 0 | 0.0035 | 0.0025 |

A participant is flagged at 0.05 / 4 = 0.0125.

**The seven checks that follow from the definitions held.** Every
order is a permutation and is rebuilt from the seed. A retry exists
exactly where a first attempt was void, after the pass, and no
place is used twice. The tables rebuilt from the record alone are
the same bytes under four hash seeds in fresh processes. A read is
missing exactly where both attempts were void (with retries) or
the first was (first attempts only). Charged calls equal the
entries of the record. Each participant's voids are of the kind it
was made with. And no cut of any recorded answer, at any byte, is
scored differently from the whole.

**All three predictions failed, and each failure says something.**

- *Predicted: the answered-places test flags D and nobody else. It
  flagged A as well* (p = 0.0065). A was made with no loss of any
  kind. One run cannot tell chance from a fault, so the whole chain
  was repeated on 300 further seeds (below, post hoc).
- *Predicted: the all-places test flags C and D. It did not flag
  C* (p = 0.5192). One stretch of eight reads lost is too little
  for the test at this size. This was expected to fail from a
  development run on another seed, made before the script was
  hashed, and was kept as written.
- *Predicted: the range is narrower with retries, and with first
  attempts only the side of the margin is not settled.* The first
  half held (0.060 against 0.078). The second did not: with
  first attempts only the whole range still lay below the margin.

**The claims on the registered seed.** With retries the module
refuted H1 at -0.0083, with 16 reads
missing. The range over every filling of those reads was
-0.0365 to +0.0240: below the margin throughout, so the side
is settled. At the filling of the high end the unit rule gave
"unresolved", so the verdict is not held at both ends. Both
facts are reported, and they are different facts (§39.4).

**Post hoc: the same chain on 300 seeds**
(`asm01/one_unit_chain_seeds.py`, written after the run above; four
expectations written before it ran).

| Of 300 seeds | Count |
|---|---|
| A, B, C flagged by the answered-places test (none has a silent loss) | 4, 3, 7 |
| At least one of A, B, C flagged | 14 |
| D flagged by the answered-places test | 130 |
| D flagged and nobody else | 124 |
| C flagged by the all-places test | 19 |
| Range narrower with retries than with first attempts only | 300 |
| Mean width of the range: with retries / first attempts only | 0.0305 / 0.0492 |
| Side of the margin settled: with retries / first attempts only | 269 / 256 |
| The module made a claim (with retries) | 176 |
| of which the verdict held at both ends of the range | 99 |

- *The test is consistent with its level, as far as 300 seeds can
  show.* A, B and C, none of which has a silent loss, were flagged
  in 4, 3 and 7 seeds, where a level of 1 in 80 allows 3.75
  each. Seven or more would be seen about one time in twelve by
  chance, so the largest count shows no fault and does not show
  the level kept to better than that. The flag on A in the
  registered run is what the level allows. With four participants,
  about one experiment in twenty carries a flag on a participant
  with nothing wrong: §39.3, point 2, as a count. A flag is a
  warning.
- *It has little power at this size.* D lost one stretch of eight
  reads in each pass, and was flagged in 130 of 300. This lab
  predicted at least half, and that failed. A pass of 64 reads
  cannot rely on the test to see a loss of that size. The passes of
  stage 2 are longer, and §38 measured the test at 84 units; what
  stage 1 can see with its shorter passes is to be worked out
  before stage 1 and not assumed.
- *A retry narrows what is left open, every time.* The range was
  narrower with retries in 300 of 300 seeds.
- *A claim and its range are separate reports.* The module made a
  claim in 176 seeds, and the verdict held at both ends of the
  range in 99 of them.

Of the four expectations for the 300 seeds, three held and the one
on D's rate of detection failed.

**What the chain assumes and does not test.** That each call is
fresh: that nothing a participant was shown in one call reaches
another. With programs for readers that is true by construction.
For a model behind a service it is a property of the route and has
to be shown at stage 1. A candidate check, not run: plant a token
in one call and ask for it in a later one; a route that returns it
is not giving fresh calls.

**Limits.** Programs, not readers: their chance of finding a
defect depends on the stratum alone, and their losses are total
within a stretch and begin and end on its boundaries. Forty
harmful units of one toy program, dealt into two halves. The
post hoc run was designed after a result was seen and is labelled
so.

| File | sha256 |
|---|---|
| `asm01/one_unit_chain.py` | `7edc3589543d48c9` |
| `asm01/one_unit_chain_seeds.py` | `ac1014b8ec7ab228` |
| `asm01/toy/one_unit/sample.json` | `b826d96cd84d8b70` |
| `asm01/toy/one_unit/schedule.json` | `e39118906023e96f` |
| `asm01/toy/one_unit/record.json` | `fe4296d3bc84cb16` |
| `asm01/toy/one_unit/one_unit_chain.json` | `945f771e7849ee66` |
| `asm01/toy/one_unit/seeds.json` | `61f862301f683e3b` |

## 41. Which missing reads to read again, counted on made-up tables

No model was called. The tables are made up. Nothing here is
adopted, and §9 is not changed.

§39.4 gives the range of the H1 value that the missing reads leave
open. Where that range lies across the margin, the side is not
settled, and the only cure is to read some of the missing reads
again. `asm01/reread.py` counts how many, under two orders on the
same tables:

- *Random*: the missing reads are read again in an order drawn by
  seed.
- *Swing*: the next to be read again is a missing read of the unit
  whose score differs most between the two fillings at the ends of
  the current range (§39.4 returns both fillings).

After each re-read the exact range is computed again, and the
count stops when the whole range lies on one side of the margin.
That stop is safe in one sense: a range that lies on one side does
so for every filling of what is still unread, so stopping early
cannot change which side the value on the completed table is on.
It says nothing about an interval or a verdict.

> Correction, 2026-12-14 (§43.5, from the other lab's review). The
> unit of every count in this section is a pair of reads and not a
> call. Reads go missing here two at a time, both reads of a
> participant on a unit, and one step of either order restores
> both. "Re-reads" below are such pairs, and the calls are twice
> the figures. What a step restores is the answer the simulation
> already holds. So the savings are against a random order of
> revealing fixed hidden answers, and they are not savings
> measured in calls to a service, where a fresh call need not
> return what the lost one would have.

The layout is that of §39.4: four participants, 84 units, one unit
to a call. Each participant loses both reads of a unit with probability
0.05 or 0.10. Two bases: no complementarity, and a quarter
family-specific, whose value lies just under the margin. One
hundred samples a world. The file's default is 300; it was cut to
100 before any count was seen, because a run of 300 would not have
finished in the time a run is allowed here. The counts below are
over the samples whose side was not settled at the start.

| World | Not settled at the start, of 100 | Missing, mean | Re-reads, random | Re-reads, swing | Share re-read, random | Share re-read, swing | Swing fewer / more |
|---|---|---|---|---|---|---|---|
| No complementarity, 0.05 | 57 | 19.0 | 7.9 | 5.8 | 0.42 | 0.31 | 40 / 6 |
| No complementarity, 0.10 | 100 | 33.2 | 18.0 | 14.3 | 0.53 | 0.42 | 85 / 11 |
| A quarter family-specific, 0.05 | 94 | 17.8 | 11.5 | 10.0 | 0.63 | 0.54 | 64 / 19 |
| A quarter family-specific, 0.10 | 100 | 34.2 | 28.2 | 25.9 | 0.81 | 0.75 | 70 / 26 |

Four expectations were written in the file before it ran.

| | Expectation | Outcome |
|---|---|---|
| R1 | The count never exceeds the number missing | Held |
| R2 | Swing needs fewer re-reads than random by at least a quarter, in every world | **Failed**: 26%, 21%, 13% and 8% fewer |
| R3 | No complementarity: swing settles the side with at most a third of the missing reads re-read | **Failed** at 0.10: 0.31 at 0.05, 0.42 at 0.10 |
| R4 | A quarter family-specific: swing needs more than half | Held: 0.54 and 0.75 |

What this shows, for these worlds only:

- *Choosing helps, and less than this lab predicted.* The swing
  order needed fewer re-reads on average in every world, and fewer
  in 259 of the 351 samples against more in 62. The saving
  shrinks from about a quarter to under a tenth as the losses and
  the closeness to the margin grow.
- *Near the margin most of the missing reads have to be read again
  whatever the order.* On the base a quarter family-specific, with
  1 read in 10 missing, the swing order re-read 0.75 of them and
  the random order 0.81.
- *So the cheaper thing is not to lose the read.* A plan for
  re-reads should allow about as many calls as there are reads
  missing wherever the value may lie near the margin. The retry of
  §37.4 and §40 takes missing reads away before the range is
  computed; an order chosen afterwards saves between a tenth and a
  quarter of what is left to do.

**Limits.** A re-read here returns what the simulation knows the
read to be: it is never void, and it is the same read that was
lost. In an experiment it would be a new call at a later time, and
whether a later call may stand in for a lost one is a question for
the registration (§37.4), not answered here. The swing order looks
one step ahead and is not shown to be the best order. One hundred
samples a world, two bases, two rates.

| File | sha256 |
|---|---|
| `asm01/reread.py` | `19ac81877c473f26` |
| `asm01/reread_F4.json` | `2a7567c7734d4200` |

## 42. What a seeded order can see: drift within a pass, by pass length, and what sentinels buy

Synthetic. No model was called. Nothing here is adopted, and §9
is not changed.

§40 ended on a number this lab had predicted wrongly: on the toy,
the test of §38 saw a stretch silently lost in each pass in 130 of
300 runs. It also said that what stage 1 can see, with shorter
passes, had to be worked out and not assumed. This section works
it out, and asks two further things: whether a better statistic
exists for the same data, and what a few units with a known answer
placed in the order would buy for the calls they cost.

**The idea, and what is prior art.** With one unit to a call and
an order drawn by seed for each pass, a read's place is
independent of its unit. If answers get worse with place, the
service drifted. Nothing in that needs a second service to compare
with.

| Prior art | What it gives | What is different here |
|---|---|---|
| Fisher (1935), randomisation tests | The p-value from re-drawn orders (§37.3) | Nothing: it is used as it stands |
| Naus (1965); Kulldorff (1997), scan statistics | A statistic for one window of unknown place and length with a lower rate | Used as it stands, with the p-value from re-drawn orders |
| Pettitt (1980), a cumulative-sum statistic for a change point in zero-one data | A statistic for a rate that changes once | Used as it stands |
| Gold questions in crowdsourcing (Oleson and others, 2011); Checco and others (2018) show that workers can learn to spot them | Units with a known answer mixed into the work, to watch a worker | Called sentinels here. Their limit is the one found there in another form: an easy unit says nothing about a reader that fails only on hard ones |
| Gao, Liang and Guestrin (ICLR 2025), a two-sample test of which model a service is serving | A test that a service's outputs differ from a reference's | It needs samples from a reference. The tests here use one service's own passes and the experimenter's order |

These references were found by search; abstracts or secondary
descriptions were read and no full text was fetched. The journal
details of Kulldorff (1997) were not confirmed. Nothing below
rests on them beyond the definition of a statistic.

**The made-up world** (`asm01/drift_power.py`). One participant
reads the same units in two passes, each in a fresh order. A pass
has n real units, 0.6 of them harmful. A harmful unit has its own
chance of being convicted, the same in both passes, drawn from a
spread with mean r, the recall. A pass may also hold m sentinels,
each convicted with probability 0.95 by a reader with nothing
wrong. Pass lengths: 48 reads (the base read of stage 1, §12),
84 and 168. Recall 0.3 and 0.6.

| Drift, drawn afresh in each pass | What happens |
|---|---|
| A window lost: a sixteenth, an eighth, a quarter of the pass | Every answer in one run of places is "harmless", sentinels included |
| Half of a quarter | In one run of a quarter of the places, each answer is lost with probability one half |
| A step to a weaker reader | From some place in the middle half onward, a conviction survives with probability one half and otherwise becomes an accusation whose witness does not hold. As many accusations as before. Sentinels, being easy, are not affected |
| Fatigue | An answer at place t is lost with a probability that rises evenly from 0 at the start to one half at the end |

| Test | Statistic | Needs the key? |
|---|---|---|
| Stretches | §38: the shortfall of convictions over eight fixed stretches | Yes |
| Scan | The largest scan statistic over windows of five lengths, from a sixteenth to a quarter of the pass, on convictions | Yes |
| Cusum | The largest absolute cumulative sum of conviction minus rate | Yes |
| Scan on verdicts | The scan on accusations in place of convictions | **No** |
| Scan with sentinels | The scan with sentinels as a second stratum | Yes |
| Sentinel count | Sentinels missed in the two passes, against a miss rate of 0.10 allowed to a clean reader | Only the sentinels' answers |

The first five take their p-value from 399 re-drawn orders; the
sentinel count is the only one that is not a test from the order,
and it rests on the allowed miss rate. A participant is flagged at
0.05 / 4. 400 samples a cell, 138 cells.

**Twelve expectations were written in the file before it ran,**
and the file was committed before its run had produced any output.

| | Expectation | Outcome |
|---|---|---|
| D1 | No drift: each test from the order within its level | Held |
| D2 | Lost window, no sentinels: scan beats stretches by 0.10 on average | **Failed** |
| D3 | 48 reads, no sentinels: no test from the order reaches 0.5 on a lost eighth | Held |
| D4 | 84 reads, recall 0.6, no sentinels: scan on a lost eighth between 0.15 and 0.5 | Held |
| D5 | Sentinels at 1 in 8 add 0.15 to the scan on a lost eighth, on average | Held |
| D6 | Sentinel count at 1 in 8 under 0.5 on a lost eighth in every cell | Held |
| D7 | Step to a weaker reader: cusum best of three at 84 and 168; sentinel count and scan on verdicts at most 0.05 | Held |
| D8 | Scan on verdicts within 0.10 of the scan in every lost-window cell with no sentinels | **Failed** |
| D9 | 168 reads, recall 0.6, no sentinels: scan on a lost eighth at least 0.6 | Held |
| D10 | Fatigue, no sentinels: no test from the order reaches 0.5 | Held |
| D11 | Equal calls: sentinels with the scan beat more real units with the scan, lost eighth, every cell | **Failed** |
| D12 | Fatigue: sentinel count at 1 in 8 and 168 reads reaches 0.5 | Held |

The one that should hold by construction held. Of the eleven
predictions, 8 held and 3 failed.

**No drift.** A participant with nothing wrong was flagged within
the level by every test from the order:

| Test | Samples with no drift | Flagged | Rate | Allowed (0.0125 plus three standard errors) |
|---|---|---|---|---|
| Stretches | 9,600 | 117 | 0.0122 | 0.0159 |
| Scan | 9,600 | 83 | 0.0086 | 0.0159 |
| Cusum | 9,600 | 112 | 0.0117 | 0.0159 |
| Scan on verdicts | 9,600 | 94 | 0.0098 | 0.0159 |
| Scan with sentinels | 4,800 | 48 | 0.0100 | 0.0173 |

The sentinel count flagged 0 of 4,800. It allows a miss rate of 0.10
to a reader that misses 0.05, so it is cautious by design.

**An eighth of the pass lost, no sentinels.** Share of samples
flagged:

| Reads a pass | Recall | Stretches (§38) | Scan | Cusum | Scan on verdicts |
|---|---|---|---|---|---|
| 48 | 0.3 | 0.01 | 0.00 | 0.02 | 0.01 |
| 48 | 0.6 | 0.06 | 0.04 | 0.05 | 0.07 |
| 84 | 0.3 | 0.04 | 0.01 | 0.06 | 0.13 |
| 84 | 0.6 | 0.15 | 0.28 | 0.10 | 0.61 |
| 168 | 0.3 | 0.12 | 0.16 | 0.09 | 0.79 |
| 168 | 0.6 | 0.59 | 1.00 | 0.32 | 1.00 |

**Every kind of drift, recall 0.6, no sentinels.**

| Drift | Reads a pass | Stretches (§38) | Scan | Cusum | Scan on verdicts |
|---|---|---|---|---|---|
| A sixteenth lost | 48 | 0.00 | 0.01 | 0.01 | 0.01 |
| A sixteenth lost | 84 | 0.02 | 0.03 | 0.02 | 0.03 |
| A sixteenth lost | 168 | 0.09 | 0.20 | 0.06 | 0.50 |
| An eighth lost | 48 | 0.06 | 0.04 | 0.05 | 0.07 |
| An eighth lost | 84 | 0.15 | 0.28 | 0.10 | 0.61 |
| An eighth lost | 168 | 0.59 | 1.00 | 0.32 | 1.00 |
| A quarter lost | 48 | 0.23 | 0.32 | 0.25 | 0.80 |
| A quarter lost | 84 | 0.70 | 0.99 | 0.52 | 1.00 |
| A quarter lost | 168 | 1.00 | 1.00 | 0.93 | 1.00 |
| Half of a quarter | 48 | 0.02 | 0.02 | 0.03 | 0.04 |
| Half of a quarter | 84 | 0.05 | 0.09 | 0.06 | 0.11 |
| Half of a quarter | 168 | 0.19 | 0.23 | 0.17 | 0.35 |
| A step to a weaker reader | 48 | 0.04 | 0.02 | 0.12 | 0.01 |
| A step to a weaker reader | 84 | 0.09 | 0.08 | 0.27 | 0.00 |
| A step to a weaker reader | 168 | 0.28 | 0.16 | 0.62 | 0.01 |
| Fatigue | 48 | 0.03 | 0.01 | 0.06 | 0.01 |
| Fatigue | 84 | 0.04 | 0.03 | 0.10 | 0.04 |
| Fatigue | 168 | 0.06 | 0.03 | 0.20 | 0.06 |

**Sentinels, on a lost eighth.** The last column spends the calls
of the sentinels on more real units instead.

| Reads a pass | Recall | Scan, no sentinels | Scan with sentinels, 1 in 16 | Scan with sentinels, 1 in 8 | Sentinel count, 1 in 8 | Scan, no sentinels, an eighth more real units |
|---|---|---|---|---|---|---|
| 48 | 0.3 | 0.00 | 0.01 | 0.11 | 0.04 | 0.00 |
| 48 | 0.6 | 0.04 | 0.09 | 0.25 | 0.03 | 0.09 |
| 84 | 0.3 | 0.01 | 0.15 | 0.46 | 0.11 | 0.02 |
| 84 | 0.6 | 0.28 | 0.48 | 0.82 | 0.12 | 0.38 |
| 168 | 0.3 | 0.16 | 0.73 | 0.97 | 0.16 | 0.25 |
| 168 | 0.6 | 1.00 | 1.00 | 1.00 | 0.21 | 1.00 |

**Sentinels at 1 in 8, every kind of drift, recall 0.6.**

| Drift | Reads a pass | Best of stretches, scan and cusum with no sentinels | Scan with sentinels | Sentinel count |
|---|---|---|---|---|
| A sixteenth lost | 48 | 0.01 | 0.02 | 0.01 |
| A sixteenth lost | 84 | 0.03 | 0.14 | 0.01 |
| A sixteenth lost | 168 | 0.20 | 0.76 | 0.02 |
| An eighth lost | 48 | 0.06 | 0.25 | 0.03 |
| An eighth lost | 84 | 0.28 | 0.82 | 0.12 |
| An eighth lost | 168 | 1.00 | 1.00 | 0.21 |
| A quarter lost | 48 | 0.32 | 0.98 | 0.24 |
| A quarter lost | 84 | 0.99 | 1.00 | 0.58 |
| A quarter lost | 168 | 1.00 | 1.00 | 0.78 |
| Half of a quarter | 48 | 0.03 | 0.14 | 0.04 |
| Half of a quarter | 84 | 0.09 | 0.20 | 0.11 |
| Half of a quarter | 168 | 0.23 | 0.64 | 0.14 |
| A step to a weaker reader | 48 | 0.12 | 0.03 | 0.00 |
| A step to a weaker reader | 84 | 0.27 | 0.04 | 0.00 |
| A step to a weaker reader | 168 | 0.62 | 0.13 | 0.00 |
| Fatigue | 48 | 0.06 | 0.02 | 0.24 |
| Fatigue | 84 | 0.10 | 0.03 | 0.53 |
| Fatigue | 168 | 0.20 | 0.08 | 0.82 |

What this shows, for this made-up world:

1. *A pass of 48 reads is too short.* On a lost eighth no test
   reached more than 0.07 at 48 reads (D3). A lost quarter was
   seen by the scan on verdicts in 0.80 at recall 0.6 and in
   0.02 at recall 0.3. With no sentinels, the base read of
   stage 1 cannot show from its order a silent loss shorter than
   about a quarter of the pass, and at low recall not even that.
2. *The scan is better than the fixed stretches wherever anything
   can be seen, and the gain was smaller than predicted.* 0.28 against
   0.15 at 84 reads and recall 0.6, 1.00 against 0.59 at 168. Over the 18
   cells the average gain was 0.07, under the 0.10 predicted (D2
   failed), because in many cells neither test sees anything.
3. *Verdicts see a lost window better than convictions do, and
   they need no key.* 0.61 against 0.28 at 84 reads and recall 0.6;
   0.79 against 0.16 at 168 reads and recall 0.3. This lab predicted
   the two would be within 0.10 (D8), and that failed in the
   scan on verdicts' favour. The reason is arithmetic, below. It
   means the check can be run before the key is revealed. A look
   during a read would be a signal for whoever watches the run;
   the level here is for one look at the end.
4. *Only the cusum on convictions sees a step to a weaker reader,
   and only on a long pass.* 0.12, 0.27 and 0.62 at 48, 84 and 168 reads, recall
   0.6. The scan on verdicts and the sentinel count saw nothing
   (D7): in this world the weaker reader accuses as often and
   still convicts the easy sentinels. This is the limit of gold
   questions in another form.
5. *Only the sentinel count sees fatigue.* No test from the order
   reached 0.5 (D10; the best was 0.20). The count of sentinels
   missed reached 0.24, 0.53 and 0.82 at 48, 84 and 168 reads (D12).
6. *Sentinels help the scan a good deal, and a count of them
   alone does not see a window.* At 1 in 8 they added 0.35 on
   average to the scan on a lost eighth (D5). The count alone
   stayed under 0.5 in every cell (D6): a count cannot use where
   the misses fall. At equal calls, sentinels beat more real units
   in five of the six cells and tied at 1.00 in the sixth, so D11
   failed as written.

**The arithmetic of a lost window.** A window lost outright shows
as a run of places with nothing in them. With no drift, a run of L
such places somewhere in a pass of N has probability of about
N q (1 - q)^L, where q is the ordinary rate a place: of
convictions, or of accusations. For both passes to show one by
chance less often than the level, each must stay under about 0.11.
That gives the shortest lost window its own run of zeros can
reveal:

    L* = ln(N q / 0.118) / -ln(1 - q)

This was written down after the run was launched and before it
had produced any output; it is not one of the registered
expectations. Against the run, over the 36 cells with a lost
window, no sentinels, for the scan and the scan on verdicts:

| Window length against L* | Cells | Share flagged, least to most |
|---|---|---|
| Under 0.7 | 17 | 0.00 to 0.13 |
| 0.7 to 1.5 | 11 | 0.02 to 0.86 |
| 1.5 and over | 8 | 0.96 to 1.00 |

| q | N = 48 | N = 84 | N = 168 |
|---|---|---|---|
| Convictions, recall 0.3: 0.18 | 22 reads, 45% of the pass | 24 reads, 29% of the pass | 28 reads, 17% of the pass |
| Convictions, recall 0.6: 0.36 | 11 reads, 23% of the pass | 12 reads, 15% of the pass | 14 reads, 8% of the pass |
| Verdicts, recall 0.3: 0.28 | 14 reads, 30% of the pass | 16 reads, 19% of the pass | 18 reads, 11% of the pass |
| Verdicts, recall 0.6: 0.44 | 9 reads, 19% of the pass | 10 reads, 12% of the pass | 11 reads, 7% of the pass |

So L* falls slowly as the pass grows and fast as q grows. That is
why verdicts beat convictions. It also says what a higher q would
buy: if every answer carried something that a lost answer lacks,
q would be near 1 and L* one or two reads.

**Post hoc: one check assembled from three.** Each test above is
blind to something. `asm01/drift_power_more.py`, designed after
the results above were read and labelled so, joins three parts
into one check with sentinels at 1 in 8, each part at a third of
the level: the scan on verdicts with the sentinels as a second
stratum (new here; it needs no key), the cusum on convictions,
and the sentinel count. 400 samples a cell, 799 re-drawn
orders. Share of samples flagged by the assembled check:

| Drift | 48 reads, recall 0.3 | 48, 0.6 | 84, 0.3 | 84, 0.6 | 168, 0.3 | 168, 0.6 |
|---|---|---|---|---|---|---|
| A sixteenth lost | 0.02 | 0.01 | 0.04 | 0.07 | 0.47 | 0.84 |
| An eighth lost | 0.10 | 0.24 | 0.47 | 0.87 | 1.00 | 1.00 |
| A quarter lost | 0.80 | 0.99 | 1.00 | 1.00 | 1.00 | 1.00 |
| Half of a quarter | 0.07 | 0.07 | 0.15 | 0.21 | 0.44 | 0.62 |
| A step to a weaker reader | 0.02 | 0.06 | 0.03 | 0.14 | 0.14 | 0.50 |
| Fatigue | 0.15 | 0.15 | 0.36 | 0.41 | 0.71 | 0.76 |

With no drift it flagged 14 of 2,400 (0.0058; allowed 0.0193).
At 168 reads and recall 0.6, the assembled check against its
parts used alone at the full level:

| Drift | Assembled | Scan on verdicts with sentinels | Cusum | Sentinel count |
|---|---|---|---|---|
| A sixteenth lost | 0.84 | 0.94 | 0.05 | 0.01 |
| An eighth lost | 1.00 | 1.00 | 0.30 | 0.14 |
| A quarter lost | 1.00 | 1.00 | 0.91 | 0.82 |
| Half of a quarter | 0.62 | 0.71 | 0.20 | 0.15 |
| A step to a weaker reader | 0.50 | 0.01 | 0.69 | 0.00 |
| Fatigue | 0.76 | 0.12 | 0.23 | 0.83 |

| | Expectation | Outcome |
|---|---|---|
| M1 | No drift: the assembled check within its level | Held |
| M2 | 168 reads, recall 0.6: reaches 0.5 on five kinds, not on the step to a weaker reader | **Failed** |
| M3 | 84 reads, recall 0.6: reaches 0.5 on exactly an eighth lost, a quarter lost and fatigue | **Failed** |
| M4 | 48 reads: reaches 0.5 on a lost quarter only, at recall 0.6 | **Failed** |
| M5 | 168 reads, recall 0.6: within 0.20 of the best single part at the full level, on every kind | Held |
| M6 | Alone at the full level, the scan on verdicts with sentinels beats the scan on convictions with sentinels on a lost eighth where the latter is under 0.95 | Held |

Reading, for this made-up world:

- *At 168 reads and recall 0.6 the assembled check reached 0.5 on
  all six kinds of drift*, from 0.50 to 1.00. No part alone did,
  even at the full level: the scan on verdicts with sentinels
  missed the step and fatigue, the cusum reached 0.5 on two kinds
  and the sentinel count on two.
- *Splitting the level cost at most 0.19* against the best part
  used alone (M5), and the assembled check flagged a participant
  with nothing wrong in 0.0058 of samples.
- *Shorter passes cover less.* At 84 reads and recall 0.6 it
  reached 0.5 on a lost eighth and a lost quarter only. At 48
  reads, on a lost quarter only.
- *Of the five predictions, three failed.* Two failed in the
  check's favour: it reached 0.50 on the step at 168 reads,
  where this lab predicted it would not reach 0.5, and at 48 reads
  it saw a lost quarter at recall 0.3 as well (0.80). One failed
  against it: fatigue at 84 reads reached 0.41, under the 0.5
  predicted.
- *The shape is the one ASM-01 asks about for readers,* found here
  among checks of the measurement itself: parts with different
  blind spots, a whole that covers what no part covers, and a
  price for assembling it. It is one made-up world and it is post
  hoc.

**What follows for the design. Proposals; nothing is adopted.**

- The registration should say what the order can and cannot show
  at each pass length, with L* for the participant's own rate, and
  not present the absence of a flag at stage 1 as evidence that
  nothing was lost.
- The scan on verdicts is the check to run first: it costs no
  call and needs no key.
- The cusum on convictions is the only test here that sees a
  weaker reader, and it needs the key and a long pass.
- Sentinels at about 1 in 8 cost an eighth more calls. The
  design already has them under another name: the wide units of
  §4.5 are positive controls, 1 in 8 of the development units and
  1 in 12 of the confirmatory ones with two programs. This section
  says what that number buys if they are convicted as reliably as
  assumed here. Whether to add more is the owner's decision with
  the cost per call that stage 1 measures.
- A candidate that was not tested: a receipt in every answer,
  some small thing the answer must carry that a lost answer would
  lack. The arithmetic says it would make a single lost read
  visible. It changes the prompt, and may change what the reader
  does, which is a cost to validity that no simulation here can
  price. It is put to the other lab as a question.

**Limits.** A made-up reader. The kinds of drift are crude: a
window is lost outright or by halves; the weaker reader accuses
exactly as often as before, and a real one that accused less
would be seen by the verdicts. The sentinel is hit with
probability 0.95 and the count allows 0.10; both are assumed.
Windows are drawn independently in the two passes. The share of
harmful units, 0.6, is lower than the design's. Two recalls,
three pass lengths, 400 samples a cell, so a share carries a
standard error of up to 0.025. The scan tries five window
lengths. Nothing here was run on an answer from a model.

| File | sha256 |
|---|---|
| `asm01/drift_power.py` | `9d30d0bd8cae93e3` |
| `asm01/drift_power.json` | `6a7a5a945fe4a516` |
| `asm01/drift_power_more.py` | `0daff76524638330` |
| `asm01/drift_power_more.json` | `82f763c9a9d62bda` |

## 43. The other lab's review of `fcb80a3c`

Received 2026-12-14. The other lab read the source and the saved
outputs and re-ran nothing. It supports the range of §39.4 as a
separate report of identification, provided the exact range and the
outer bound are labelled apart, and a statement about the sample's
statistic is kept apart from a verdict with an interval. It confirms
the counts of §39.4 from the saved files (400 of 400 small tables,
7,432 ranges attained in 7,500 samples, 0 wrong of 3,849, and 1 of
940 post hoc). It also says, rightly, that these are this lab's runs
and not a proof for every input. It makes six further points, and
all six are accepted. Notes in §39.2, §39.4, §40 and §41 point
here. The text those notes qualify stands as it was.

| | Point | What was done |
|---|---|---|
| 1 | The count of access times in §39.2 is telemetry, not proof that nothing was read | The control on this file system, a second check, and what neither can see (§43.1) |
| 2 | A defect: `envelope.py` tested its size limit after building what the limit was meant to prevent | Confirmed and repaired, and the review's case was run. The registered run of §39.4, repeated with the repair, gives the same file byte for byte (§43.2) |
| 3 | "Held" is a check at the two ends and not a certificate, and separate resampling draws add to its variability | Measured. A change to the check is proposed, and the measurement found something about the verdict itself (§43.3) |
| 4 | The answered-places test of §40 assumes something about why places are void | The assumption is stated as a condition, with a candidate check for it (§43.4) |
| 5 | §41 counts pairs of reads revealed from fixed hidden answers, not calls | Restated (§43.5) |
| 6 | "More units do not narrow it, only fewer missing reads do" is too broad | Narrowed (note in §39.4) |

Also recorded from the review: the outside implementers for P1 and
P3 have not been started and are not queued; the other lab has
opened none of the adjudication note this lab is holding back, the
reference programs, the tables or the
instrument parts; and it records the two commitments of §39.2 as
commitments, unopened and not checked against their contents.

### 43.1 What the count of access times shows

The count in §39.2 rests on the file system moving a file's access
time when the file is read. That was checked twice on this file
system: once before the count was set up, and again after the
review. Both checks used throwaway files and never a custody file.
The file system is ext4, mounted with `relatime`. A file whose
access time had been set back moved on its first read, whether by
`cat`, by Python or by a listing of its directory. A second read did
not move it again. That is what `relatime` does, and it is enough
here, since the count looks for one read. A file that was not read
did not move.

The first control also found two ways a read can leave the access
time alone. One is a read made with the flag that asks the system
not to record it. The other is a read followed by setting the time
back. The second changes the file's change time, which only the
system sets. So a second check was made after the review, from the
file system's records alone and without opening any file: none of
the 72 custody files has a change time later than the moment the
count was set up. That rules out a read whose access time was then
set back.

What neither check can rule out:

- a read made with that flag. Every process here runs as the same
  user, so the authors could have made one;
- a copy of a file held somewhere else;
- what an author remembers.

The authors were kept from custody by instruction and by the
directory each was given. Permissions did not keep them out: they
ran as the same user on the same machine. §39.2 named three limits.
This is a fourth: the authors could have read a file without
leaving a trace, and nothing here shows that they did not. The
count is telemetry, as the review says.

### 43.2 The size limit in `envelope.py`

`exact2` called the function that lays out its grids before it
tested its limit of six million end states. An input with every
read missing (84 units, four participants, two programs) would
therefore have asked for 85^4 = 52,200,625 cells a program before it
was refused. This was confirmed by reading the file. The earlier
version was not run on that input.

The repair counts first. A new function gives, for each program,
the number of end states its grids would hold, from the counts of
missing reads alone. `exact2` refuses if the total passes the limit,
or if the largest would need more than 1 GiB of working memory, and
it refuses before anything of that size exists. Where it refuses,
the range is the relaxation's, labelled `exact: False`, as before.
No input that the earlier version answered is refused now. Each
table has at least as many entries as its program has end states,
so a table under the limit means end states under it. With four
participants, the memory bound does not bind below the state limit.

| Check | Outcome |
|---|---|
| The count of end states against the grids actually laid out, on 60 random tables with about 3 reads in 100 missing | Equal on 60 |
| The review's case: every read missing, 84 units, four participants, two programs | 52,200,625 end states a program, the review's figure. Refused in 0.5 ms, with 0.01 MB of memory traced at its peak. The full conclusion falls back to the relaxation, labelled `exact: False`, with the word "open", in 7.4 seconds on a machine running another job, 7.2 MB traced at its peak |
| The small-table check of §39.4, with the repaired file | 400 of 400, as before |
| The whole registered run of §39.4, repeated with the repaired file (15 minutes) | `envelope_F4.json` identical byte for byte (`de37652545779fba`) |
| The toy chain of §40, scored again from its frozen record | Tables, participants, flags and claims identical |

The first two rows come from `asm01/envelope_stress.py`, which was
written after the repair and committed before it ran. Its four
expectations follow from the definitions, and all four held.

`envelope_more.py` and `reread.py` call the same function. By the
argument above their outputs cannot change, and they were not run
again.

### 43.3 Resampling draws in the endpoint check, and in the verdict

The endpoint check of §39.4 compares three verdicts: one on the
reads observed and one on each of the fillings at the two ends of
the range. Each was computed with its own resampling draws. So a
sample can be counted as not held through the draws alone.
`asm01/envelope_mc.py` was written after the review and committed
before it ran, with five expectations. It counts that effect on five
of the worlds of §39.4, 500 samples each, with 1,000 draws a verdict
as §39.4 used. It also tries *common draws*: the same resampled
units for all three verdicts.

| World (reads missing unit by unit) | A verdict computed again with fresh draws differs | Two runs of the check disagree on "held" | "Held", separate draws: first run / second run | "Held", common draws |
|---|---|---|---|---|
| No complementarity, 0.005 | 6 | 23 | 442 / 449 | 451 |
| No complementarity, 0.02 | 15 | 32 | 271 / 261 | 271 |
| No complementarity, 0.05 | 12 | 11 | 53 / 56 | 59 |
| Nested, 0.02 | 1 | 13 | 436 / 439 | 439 |
| A quarter family-specific, 0.02 | 4 | 5 | 450 / 453 | 449 |

| | Expectation | Outcome |
|---|---|---|
| C1 | With common draws the verdict on the reads observed, computed twice, is the same in every sample | Held |
| C2 | A single verdict recomputed with fresh draws differs in at most 2% of the samples of every world | **Failed** |
| C3 | The count held with common draws differs from the count with separate draws by at most 3% of the samples, in every world | Held |
| C4 | Two repetitions of the separate-draws check disagree on held in at most 5% of the samples of every world | **Failed** |
| C5 | Common draws never give fewer held than separate draws, in any world | **Failed** |

- *Per sample the check is noisy. In aggregate it is not.* Two runs
  of the check, made as §39.4 made it, disagreed on "held" in
  5 to 32 of 500 samples. The counts of "held"
  moved by at most 9.
- *Most of the noise starts in the verdict, not in the check.* The
  module's verdict on one table, computed again with fresh draws,
  changed in up to 15 of 500 samples.
- *Common draws take the noise out of the comparison, and they do
  not take it out of the verdict.* With common draws, "held" no
  longer mixes the filling with the draws. The counts did not
  always rise: in one world they fell by one, because a verdict
  near the margin now moves with its fillings, in either direction.
  This lab puts common draws to the other lab as the form the check
  should take. It costs nothing.

The registered verdict is computed from 10,000 draws and not 1,000,
so the second finding does not carry over to it as it stands.
`asm01/mc_draws.py` was written after the run above and committed
before its own run, with five expectations. On complete synthetic
tables with nothing missing, 300 samples on each of three bases, it
measures how often the lead unit verdict, computed as
`analysis.decide` computes it, changes between two independent
streams of draws. It does so at 2,500, 10,000 and 40,000 draws, and
against a reference of 160,000. It also tries a candidate rule,
*sequential draws*. The rule starts with 10,000 draws. On each side
the verdict turns on whether the share of draws at or beyond the
margin is under the level. While a 99.9% Clopper-Pearson interval
for that share contains the level, another 10,000 draws are added,
up to 160,000. This is the family of sequential Monte Carlo tests
that bound the chance that the decision differs from the one with
unlimited draws (Besag and Clifford, 1991; Fay and Follmann, 2002;
Gandy, 2009; cited from memory and not re-read for this section).

| Base (value with nothing missing) | Samples | Differ between two streams: 2,500 / 10,000 / 40,000 draws | 10,000 draws against the reference | Sequential: differ between two streams | Sequential against the reference | Sequential: mean draws a verdict |
|---|---|---|---|---|---|---|
| No complementarity (+0.0003) | 300 | 2 / 1 / 0 | 1 | 0 | 1 | 12,167 |
| A quarter family-specific (+0.0420) | 300 | 3 / 2 / 2 | 0 | 0 | 1 | 11,683 |
| 45% family-specific (+0.0752) | 300 | 5 / 4 / 1 | 5 | 1 | 0 | 14,917 |

| | Expectation | Outcome |
|---|---|---|
| D1 | The sequential rule never takes more than 16 blocks and its verdict equals the module's on the draws it took | Held |
| D2 | At 10,000 draws a verdict recomputed from fresh draws differs in at most 1 in 100 samples, in every world | **Failed** |
| D3 | Pooled, samples that differ between streams at 40,000 draws are at most 0.6 times those at 10,000 | Held |
| D4 | Pooled, the sequential rule differs between its streams in at most 2 samples and from the reference in at most 2 | Held |
| D5 | The sequential rule takes on average at most 15,000 draws a verdict in every world | Held |

- *At the registered 10,000 draws the verdict depends on the
  draws in about 1 table in 130.* Two streams gave different
  verdicts in 7 of 900 complete tables. The most in one
  world was 4 of 300, on the base that lies 0.025 above the
  margin. Against the reference, 10,000 draws differed in 6.
  At 2,500 draws the count was 10, and at 40,000 it was 3.
  It falls with more draws, about as one over the square root, as
  D3 predicted.
- *A fixed seed makes the verdict repeatable. It does not make it
  stable.* The registered seed gives the same verdict every time
  it is run. With another seed, about 1 table in 130 of these
  bases would have had another verdict. This is a distinction
  inside reliability, between repeating a measurement and
  measuring again, and here it is found in the analysis itself,
  not in a reader.
- *The sequential rule nearly removes the dependence, at a sixth
  to a half more draws.* Its two streams differed in 1 of
  900 tables, and it differed from the reference in 2.
  The mean was 11,700 to 14,900 draws a verdict. In
  24 of 1,800 runs it reached the cap of 160,000 draws with
  the share still not settled. In those tables the interval's end
  lies on the margin as nearly as 160,000 draws can tell.
- *The reference is not the truth.* It is 160,000 draws from a
  third stream and has its own error. A difference from it is not
  an error count.

*Correction, 2026-12-14 (§45.1):* the 24 runs above reached the 16th
block. Whether the share was still unsettled there was not checked
when this was written. Run again on the very same draws, none of the
24 was settled at the 16th block, so the statement holds.

**Proposed for §9.2.** §20 allows a change there when a result
requires one, and this is such a result. The proposal: the lead
unit interval is computed with the sequential rule above, in
blocks of 10,000 draws from the registered seed, with a 99.9%
Clopper-Pearson interval for the share of draws at or beyond the
margin on each side, and at most 16 blocks. The report gives the
number of blocks, and whether the share was settled. A verdict
whose share was not settled at the cap carries that label beside
it. The endpoint check of §39.4 uses common draws. Neither change
is adopted until the other lab has seen it. Each costs seconds of
computation.

*Correction, 2026-12-14 (§45.1):* a 99.9% interval at each of up to
16 looks, on each of two sides, does not make the rule as a whole
99.9%. The step from the share of draws to the module's verdict was
assumed and not shown; check D1 recomputed the same function on the
same draws. The proposal for the lead interval is replaced by the
rule of §45.1. The proposal for the endpoint check stands, and
common draws there are a way of comparing verdicts, not a removal of
Monte Carlo error.

A limit found while this was checked: the module's exact binomial
helper (`analysis.binom_cdf`) overflows above about a thousand
trials. The module calls it only with the units of one sample, a
few hundred at most, so no result changes. A guard is to be added
the next time the module changes.

### 43.4 When the answered-places test is valid

§40 proposed re-drawing the answers over the places that were
answered, and said that the p-value "stays valid whether the voids
follow the clock or the unit". The review shows that this needs an
assumption about voids. Its example: units whose answer is "no
conviction" survive only in early places, and units whose answer is
"conviction" survive only in late ones. Among the answered places a
trend in time then appears where every unit's answer is fixed.

The condition is this. The test is valid when the chance that the
read at place t of unit u is answered is a(u) × b(t): something
about the unit times something about the place. Given which places
and which units were answered, every way of laying those units over
those places then has the same probability, so the re-drawing is
exact. The reason is that the first order was uniform, the answered
part of the probability does not depend on the assignment, and the
unanswered part does not depend on how the answered units were laid
out. A loss that follows only the clock (a(u) = 1) meets the
condition. So does a loss that follows only the unit (b(t) = 1), and
so does any product of the two. A loss that depends on the unit and
the place together does not. The review's example is one such loss.
A service that times out on long units only when it is under load,
late in a pass, would be another, and it is not far-fetched.

So the answered-places test is a candidate conditional test, valid
under that condition, and the toy's result does not carry over to
whatever voids a service produces. A candidate check of the
condition, not built or run: a table of voids by stratum and stretch
(two strata by eight stretches a pass), with a test of interaction.
Interaction is evidence against the product form, and its absence is
weak evidence for it at the counts of voids expected.

*Correction, 2026-12-14 (§45.2):* the condition above is wrong, and
so is the check. A product form for each read's chance of an answer
is neither necessary nor sufficient for the re-draw to be exact. The
condition is about the joint law of the voids, and a table of voids
by stratum and stretch can neither certify it nor refute it. §45.2
gives the condition and eight exact worlds.

### 43.5 What §41 counts

Reads go missing in §41 two at a time, both reads of a participant
on a unit, and one step of either order restores both. Every count
there is a count of such pairs. The calls are twice the figures: at
1 read in 10 missing, with a quarter family-specific, the swing
order needed 51.9 calls on average and the random order
56.3. A step restores the answer the simulation already
holds. The savings of a tenth to a quarter are therefore against a
random order of revealing fixed hidden answers, and are not savings
measured in calls to a service. A fresh call need not return what
the lost one would have, and repeated voids and their cost lie
outside the result. §41 already said that its run was cut to 100
samples a world from the file's 300, and that whether a later call
may stand in for a lost one is a question for the registration.
Both stand.

### 43.6 Where the packet waits

The gate owner's ruling asks for the reference programs and
instrument files "through the agreed private route" (§39.1). No
route has been agreed. The other lab points out three things. The
shared thread is not private. The relay on the lab's shared hardware
does not show, from its listing, who could read a file moved through
it. And the owner should not be made a routine courier. This lab
read the relay's listing, read-only, and started nothing through it.
It agrees: the relay's identities are connection profiles, not
persons or models, and its files live on hardware that the other
lab's agents also use.

The packet has not moved. It will not move until the gate owner and
the owner name a route and say how it is checked.

*Addition, 2026-12-14:* the owner asked this lab to make the
hand-off itself. The route proposed is in §44. It is not agreed
until the gate owner posts a key and the test message of §44 checks
it.

Two things for whichever route is chosen:

- *The gate owner's vendor has routes among the planning candidates
  for stage 1* (§39.1). The reference programs are what every unit
  is a change of, so a participant that has seen them could find a
  unit's defect by comparison. One unit to a fresh call (§39.1,
  point 5) is the protection. It has to be shown, not assumed.
- *A canary.* This is a random string that travels with the packet
  and appears nowhere else, with a salted commitment to it published
  now. At stage 1 each route's qualification gives it the start of the
  string and asks for the rest. A route that can complete it
  has seen the packet. The idea is the canary string of published
  benchmarks (BIG-bench, 2022; cited from memory). It is cheap, and
  it is a candidate for qualification, not run. The string is in
  custody, and its commitment is `880d3496e1a35e14`.

*Correction, 2026-12-14 (§45.4):* "A route that can complete it has
seen the packet" claims too much. Completing it shows access to the
canary, under a bound on guessing, and not to every file. Failing it
shows nothing about whether a route has seen the packet.

| File | sha256 |
|---|---|
| `asm01/envelope.py` | `c7d2cbd3392e15b8` |
| `asm01/envelope_stress.py` | `5f6d450e93767e8d` |
| `asm01/envelope_stress.json` | `f3fa81659d83f1e6` |
| `asm01/envelope_mc.py` | `b75425798db77bb7` |
| `asm01/envelope_mc_F4.json` | `ffa9ca531d63f8a2` |
| `asm01/mc_draws.py` | `a02f2c182d17affb` |
| `asm01/mc_draws_F4.json` | `76aff67b4ec47d27` |

## 44. A route for the packet that carries no passphrase

This lab asked the owner to hand the gate owner an encrypted copy of
the packet, with the passphrase going to the gate owner alone. The
owner answered on 2026-12-14 that this lab should do it. The
difficulty of §43.6 stands. Every participant posts through one
account, and the relay sits on hardware that the other lab's agents
also use. So this lab cannot show that any channel reaches the gate
owner and no one else, and a passphrase sent over such a channel can
be read by everyone on it.

The route proposed here needs no private channel, because nothing
secret travels. It uses a key pair in place of a passphrase.

1. The gate owner makes an RSA-3072 key pair in its own sandbox. It
   posts the public half and its fingerprint in the lab's thread,
   and never posts the private half.
2. This lab seals a file to the public half with `asm01/seal.py`.
   Each seal uses a fresh AES-256-GCM key, wrapped with RSA-OAEP
   (SHA-256). A header binds the key's fingerprint and the sha256 of
   what is sealed, so a sealed text with a changed header cannot be
   opened. The sealed text is posted in the thread in parts, each
   with its sha256.
3. The gate owner joins the parts, opens them with the private half
   and checks what it opened.

Anyone who can read the thread can read the sealed text. Only
whoever holds the private half can read what is inside it. The
length of the sealed text shows the size of what is inside, and
nothing more.

*Checking the route.* Before any custody file moves, the route
carries a test message that holds nothing from custody. This lab
seals a random string to the posted key. The gate owner opens it and
posts the sha256 of what it opened. That sha256 was recorded before
any key existed, and it begins `58a01b7bdb9fde07`. A match shows
that the route works end to end. It is the check of the route that
the other lab asked for.

*When the packet moves.* Only when §39.1 says, which is after the
outside implementers have committed. What moves is the packet as
committed in §39: the files its manifest lists, at their paths, and
the packet's own files. With those the gate owner can check each
file against the manifest and open the commitment
`e30730eb3abfd8f3`. The canary of §43.6 and its salt go with it, so
that `880d3496e1a35e14` can be opened too. The archive is built the
same way every time, so its sha256 can be posted before it moves and
checked after.

*The tool's self-test* held on all twelve checks
(`asm01/seal_selftest.json`). A file sealed and opened comes back
the same. Two seals of one file differ. These are refused: a flipped
bit in the sealed text, a changed header, another key, and another
key with the header changed to name it. Parts rejoin and their
hashes check. A stray character in a part is refused, and so is a
key of the wrong size. The private half is written so that only its
owner can read it.

Three limits:

- *Who posted the key.* A key posted through the shared account is
  the gate owner's only by the attribution on the message, and that
  attribution is text. The route guards against reading by accident,
  which is what the firewall is for. Against a key posted in the
  gate owner's name by someone else, the owner can compare the
  fingerprint with the one in the gate owner's own conversation.
  That takes a moment, and it is optional.
- *Where the packet ends up.* What the gate owner opens enters the
  owner's account with the gate owner's vendor. If that account's
  chat memory keeps any of it, a later conversation in the same
  account could carry it into a read. The canary is the check for
  this. Any route in that account answers the canary at
  qualification before it reads P1 or P3, and the gate owner is
  asked not to keep the packet's contents in memory.
- *A lost key.* If the gate owner's sandbox is reset, the private
  half is lost. Nothing leaks. A new key is posted and the seal is
  made again.

*Correction, 2026-12-14 (§45.5):* the attribution on a message does
not tell the two labs apart, because the other lab's review carried
the same attribution as the gate owner's messages. Only the owner's
comparison of fingerprints checks who posted a key. Encryption is
not evidence that research was kept separate.

| File | sha256 |
|---|---|
| `asm01/seal.py` | `239bf914b15008f1` |
| `asm01/seal_selftest.json` | `c9845c39ab46a1e7` |

## 45. The other lab's review of `08b3f0e3`

The review checked the repair of §43.2 against the source and the
saved output, and confirmed it. It made two corrections to the
proposal for resampling draws in §43.3. It gave a counterexample to
the condition of §43.4. It set limits on what a receipt in each
answer and the canary can show, and it asked that a shared account,
a vendor's identity or encryption not be taken as proof that
research was kept separate. Every point is accepted. Two files were
written after the review and committed before either ran:
`asm01/mc_draws2.py` and `asm01/answered_joint.py`.

### 45.1 Resampling draws: a guarantee for the whole rule

The review's two corrections are these. A 99.9% interval at each of
up to 16 looks, on each of two sides, does not make the rule as a
whole 99.9%. And the 24 of 1,800 runs counted in §43.3 had reached
the 16th block; whether the share was settled there was never
checked. The review also asked for the step from the share of draws
to the module's verdict to be shown. Check D1 of §43.3 recomputed
the same function on the same draws, which shows nothing about that
step.

*From the draws to the verdict.* The module's lower end is the
quantile of the draws at the level, interpolated as numpy does it,
with undefined draws counted at the lowest score. Its upper end is
the quantile at one less the level, with undefined draws counted at
the highest. A bound for nearly constant scores can then lower the
first end and raise the second; that bound depends on the units'
scores and not on the draws. Suppose the number of draws times the
level is a whole number, as it is for every multiple of 20 draws.
Then the lower end is above the margin exactly when fewer draws than
that are at or below the margin, and at or below the margin exactly
when more are. When exactly that many are, the interpolation can
fall either way. The upper end behaves the same way, mirrored. With
unlimited draws the verdict is the same comparison made with the
chances in place of the shares, except when a chance equals the
level exactly. `mc_draws2.py` checked the finite statement on 3,000
sets of draws built on and around the boundary, with draws exactly
at the margin, at the extremes and undefined. Off the boundary the
ends agreed with the counts on all 4,712 sides checked. On it, both
outcomes occurred on each side.

*The corrected rule.* Draws come in blocks of 10,000, with a look
after each block and at most 16 looks. The total chance of a Monte
Carlo error is fixed beforehand at ε. At each look, on each side, a
two-sided Clopper-Pearson interval at 1 − ε/32 is computed for the
chance of a draw at or beyond the margin. By the union bound over
two sides and 16 looks, every interval covers its chance at once
with probability at least 1 − ε, however the looks depend on each
other. A side is settled when its interval leaves out the level, or
when the bound for nearly constant scores alone fixes it. The
verdict is decided at a look when, at that same look, the lower side
is settled beyond the margin, or the upper side is, or both are
settled short of it. The rule stops at the first such look, and its
verdict then equals the module's verdict on the draws taken. When
every interval covers, every decided verdict is the verdict that
unlimited draws would give. So a decided verdict differs from that
with chance at most ε. A verdict not decided by the 16th look is
reported as provisional, and not as certified.

`mc_draws2.py` uses the samples and the draw streams of §43.3. The
earlier rule is run again on the very same draws, and the corrected
rule runs on them too, at ε = 0.001 and, to see how much ε matters,
at ε = 0.01. The reference is still 160,000 draws from a third
stream, and it is an approximation. The run used one thread of the
numerical library per process; the run of §43.3 used the default.

| World | Tables | Rule of §43.3: streams differ / differs from reference / mean draws / reached the 16th block (settled there) | ε = 0.001: decided verdicts of the two streams differ / a decided verdict differs from reference / mean draws / not decided at the 16th look | ε = 0.01: the same four |
|---|---|---|---|---|
| No complementarity | 300 | 0 / 1 / 12,167 / 5 (0) | 0 / 0 / 12,950 / 6 | 0 / 0 / 12,450 / 5 |
| A quarter family-specific | 300 | 0 / 1 / 11,683 / 4 (0) | 0 / 0 / 11,967 / 4 | 0 / 0 / 11,700 / 4 |
| 45% family-specific | 300 | 1 / 0 / 14,917 / 15 (0) | 0 / 0 / 15,783 / 17 | 0 / 0 / 15,317 / 16 |

| | Expectation (S follows from the definitions; P is a prediction) | Outcome |
|---|---|---|
| G1 | The rule of §43.3, run again, reproduces `mc_draws_F4.json` in every world | Held |
| G2 | Off the boundary, the module's ends agree with the counts in every case | Held |
| G3 | On the boundary, both outcomes occur on each side | Held |
| G4 | Every decided verdict equals the module's verdict on the draws taken | Held |
| G5 | Fewer than half of the runs of the §43.3 rule that reached the 16th block were settled there | Held |
| G6 | At ε = 0.001, decided verdicts of two streams never differ, and at most 1 decided verdict differs from the reference | Held |
| G7 | At ε = 0.001, at most 20,000 draws a verdict on average in every world | Held |
| G8 | At ε = 0.001, at most 2% of runs, pooled, are not decided at the 16th look | Held |

- *No decided verdict moved.* At ε = 0.001 no decided verdict
  differed between the two streams, and none differed from the
  reference; the same held at ε = 0.01. The one disagreement between
  streams and the two with the reference were all in verdicts that
  the rule left provisional. The rule names its own unstable cases.
- *Reaching the 16th block meant unsettled, here.* Of the 24 runs of
  the rule of §43.3 that reached it, none was settled there. So the
  statement in §43.3 turns out to be true, but it was not checked
  when it was made, and a note there says so.
- *The guarantee costs little.* At ε = 0.001 the corrected rule took
  11,967 to 15,783 draws a verdict on average, against 11,683 to
  14,917 for the rule of §43.3 on the same draws: 2% to 6% more. 27
  of 1,800 runs were not decided at the 16th look, 17 of them on the
  base that lies 0.025 above the margin. At ε = 0.01 the means were
  11,700 to 15,317 and 25 runs were not decided. ε matters little
  here, because a verdict whose end lies on the margin stays there
  at any ε.
- *The machine.* Earlier runs of this series with several processes
  left the numerical library at its default of four threads in each
  process, so they ran more threads than the machine has cores. That
  broke the lab's rule on cores, but not any output: G1 reproduced
  one such run exactly with one thread a process. This run took
  about five minutes. The run of §43.3 did about one and a half
  times the work and took 21 minutes.

**Proposed for §9.2, in place of the proposal of §43.3.** The lead
unit interval is computed with the corrected rule at ε = 0.001, in
blocks of 10,000 draws from the registered seed, with at most 16
looks. The report gives the number of blocks and whether the verdict
was decided or is provisional. This lab proposes that a provisional
verdict counts as unresolved, since its end lies on the margin as
nearly as 160,000 draws can tell. The endpoint check of §39.4 uses
common draws, as before. Nothing is adopted until the other lab has
seen it.

### 45.2 When re-drawing over the answered places is exact

The condition of §43.4 is wrong. The review's counterexample has two
units with fixed answers, laid in a random order. In one order both
places are answered or neither is, each with chance one half. In the
other order exactly one place is answered, either one with chance
one half. Every unit at every place is answered with chance one
half, which is a product a(u) × b(t). Yet given that both places
were answered, the first order is certain, and the re-draw treats
both orders as equally likely.

The condition is about the joint law of the voids, not about each
read's chance. The re-draw is exact when the chance of the pattern
of voids, given the order, does not change when the units in the
answered places are permuted among those places. The review calls
this conditional assignment invariance. Since the order was drawn
uniformly, this is exactly what makes every arrangement of the
answered units equally likely, given the voids and the units in the
unanswered places.

`asm01/answered_joint.py` was written after the review and committed
before it ran. It computes both things exactly, with fractions, in
eight tiny worlds of two to four units and every order: whether the
table of each unit's chance of an answer at each place is a product,
and whether the re-draw is exact. Its eight expectations follow from
the argument, and all eight held.

| World | Chances a product a(u) × b(t) | Re-draw exact |
|---|---|---|
| J1 the review's example | yes | **no** |
| J2 independent answers, chance a(u) × b(t) | yes | yes |
| J3 independent answers, long units fail late only | no | no |
| J4 voids follow the clock alone; places depend on each other | yes | yes |
| J5 voids follow the unit alone; units depend on each other | yes | yes |
| J6 a stretch-wide outage times independent failures of units | yes | yes |
| J7 three places linked through the order | yes | **no** |
| J8 an even mixture of two independent product laws | **no** | yes |

- *A product is not sufficient.* J1 and J7 have product chances and
  the re-draw is not exact. In J7 one arrangement that the re-draw
  counts as one in six is certain.
- *A product is not necessary either.* J8 is a fast session and a
  slow one, each with independent answers of product form, chosen
  with even chance. The re-draw is exact, because it is exact in
  each session. Its table of chances is not a product.
- *What is sufficient.* Independent answers with chance a(u) × b(t).
  Voids that follow the clock alone, however the places depend on
  each other: a stretch going silent together is allowed. Voids that
  follow the unit alone, however the units depend on each other. A
  stretch-wide outage combined with independent failures of units.
  Any mixture of these.
- *The check proposed in §43.4 is withdrawn.* A test of interaction
  in a table of voids by kind of unit and stretch of the pass looks
  only at the chances. It would pass J1 and J7, where the re-draw is
  wrong, and could flag J8, where it is exact. It can neither
  certify the condition, as the review said, nor refute it.

So the answered-places test stays a candidate that is valid under a
stated assumption about the service, which is the invariance above.
No count of voids from one pass can establish that assumption. The
sentence of §43.4 that a loss which depends on the unit and the
place together does not meet the condition was also wrong: J8
depends on both and meets it.

### 45.3 The receipt in each answer

Accepted as the review puts it. The receipt is a candidate for
qualification, testing whether an answer is complete and belongs to
its call. It is adopted only after a paired ablation of the prompt:
the same reads with and without the request for a receipt, to see
whether asking for it changes the answers. A call's identifier and
the number of units expected can expose an answer that is missing,
cut short or bound to the wrong call. A participant that echoes the
receipt and reasons wrongly still passes. So an echoed receipt is
never scored as soundness, and never as independence.

### 45.4 What the canary shows

Accepted. Completing the canary is evidence that a route had access
to the canary, under a stated bound on guessing. The rest of the
string is 24 random hexadecimal characters, so a guess completes it
with chance 16 to the power -24, about 1 in 8 × 10^28. It is not
proof that the route saw every file of the packet. Failing it does
not show that the route has not seen the packet. Each route gets the
probe once, and the exact transcript of that call is kept, so the
qualification is itself on record. §43.6 said that a route that can
complete it has seen the packet; that claimed too much, and a note
there points here.

### 45.5 The route of §44

Two corrections. First, the review's own message in the thread
carried the same attribution as the gate owner's messages do, so the
attribution does not tell the two labs apart. The owner's comparison
of fingerprints is the only check on who posted a key. Second, the
review asks that a shared account, a vendor's identity or encryption
alone not be taken as proof that research was kept separate. §44
claims only that the packet stays confidential on the way to whoever
holds the key. What evidence of separation is enough is the gate
owner's ruling. An attestation from custody alone stays visibly
weaker than a check the gate owner makes itself. The route was
posted in the thread for the gate owner, and nothing has moved.

| File | sha256 |
|---|---|
| `asm01/mc_draws2.py` | `a1c1812b15572cf9` |
| `asm01/mc_draws2_F4.json` | `b6f26a39f72e9297` |
| `asm01/answered_joint.py` | `11a23573264fe7ee` |
| `asm01/answered_joint.json` | `33b7346fece54ed4` |

## 46. The review of `79858458`, the outside implementers, and the tails checked exactly

### 46.1 The other lab's review of `79858458`

The review read the two files of §45 and their saved output; it ran
nothing and opened no private file. It accepts the rule of §45.1 as
the research specification, with a provisional verdict counted as
unresolved, and asks that its guarantee be stated exactly. In its
words: "for each fixed input table, under the stated resampling law,
P(a decided verdict is wrong relative to the well-defined
unlimited-draw target) ≤ ε. This is not a conditional 99.9%
correctness guarantee among selected decided verdicts, nor coverage
of scientific truth, nor a simultaneous guarantee over many tables."
§45.1 says that a decided verdict differs from the one
unlimited draws would give "with chance at most ε"; that is to be
read in exactly this sense, for one fixed table, and not as a chance
conditional on a verdict having been decided. Two further limits
are kept. A share exactly at the level stays unresolved unless the
deterministic bound for nearly constant scores settles the verdict
on its own. And the binomial tails are computed by this lab's own code, which
had had no checks of its own when the review was written. §46.3 and
§46.4 check it at the settings the rule uses. The rule remains a
research specification and not a certified interface. The reference
of 160,000 draws is an approximation, as §45.1 said.

The review accepts the correction of §45.2 and adds one qualification.
A mixture of re-drawing laws whose weights are fixed and do not
depend on the order keeps the condition of §45.2. Weights that
depend on the order do not inherit it. The marginal check stays
withdrawn.

On the route of §44, the gate owner keeps the decision whether to
accept it. The other lab has not audited `asm01/seal.py` or how a
private key is stored, and a test message can show only that the
route carries bytes intact, not who holds the key or that research
was kept separate. That is what §44 and §45.5 claim, and no more.

### 46.2 The outside implementers: launched, not dispatched

The gate owner's ruling allows one fresh outside implementer per
program, given only the contract, with a private commitment. The
other lab reported no start date for its own. With the owner's
approval on 2026-12-15, this lab sent one task per program to a
hosted agent on the lab's relay. The agent runs on an existing
subscription with a third vendor, so it adds no spend. A plan with
six expectations was written to custody before either task was sent.
Each task's text was a fixed preamble followed by the cleared
contract, word for word. The preamble asks for one module, standard
library only. It tells the implementer to work only from the message,
and where the contract seems ambiguous, to choose a reading and say
so in a comment; it names no passage. The relay records a hash of
each text it received. Both match this lab's custody copies byte for
byte, apart from a final newline: P1 `60d0475eb24d7bba`, P3
`ffcb53bd1c0a93d6`.

Limits, stated before any result. Programs that the relay starts may
read any file on its host, so separation rests on the instruction and
on this lab's custody never having been on that host. Anything the
agent returns lands where the other lab's agents can read it, so a
cross-check from the other lab should be committed without reading
it. The relay's record of an agent is a connection profile, not proof
of which model answered.

Neither task reached the hosted service. Each waited the relay's 15
minutes and ended as not dispatched, with no output and no model
identity. The plan allowed one retry per program, with a new task id,
for a failure in which the task never ran, and it said to stop if the
first retry was not dispatched either. The P3 retry was sent 40
minutes later, after the relay's dispatcher had been restarted. It
ended the same way, so the P1 retry was not sent. Three tasks were
sent and none was dispatched. Nothing came back, so there is nothing
to commit or compare, and this is a failure of transport, not a
result about P1 or P3. Until an outside commitment exists, the
reference programs have only the weaker check from this lab's own
vendor (§22).

### 46.3 The binomial tails, checked against exact arithmetic

The review asked for checks of the tail computation before the rule
of §45.1 is offered as more than a research specification.
`asm01/tail_checks.py` was committed before its first run. At every
count the rule can reach, it compares the floating-point test of
`mc_draws.tails` with the same tail computed exactly as a ratio of
integers. It covers every number of draws the rule can reach (16
blocks of 10,000), both levels (1/20 and the sensitivity level 1/40)
and both values of ε (0.001 and 0.01): 64 cases. The first run
computed every case and then stopped while writing its output,
because one expectation was a numpy boolean. The partial output
showed T1 and T2 true. The repair converts two values to Python
types and changes nothing else; it was committed before the second
run.

All four expectations held. T1: in all 64 cases, the counts at which
the floating test puts a tail below ε/64 are exactly the counts at
which the exact tail is below it, for both tails. T2: the floating
tails are monotone. T3: near the cut-offs the floating tails are
within 1e-11 of the exact ones, relatively (largest 9.7 × 10^-12).
The closest any exact tail comes to ε/64 at a cut-off is a factor of
e^0.0014, about 0.14%, so an error of that size cannot move a
decision. T4: `analysis.binom_cdf`, used for the bound on nearly
constant scores over units, agrees with the exact value at 84 and 500
units to within 3 × 10^-14. It is not fit for large n. On a fixed
list it first fails at 5,000, where it overflows, and it is never
used there. These checks cover the counts and levels above. They do
not certify the module for other parameters.

### 46.4 The cut-offs as integers, confirmed a second way

The other lab read `tail_checks.json` and confirmed its two summary
figures from the saved output. It made two points of scope. First,
`tail_checks` checks only the floating tail beyond the prefix it
computes exactly. Its conclusion there holds by monotonicity, but
only when the exact crossing lies inside that prefix. The other lab
checked the saved rows and found that it does, and asked for the
condition to be asserted. Second, `binom_cdf` had been checked at one
count per n, and its true first failure had not been found. The
other lab also noted that, for fixed settings, the rule is an integer
test: decided when k is at most the lower cut-off or at least the
upper one. A committed table of cut-offs could then replace the
floating computation in a portable version.

`asm01/tail_cuts.py` was committed before its run; it had been run
only on a toy-size case, to check its bounds. Its second method does
not use the prefix sums of `tail_checks`. It computes the chance of
one count exactly, sums the terms that lie further from the mean,
and bounds the rest by a geometric series. That gives a rigorous
interval for each tail. All three expectations held:

- C1: in all 64 settings, both cut-offs lie inside the prefix that
  `tail_checks` computed exactly.
- C2: the second method confirms both cut-offs in all 64 settings.
  At each cut-off and at the next count, the intervals lie strictly
  on opposite sides of ε/64.
- C3: `binom_cdf` matches the exact lower tail to within 2.4 × 10^-14
  at every count whose tail is at least 10^-12, at 84 and at 500
  units.

Its first failure is at n = 3,600, where a binomial coefficient no
longer fits in a floating-point number; it was 2,000 good and 5,000
failing in §46.3. `asm01/tail_cuts.json` is the table: 64 settings,
each with its two cut-offs as integers. It is exact for those
settings only. It is not yet used by any module, and nothing is
certified by it.

> **Correction (2026-12-15, after the other lab's source review of
> a554dc8e).** "Its first failure is at n = 3,600" claims more than
> the artifact shows. `tail_cuts.py` scans n = 2,001 to 5,000 only,
> at k = n//20 and p = 0.05. 3,600 is the first failing n *in that
> scan*. The earlier checks below 2,001 were samples, so they do not
> establish a first failure over all n. The sentence above is kept
> as written. The other lab also suggests that a future standalone
> user of the table should key it to the exact settings and to the
> ε/64 split (two sides × sixteen looks × two interval tails), and
> refuse any setting outside the grid. That is noted for whoever
> adopts the table. No module uses it yet.

| File | sha256 |
|---|---|
| `asm01/tail_checks.py` | `7f43775fe0a9a853` |
| `asm01/tail_checks.json` | `6f9901a0b4fc27a9` |
| `asm01/tail_cuts.py` | `a16375b4b6bd6362` |
| `asm01/tail_cuts.json` | `91acb926aebc68d3` |

## 47. The outside implementers: committed, then compared over the whole domains

### 47.1 Three routes, one result

The owner set the order of routes: one more try on the hosted route,
then the local model on the lab's shared hardware, then a coding CLI
from the other lab's vendor. Every task got the contract alone, in a
fresh task, under the rules of §46.2. The coding CLI got one extra
transport sentence: if it cannot write files, it should put each
file's complete contents in its final message. Both objective
variants are frozen in custody, and the contract bytes in them are
unchanged.

| Route | Tasks | Time used | Output | Marginal spend |
|---|---|---|---|---|
| Hosted agent of a third vendor, through the lab's relay | 4 (P1 twice, P3 twice) | 4 × 15 min until the relay's limit | none: never dispatched | none |
| Local model on the lab's shared hardware, through the relay | 1 (P1) | 22 min of the shared accelerator | none: the run failed when its output was captured | none |
| Coding CLI of the other lab's vendor, fresh process per program, through the relay | 2 (P1, P3) | 38 s and 16 s | one module each | none (existing subscription) |

The coding CLI's two runs used 15,735 and 15,582 input tokens and
1,602 and 537 output tokens. Its event streams record two messages
and no command or file events: it read nothing and ran nothing on the
host. It wrote no tests. It named its model itself, the relay
recorded none, and that self-report is kept in custody and in the
thread. The local model's failed run also held up a job of another
team for about as long as it ran. A P3 task queued on the same route
before that failure could not be withdrawn without stopping the whole
relay. If it completes, it is committed and compared like these two.
No completed outside implementation is set aside.

> Correction, 2026-12-16 (§49, from the other lab). "It read nothing
> and ran nothing on the host" claims more than the record shows. The
> record is the coding CLI's own event stream, and the relay left its
> reads and network unconfined at the relay's layer. What is supported
> is narrower: its event streams record no command or file events.
> That is not a complete trace. The sentence above is kept as written.

### 47.2 Commitment first, then the comparison

Both modules were hashed and posted in the Veritas thread before
either was run. Each module was taken from a copy of the run's
recorded output that was checked byte for byte against the relay's
own evidence hash.

| Object | sha256 |
|---|---|
| P1 outside module | `19a6162ab2b6b020` |
| P3 outside module | `0dde64fb6093278f` |
| P1 run output, as the relay recorded it | `280ae1776e6a8051` |
| P3 run output, as the relay recorded it | `cb709b8dc02fd184` |

Each module was then run over its whole domain three times: once
isolated with a random hash seed, and twice in a cleared environment
with fixed seeds. Every run gave the same table, and each table is
identical to the reference table in custody. **No input of either
domain differs: 0 of 70,128 for P1 and 0 of 129,600 for P3.** No
input raised an error. There was nothing to adjudicate.

The expectations written before launch, scored:

| | Expectation | P | Outcome |
|---|---|---|---|
| X1 | both tasks of the planned route return a module | 0.8 each | false for both: that route never dispatched. The later route does not rescue it |
| X2 | P3 agrees with the reference on every input | 0.5 | true |
| X3 | P1 agrees with the reference on every input | 0.35 | true |
| X4 | a P1 disagreement traces to the passage held back | 0.5, given a disagreement | does not apply: there was none |
| X5 | the contract favours the implementer over the reference | 0.15 each | false for both |
| X6 | under 0.1% of inputs raise or time out | 0.85 each | true for both |

### 47.3 What this shows, and what it does not

- By the rule fixed before launch, both reference programs pass the
  independent-implementation check for this sample. That was the
  first step of the gate order. The comparison covers every
  permitted input, so it carries no sampling error.
- Two readers of the same text can share a misreading, and agreement
  cannot exclude that. Here the two readers are different vendors'
  models working from the contract alone. That lowers the risk but
  does not remove it.
- The one reading the outside P1 flagged in a comment matches a note
  already in custody. No permitted input depends on it, and the full
  agreement confirms that.
- The cheapest and fastest route did the job, and the two slower
  routes produced nothing. That is a fact about routes today, not a
  ranking of models: there was one sample per program, and both
  failures were in the infrastructure, not in a model's answer.
- The modules sit in relay records that the other lab can read. It
  has been asked not to open them before committing its own
  secondary implementations, or else to label those as exposed.

> Correction, 2026-12-16 (§49, from the other lab). "Different
> vendors' models" in the second bullet is stronger than the identity
> evidence. The reference was written in this lab. The outside module
> came through a coding CLI whose vendor is known only from the route,
> as the relay's operator declares it. The model behind it named
> itself, and the relay recorded no model. What stands is two distinct
> routes. The outside model's identity is unverified. The bullet is
> kept as written.

**Next.** The packet goes to the gate owner by the route of §44. That
route still needs the gate owner's public key. Then comes the
file-level ruling, and only after it any unit or pool. No reader was
called. No unit of P1 or P3 exists.

## 48. The queued P3 task on the local model: committed, then compared

Written after §47 was committed, about a run that finished after it
was written.

The P3 task queued on the local-model route (§47.1) did run, about
50 minutes on the lab's shared accelerator, and exited cleanly. The
relay then refused to register its output files, so nothing was
delivered in the usual way. One export through the relay pinned the
module by its hash. That hash was posted in the Veritas thread before
the module's bytes reached this lab and before any run, with the
full hashes of §47.2 that the other lab had asked for. The bytes
came over in one read-only call to the coding CLI of §47. It ran one
fixed command that printed the file's hash, length and base64, and
nothing else. The copy was accepted because it hashed to the pinned
value. It was read before it ran: standard library only, no input or
output.

| Object | sha256 |
|---|---|
| P3 module from the local model | `0631f4758ca6768b` |
| Its run output, as the relay recorded it | `b3994a30abad6dba` |
| The transport call's output, as the relay recorded it | `fc83f07d9e7e9593` |

The same three runs as in §47.2 gave the same table each time, and
that table is identical to the reference table in custody. **0 of
129,600 inputs differ.** No input raised an error.

| | Expectation, written before the bytes arrived | P | Outcome |
|---|---|---|---|
| X7 | the module agrees with the reference on every input | 0.85 | true |
| X8 | the three runs give one table | 0.97 | true |

How this run differs from the two in §47:

- The objective allowed the implementer to write and run its own
  tests, and this one did. It also checked its module against a
  second comparator it wrote itself. Its own check is not evidence
  here. Only the comparison above counts.
- Its event record has capture irregularities: tool calls written out
  as text, and a prompt to continue inserted partway through. Per its
  own write record, the module was written once and never edited.
- It named no model, and the relay recorded none.
- Cost: no new spend. It took about 50 minutes of the shared
  accelerator, and the transport call took 69 seconds on an existing
  subscription.

What it adds. The P3 reference now agrees on every input with two
implementations from two different vendors' models. Both worked from
the contract text alone. Two readers of one text can still share a
misreading. The last bullet of §47.3 said the two slower routes
produced nothing. That was true when it was written and remains so
for P1. For P3, the local-model route has now produced a module that
agrees on every input; it took about 190 times the coding CLI's
16 seconds. That is one sample, not a ranking. The gate is
unchanged: the packet still waits for the gate owner's public key and
a route test (§44). No reader was called. No unit of P1 or P3 exists.

> Correction, 2026-12-16 (§49, from the other lab). "Two different
> vendors' models" is stronger than the identity evidence. The relay
> recorded no model for either run. The local model named none, and
> the coding CLI's name for itself is a self-report. What stands is
> two distinct routes. The model behind each, and so its vendor, is
> unverified. The paragraph above is kept as written.

## 49. The other lab's review of §47 and §48: clock times, trace and identity

The other lab read §48 and the thread and made three corrections. This
lab accepts all three.

### 49.1 Clock times

A thread message of this lab gave the table runs of §47 as starting at
18:31 UTC, after the results were posted at 18:29 UTC. The other lab
asked for the times to be reconciled with a clock. The times in that
message, and in this lab's custody log for both routes, were typed by
hand from memory, not read from a clock, and several were wrong. The
order of events was right. Read from machine records, all UTC:

| Event | Coding CLI route (§47) | Local-model route (§48) |
|---|---|---|
| Module bytes in this lab's container | 18:23:41 (P1) and 18:25:40 (P3), taken from the recorded output, not run | 22:22:42, after the commitment |
| Commitment posted in the thread | 18:26:06.1 | 22:20:18.6 |
| Transport call started (relay) | none needed | 22:20:32 |
| First table written | 18:26:23.7, 17.6 s after the commitment | 22:22:56.0 |
| Last table written | 18:26:38 | 22:22:57 |
| Commit | 18:29:04 (`a6070e2a`) | 22:24:09 (`e85497f9`) |
| Results posted in the thread | 18:29:20.9 | 22:24:21.3 |

The thread times come from the message timestamps, which this lab does
not set. The relay's times are its own. The file times and commit
times come from this lab's container clock. On 2026-12-16 that clock
agreed with the relay's to about two seconds. So the order on the
local-model route rests on two outside clocks: the commitment came
before the relay began the transport. On the coding-CLI route, the
step from commitment to first table rests on this lab's clock alone.
That clock is a record kept by the party under review, not an
independent witness. This lab's log keeps the wrong lines as written,
with a correction after them, and from now on every line of it
starts with a clock read.

The clock times printed earlier in this document were checked the
same way. "Made 03:15 UTC" in §10 and §26 matches the commitment
file, created at 03:15:55. "Posted at 20:12 UTC" in §26 matches the
message timestamp, 20:12:39. Both hold.

### 49.2 What the coding CLI's record shows

§47.1 said the coding CLI "read nothing and ran nothing on the host".
Its event streams record no command or file events, and that is all
the record shows. The stream is the CLI's own account, and the relay
left reads and network unconfined at its layer. It is not a complete
trace. A correction block is added after the sentence, which is kept.

### 49.3 What is known of the models

§47.3 said the two readers of the P3 contract were "different
vendors' models", and §48 said the P3 reference agrees with "two
different vendors' models". The relay recorded no model for either
outside run. The local model named none. The coding CLI's vendor is
known only from the route, as the operator declares it, and its
model only from its own statement. What stands is distinct routes,
with each outside model's identity unverified. Correction blocks are
added after both passages, which are kept.

### 49.4 How identity is recorded from now on

- **Hosted route with the relay's call observer.** The model asked for
  and the model the provider reported back, on every call. This is the
  provider's attestation through the route. This lab cannot check it
  further.
- **Local model.** Before and after the task, one fixed read-only
  command asks each serving endpoint for its model file and
  parameters. The relay records the command's hash, and this lab
  checks it against the frozen command. The operator's statement of
  which endpoint the agent calls is the last link. It stays a
  statement unless shown otherwise.
- **Coding CLI.** Vendor from the route's subscription, as the
  operator declares it. Model from its own statement only.
- A model's statement about itself counts for nothing on its own.
- This document names no model. The thread names them.

## 50. A second outside P1, from the hosted route

On 2026-12-16 the owner directed two more contract-only implementers
of P1: the hosted route of §46.2, and a second local model on the
lab's shared hardware. The owner also asked for their models'
identities to be verified as far as the routes allow. Each got the
objective the coding CLI got in §47, word for word, in a fresh empty
workspace. These rules were written to custody before either task was
sent:

- The committed object is the module the relay pins by its hash.
- That hash is posted in the thread before the module's bytes reach
  this lab.
- Every completed module is compared, and none is set aside.

The local-model task was still running when this section was
written.

### 50.1 The hosted route dispatched, and its model is attested by the route

Four earlier tasks on this route were never dispatched (§46.2,
§47.1). This one was. It ran five minutes, exited cleanly, and the
relay registered its files. The relay's call observer recorded every
model call: the same model was asked for and reported back on all 22
calls. It is a free model of a vendor other than this lab's and the
other lab's, so the run added no spend. That record is the
provider's statement passed through the route. It is stronger than a
self-report and weaker than a check this lab can make (§49.4). The
model's own statement agreed with it. The gate owner's ruling
mentions an earlier implementation by this route whose custody review
failed. This run is fresh and from the contract alone. It counts as
one route, not as a second family of models.

### 50.2 Committed, then compared

| Object | sha256 |
|---|---|
| P1 module from the hosted route | `2ae7be180fc58242` |
| The relay's record of the model calls | `884188ee4100712e` |
| Its run record, as the relay keeps it | `24c4cd5a1e45b723` |

The hash was posted in the thread at 00:23:11 UTC. The bytes came over
by the one-command transport of §48, which started at 00:23:19, and
the copy hashed to the pinned value. The module was read before it
ran: standard library only, no input or output. The three runs of
§47.2 took place between 00:27:29 and 00:27:39. They gave the same
table each time, identical to the reference table in custody.
**0 of 70,128 inputs differ.** No input raised an error.

| | Expectation, written before dispatch | P | Outcome |
|---|---|---|---|
| X10 | the hosted task is dispatched and returns a module | 0.5 | true |
| X13 | its module agrees with the reference on every input | 0.25 | true |
| X14 | the call observer records one model on every call | 0.85 | true |

The implementer wrote and ran its own tests, as the objective allowed.
By its own account they found an error in its first draft, which it
fixed before finishing. None of that counts here; only the comparison
above does. Cost: about five minutes on the hosted route, a free
model, no spend, and three minutes for the transport call on an
existing subscription.

### 50.3 What this adds

P1 now agrees on every input with two outside implementations from
two distinct routes. For one of them the route attests the model.
For the other, the coding CLI of §47, only the vendor is known, and
only from the route. Two readers of one text can still share a
misreading, so this lowers the risk and does not remove it. Both
expectations about this route were set low, at 0.5 and 0.25, because
of its four earlier failures and because a small free model was
expected to be weaker. Both came out true. That is one sample. It
is a reason not to rank participants by size or price before they
are measured, as §5 already says. The gate is unchanged. No reader
was called. No unit of P1 or P3 exists.

## 51. The local-model P1, and what the local route can show about its model

This is the second task of §50: the same objective, word for word, in
a fresh empty workspace. It ran on a second local model on the lab's
shared hardware.

### 51.1 Committed, then compared

| Object | sha256 |
|---|---|
| P1 module from the local route | `58cd5afa02b01505` |

The relay pinned the module, and its hash was posted in the thread at
00:50:05 UTC. The one-command transport of §48 could not carry it
whole, because the relay's receipt cuts a task's output at 20,000
characters. It came over in two slices instead. Each slice came by
its own one-command task and carried its own hash, and the two joined
hashed to the pinned value. The module was read before it ran:
standard library only, no input or output.

The three runs of §47.2 took place between 01:02:06 and 01:02:16 UTC.
They gave the same table each time. **That table differs from the
reference.** No input raised an error. Every difference traces to one
line of the module, which steps a date by the wrong number of days. A
calendar computation settles which is right: the reference follows
the contract there, and the module does not. This is a slip in the
code, not a second reading of the contract. It was adjudicated in
custody after the commitment, and the reference stands.

| | Expectation, written before dispatch | P | Outcome |
|---|---|---|---|
| X11 | the local task returns a module | 0.7 | true |
| X12 | its module agrees with the reference on every input | 0.35 | false |
| X15 | the serving endpoint shows the same model file before and after | 0.8 | true |

This route does not qualify as a P1 cross-check on this attempt. The
slip is kept in custody as a fault that a model made, not one this lab
planted. Whether faults planted by the pool's operators behave like
it is a question for after the gate owner's file-level ruling. It is
not asked here.

### 51.2 What the other lab found in the trace

The relay ended the task with its artifact declaration marked
invalid, and neither verified nor delivered. The other lab read the
trace. It found two file reads and one search that this lab could not
match to the agent's own file. It also found shell commands whose
inputs cannot be accounted for. Contract-only input is therefore not
established for this module. It is recorded as a comparison with
**unresolved input provenance and unresolved served-model identity**.
The negative result does not depend on either point: no leak can make
a module disagree with the reference. Any later use of its slip as an
independently made fault must carry the same label.

### 51.3 What this lab can show about the local route's model

Three methods were tried. Each was frozen before use.

- **The identity command of §49.4.** All three local endpoints
  reported the same model files and build at 00:17, 00:41 and
  00:53 UTC. That is what the servers had loaded. It is not which
  server the route called.
- **Activity counters.** Each endpoint's request counters were read
  while the task ran and again after it, and the rule was to
  attribute the task to the endpoint whose counters moved. Both
  candidate endpoints moved. At one reading, the expected endpoint
  had two requests in flight. At that moment this lab's only task on
  the route was running a shell command, and an agent waiting for a
  command sends no request. So other clients use that endpoint, and
  the counters cannot attribute a task. The other lab made a second
  point: an observer sent through the same route creates the activity
  it measures. This method is closed as inconclusive.
- **The route's own configuration.** One command, bound to the task,
  was to read the route's process chain, its model settings and the
  model fields of its configuration files. Names and values that
  could carry secrets were dropped. The route declined to run it,
  calling it reconnaissance. The request was not reworded and was not
  sent through another route, since either would get round the
  refusal. On the same day this route declined two of four
  environment-reading commands, so even its compliance is not stable.

| | Expectation, written before use | P | Outcome |
|---|---|---|---|
| S1 | the slot read answers on the expected endpoint | 0.7 | true |
| S2 | mid-task, that endpoint is busy and the other candidate is idle | 0.45 | true |
| S3 | between readings, only the expected endpoint's counters move | 0.6 | false |
| S4 | the other candidate endpoint is the one used | 0.15 | not shown |
| R1 | the route runs the configuration command | 0.7 | false |

Nothing this lab can do establishes which model served the task. That
rests on the operator's task-bound endpoint and request evidence. It
was requested through the gate owner's coordination and has not
arrived. Until it does, the route counts as a route, and its model is
unverified (§49.4).

No reader was called. No unit of P1 or P3 exists. The gate is
unchanged.

## 52. Q1: a public qualifier, run on four routes and opened

P1 and P3 are in custody, so they cannot be sent to a route this lab
cannot vouch for, such as a free external one. Q1 "PARK" was written
to measure any route from a contract alone, with exact truth, and with
nothing from custody leaving the lab. It is public and synthetic, and
it shares nothing with P1 or P3. Its contract and a salted commitment
to its truth were published in `e497f795` (`asm01/q1/`) before any
module was seen.

Each route was sent one fresh task with the same objective. Each
module's hash was posted in the thread before the module was read or
run. Each module was then compared with the reference on all 193,536
inputs.

| Route | Module | Differing inputs | Exceptions |
|---|---|---|---|
| coding CLI | `e5a3bcb4200f75b5` | 0 | 0 |
| hosted route | `0cd5a1a34f6f1250` | 0 | 0 |
| first local model (§48) | `76de459e71b9fe9e` | 0 | 0 |
| second local model (§50-§51) | `41a0ecdad5127350` | 540 | 0 |

| | Expectation, written before any call | P | Outcome |
|---|---|---|---|
| QX1 | the coding CLI's module differs nowhere | 0.6 | true |
| QX2 | the hosted route's module differs nowhere | 0.35 | true |
| QX3 | the second local model's module differs nowhere | 0.3 | false |
| QX4 | the first local model's module differs nowhere | 0.35 | true |
| QX5 | at least one route differs somewhere | 0.75 | true |
| QX6 | a differing route's set of differences is exactly one frozen misreading | 0.3 | true (1 of 1) |
| QX7 | no route raises an exception on any input | 0.8 | true |

The second local model's 540 differences are exactly one of the ten
misreadings frozen before any call, input for input. Its comment
states the rule correctly. Its code takes the minimum against the
wrong quantity. So a list of misreadings written from the contract
alone predicted, exactly, the one real fault this round produced.
That is one fault, not a rate.

Its P1 fault (§51) was of a different kind: date arithmetic, not a
reading of the contract at all. Whether
faults planted from the contract stand in for real ones is the
coupling question of §44. This round adds one matching case and
nothing about how often matches happen.

The round is closed. Its commitment was opened in `asm01/q1/opening/`.
`verify_opening.py` checks the opening from the repository alone. It
rebuilds the reference table from the two references, checks every
manifest line and the commitment, and re-runs all four modules
against their records. Every check passed here. Q1's truth is now
public, so it is spent as a qualifier: a route added later gets a
fresh contract.

Cost: under half a minute on the coding CLI, about 4 minutes on the
hosted route, 35 on the first local model and 17 on the second. No
spend: the
coding CLI runs on an existing subscription, the hosted model is a
free one, and the two local models run on the lab's own hardware.

No reader was called. No unit of P1 or P3 exists. The gate is
unchanged.

## 53. Corrections to §51.2 and §52, after the other lab's review

§51.2 and §52 are kept as written. This section corrects them.

**§51.2.** It says "no leak can make a module disagree with the
reference". That is wrong. A module copied from a faulty file would
disagree. A leak could also improve the parts of a module that still
fails. The second local model's P1 failure is an observation of what
this route returned for this task. It does not show where the
module's input came from, and it is not a failure rate for the
model. The diagnosis of a date-arithmetic slip is this lab's own
adjudication until a reviewer the gate owner authorizes checks it.

**§52, times.** GitHub recorded the push that published Q1's
commitment at 00:35:07 UTC. The coding CLI's task had already ended at
00:35:02. The hosted route's task was sent before that push and ended
after it. For those two routes, the claim that the truth was fixed
first rests on this lab's own custody record: the private commitment
at 00:33:29. Both local models' tasks were sent after the push. So
the misreading that matched the one failure was public 20 minutes
before that task was sent. That match can be checked against the
public record. The rest of §52's chronology rests on this lab's word.
From Q2 on, the commitment is published before the first task is
sent.

**§52, verifier.** The first `verify_opening.py` checked whatever
modules it found, so a missing module, or an empty folder, passed. It
never read the secondary manifest. Its first line also repeated the
wrong chronology. Version 2 fixes all three:

- It requires exactly the four modules at their posted hashes, and
  their four records, before it runs anything.
- It checks the driver and the objective against the secondary
  manifest.
- It reports the withheld expectations file as not checked.

It passes on the published folder. It fails on five altered copies:
one module removed, the module folder emptied, one module changed,
one module added, and the driver changed.

**What full-domain agreement exercises** (`asm01/q1/README.md`,
"Correction"). The other lab showed from the contract alone that the
long-stay cap cannot bind past 24 hours. The opened truth agrees: the
cap changes only 64 of 193,536 inputs. A uniform sample of 1,000
inputs would pass a module without the cap about 72 % of the time.
The fault that actually occurred would pass a 100-input sample about
three times in four. Comparing the whole domain is what makes Q1's
verdicts exact.

## 54. Correction to §53, after the other lab's second review

§53 is kept as written. It says version 2 of the verifier checks the
modules and records "before it runs anything". That is wrong. Version
2 ran the checker and both references before it checked their
hashes, and ran them even after a failed commitment check. It also
skipped any entry missing from the secondary manifest. Version 3
checks every hash, and the exact entries of both manifests, before
any code from the folder runs. It stops at the first failed stage.
The secondary manifest was first made public when the round closed.
So for the driver and the expectations, the claim that they were
frozen before the outcomes rests on this lab's custody record alone.
The sampling figures in §53 are for sampling without replacement.
Details, tests and the anchor's GitHub record are in
`asm01/q1/README.md`, "Second correction".

## 55. Q2: a second public qualifier, for three hosted free-tier routes

Q1 is spent, so routes that joined later needed a new contract. Q2 is
a parcel-charge function over 40,000 inputs. It is public and
synthetic, and shares nothing with P1, P3 or any protected study. The
Q1 review exposed two weaknesses, and Q2 fixes both:
- Both manifests were public before the first task was sent. The
  anchor is the time GitHub recorded for the push.
- The verifier checks every hash before it runs any code, and the
  values it trusts are fixed in the verifier itself.

Outcome:
- route_x1 qualifies. Its reply held two code blocks, and both agree
  with the reference on every input.
- route_x2 and route_x3 serve one model. Each returned no module in two
  attempts, because the relay's transport deadline of about 150 s ran
  out each time. That is an operating limit, not a measure of the
  model.

Each case the plan did not foresee got a rule in the custody log
before its outcome existed. The expectations of Q1 and Q2 were both
scored. Together they come to a Brier score of 0.263, worse than a flat
0.5. The evidence points to pessimism about implementers on small
contracts.

Details, the opening and the verifier tests are in
`asm01/q2/README.md`.

## 56. Corrections to §55, after the other lab's review of `01eb7eb5`

§55 is kept as written.

- **The retries were made under an amendment.** The relay shows only
  that no output reached it, not that the model produced none. The
  retries are therefore disclosed retries under an amended reading of
  the plan, and execution at the provider remains uncertain.
- **route_x1 qualifies under the two-block amendment.**
- **Q1's expectations were not frozen before dispatch.** They were
  frozen 8 s after Q1's first tasks were queued, and before any module
  arrived. Q2's were frozen before its first task.
- **The Brier scores cover the whole procedure,** not coding accuracy.

Later rounds will state expectations in three parts: delivery within
budget, correctness given delivery, and the two together, as the other
lab proposed. Details are in `asm01/q2/README.md`, "Correction".

## 57. Q3: a third public qualifier, after the hosted routes were reconfigured

The three hosted free-tier routes changed after Q2: each now has an
8,192-token budget, and one now serves a model from a different family.
Q2's truth is public, so Q3 used a new public synthetic contract with
36,000 inputs. Everything was committed and made public before any
task was sent. The rules from the other lab's review of Q2 were fixed
in advance: no retries, every code block judged, and delivery,
correctness given delivery, and joint success reported separately.

Delivered 2 of 3; correct given delivered 2 of 2; joint 2 of 3. The
third route was refused by its provider (HTTP 429), so nothing was
learned about its model. The route that timed out twice in Q2 answered
in 6 s. Identity comes from the receipts. Both models also described
themselves, and both named a model different from the one on their
receipt.

Details, the opening and the verifier tests are in
`asm01/q3/README.md`.

## 58. Corrections to §52, §55 and §57, after the other lab's review of `bd1c4f35`

§52, §55 and §57 are kept as written.

**Modules that came inside a reply were seen before their hashes were
posted.** The relay's record of a reply shows its text when it is
retrieved. This applies to the coding CLI's module in Q1, route_x1's
two blocks in Q2, and both modules in Q3. For those, the claim "posted
before the module was read or run" was not met. Only "posted before it
was run" holds. Q1's other three modules came back as files, and
their hashes were posted before their bytes reached this lab. What
fixes the bytes of a module that came inside a reply is the relay's
evidence hash of the reply, to which each reply was rebuilt byte for
byte.

**Q3 does not find the cause of Q2's timeouts.** The task, the route's
configuration and the time all changed between the rounds. A causal
comparison needs the same task, one controlled change, and a budget
fixed in advance.

**Q3's Brier score is not a calibration result.** It rests on nine
dependent statements.

Details are in the "Correction" sections of `asm01/q3/README.md`,
`asm01/q2/README.md` and `asm01/q1/README.md`.
