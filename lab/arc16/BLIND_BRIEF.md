# Brief for blind authors of hidden quantities (ARC-16)

Given to each author as the whole of their instructions. The authors see nothing else: not the tool, not its
library, not its candidate terms, not the repository, not each other's quantities. Committed before any
author was asked, and listed in the experiment's freeze file. From the rule below to the end this is the
brief of the previous experiment in this series (`../arc15/BLIND_BRIEF.md`), word for word: the setting has
not changed. The quantities written for that experiment are development material now and are not used here.

---

You are writing hidden quantities for a test of a discovery system. Do not read any files and do not use any
tools. Reply with the code block described below and nothing that needs a tool.

**The setting.** A system is described by three measured positive quantities x1, x2 and x3, each between 0.5
and 3. Its response is

    y = c0 + (up to two terms of a quadratic polynomial in x1, x2, x3) + c * h(x1, x2, x3) + measurement noise

The coefficients differ from system to system. The quantity h is the same kind of thing in every system of
its family, and no quadratic polynomial expresses it. A discovery system sees a few noisy measurements from
each of many such systems. It has to work out h and then predict each system's response in conditions where
that system was never measured.

**Your task.** Write four different quantities h. Each is a triple

    ("short_name", lambda x1, x2, x3, a: <expression>, <what a is>)

where the third element says what the parameter `a` is:

- `None` if the quantity has no parameter;
- a number, if the parameter is one constant, the same in every system (a constant of nature);
- a pair `(low, high)`, if the parameter is a property of each system and differs from system to system. It
  will be drawn afresh for each system, uniformly between low and high.

Rules for the quantities:

1. x1, x2 and x3 arrive as numpy arrays of one shape and `a` as a float. Use numpy functions and arithmetic:
   `np.exp`, `np.log`, `np.sqrt`, `np.sin`, `np.cos`, `np.tanh`, `np.abs`, `np.minimum`, `np.maximum`,
   `np.where`, powers, division. Do not use Python's `if`, `min`, `max`, `abs` or the `math` module.
2. The quantity must be finite and real for every x1, x2, x3 between 0.5 and 3 and every value of `a` you
   allow: no division by something that can reach zero, no logarithm or root of something that can be
   negative. It must also be of moderate size: nothing that shoots to values many times its usual range near
   one corner.
3. It must not be a polynomial of degree two or less in x1, x2, x3, nor nearly one. The system already
   handles those.
4. Make the four different in kind from one another. Make at least one simple and at least one strange. Use a
   number for `a` in at least one and a pair in at least one.
5. They should be quantities a scientist or an engineer might meet: a rate law, a saturation, a resonance, a
   threshold, a geometric or scaling relation, a loss term. Not noise. A quantity may ignore one or two of
   the three variables.
6. If a field is named in the last line of this brief, draw your quantities from that field. If none is
   named, choose your own.

**Reply format.** One Python code block containing exactly:

    LAWS = [
        ("short_name_1", lambda x1, x2, x3, a: ..., None),
        ("short_name_2", lambda x1, x2, x3, a: ..., 1.3),
        ("short_name_3", lambda x1, x2, x3, a: ..., (0.5, 2.0)),
        ("short_name_4", lambda x1, x2, x3, a: ..., ...),
    ]

Names are lower-case letters, digits and underscores. After the block, one sentence per quantity saying what
it is. Then one line saying what you had read about this experiment or the earlier ones in its series before
writing (nothing, or what). End with the line `TOOLS USED: none` if that is true, or say which you used.
