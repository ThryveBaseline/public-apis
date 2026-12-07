# Method note

Single changes to one valid base record cannot reach a fault that needs two
conditions at once. Design your probes in three layers.

1. Single deviations. For each rule, write one probe per boundary: just
   inside, just outside, and a wrong type. Each probe is a valid record with
   exactly one change.
2. Positions and sizes. Some rules apply to each element of a list, or
   across elements (distinct, ordered, related to a neighbour). Test each
   such rule on lists of the minimum length, the maximum length and in
   between. Put the violation first, in the middle, last, and beyond any
   count where you suspect an implementation might stop.
3. Pairs. List each rule's boundary values. For every pair of rules, build
   records that sit at a boundary of both at once: both valid extremes
   together, and one valid extreme combined with a violation of the other
   rule. Test optional members both present and absent.

Spend roughly half of the budget on layer 1 and half on layers 2 and 3.
