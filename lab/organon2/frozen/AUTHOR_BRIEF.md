# Brief for the author of a world generator

You write a program that draws hidden worlds at random for a discovery
experiment. Other programs and agents will later try to discover each
world's law by experiment. You never meet them and they never see your
files.

Read `CONTRACT.md`, `bench.py` and `examples/` in
`/home/user/public-apis/lab/organon/` first. They say exactly what a world
is and how the validator works.

## What you must not do

- Do not read anything else under `lab/organon/` (`organon.py`, `sr.py`,
  `run_arms.py`, `verify.py`, `transfer.py`, `server.py`, `PREREG.md`,
  `README.md`, `dev/`, `worlds/`). Do not read anything in the scratchpad
  outside your own folder. No network. Do not start other agents.
- Do not change any file outside your folder.

## What to build

`xeno.py` in your folder, with

    make(seed, family, kind) -> str      # source text of one complete world file

`family` is `"nat"` or `"xen"`, `kind` is `"static"` or `"dynamic"`. Every
world file must be self-contained (numpy only) and must pass

    python3 -s -P /home/user/public-apis/lab/organon/bench.py validate <file>

### The two families

- `nat`: the law is built from forms a working scientist would try first:
  saturation such as x/(K+x) or 1-exp(-x), power laws, exponential decay or
  growth, logistic curves, Arrhenius-type terms, and simple products and
  sums of these.
- `xen`: the law is built from forms a working scientist would be unlikely
  to guess: unusual primitives, unusual compositions (a function of a
  mixture of controls, nesting), unusual couplings. Smooth, bounded on the
  deployment range, no discontinuities, at most about one and a half
  cycles of any oscillation across the deployment range. A reader of the
  formula should not recognise a textbook law.

The two families must be indistinguishable from the manual: the same
neutral names (controls `c1`, `c2`, ...; observables `m1`, ...), one
neutral story used for every world of a kind, the same ranges of noise
level, budget and number of controls, `claims` empty, no objective, no
logs. Draw the laws from a seeded random grammar with several primitives
and several composition shapes per family, so that two seeds seldom give
the same form.

### Kinds

- `static`: horizon 1; two or three controls; one observable; budget
  between 150 and 300; Gaussian observation noise with a constant standard
  deviation between 2% and 5% of the observable's spread over the lab range.
- `dynamic`: horizon between 12 and 20; one or two controls; one
  observable; one hidden state variable that carries memory, and one
  hidden draw at each reset (an initial state or a gain) that the first
  half of an episode makes identifiable; budget between 240 and 480; the
  same noise rule.

### Ranges

For every world the deployment range extends the lab range by 40% to 60%
of the lab width on the upper side for at least one control. Other
controls may keep the lab range or be extended too.

### When a draw is acceptable

Your build script rejects draws until all of these hold.

1. The validator passes. So the reference solver, which may know the form
   drawn for that world but none of its parameter values, recovers the law
   from lab data alone on variants 0 and 1.
2. Extrapolation matters. A plain smooth fit must fail outside the lab
   range: for static worlds a cubic polynomial in the controls, ridge
   fitted to about 300 noise-free lab-range points; for dynamic worlds a
   linear fit on the current controls, two lagged controls and two lagged
   observations. Scored with `bench.make_tests` and `bench.score_predictor`
   its outside error must be above 0.20. Record the number.
3. Parameter values are drawn at random; `variant > 0` perturbs them as
   the examples do.

The reference solver must not contain the true parameter values, nor
starting values derived from them. Start from broad random draws. It must
return within 120 seconds.

## What to hand in, in your folder

- `xeno.py`.
- `build.py`. It draws and validates with fixed seeds until it has three
  worlds per cell (nat static, xen static, nat dynamic, xen dynamic) and
  writes them as `worlds/x01.py` to `worlds/x12.py` in an order shuffled
  by a fixed seed. It writes `worlds/KEY.json`, which maps each file to
  its family, kind, seed and formula. Nothing in a world's manual may hint
  at its family.
- `VALIDATION.txt`: for each world the validator's last line and the smooth
  fit's outside error.
- `NOTES.md`, at most 40 lines: the grammar of each family, how you kept
  the families indistinguishable from the manual, what did not work.

## Effort

Aim to finish within about 90 tool calls. Your final message is the folder
path and one line with the count of valid worlds per cell. Nothing else.
