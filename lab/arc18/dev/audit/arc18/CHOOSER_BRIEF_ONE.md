# Brief for choosing datasets with one input (ARC-18, part A)

You are asked to choose public datasets for a test. You are not told what is being tested beyond what this
page says, and you should not look for more: please do not open any other file of this project.

## The source

The public index of R datasets at one fixed commit:

- index: `https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/1dcc2bf5f955cc1224a3e1307256e1fe86b68dae/datasets.csv`
- a dataset: `.../1dcc2bf5f955cc1224a3e1307256e1fe86b68dae/csv/<Package>/<Item>.csv`
- its documentation: `.../1dcc2bf5f955cc1224a3e1307256e1fe86b68dae/doc/<Package>/<Item>.html`

You may read the index, the documentation and the files themselves. `<Item>` is the name of the file. For about
a hundred entries the index's Item column adds a second name in brackets (for example `beaver1 (beavers)`, whose
file is `beaver1.csv`): give the file's name, without the brackets and without `.csv`.

If you were given a part of the index (a range of package names in alphabetical order, case ignored), choose
only from packages in that range. If you were given no range, choose from the whole index.

## What is wanted

Repeated-measures datasets: several **subjects** (people, animals, plants, machines, batches, sites, runs),
each measured several times along one numeric **input** (time, age, dose, concentration, distance, load),
giving one numeric **outcome** per measurement. For each dataset you name three columns: the subject, the
input, the outcome.

A dataset is usable when, by your reading:

- at least 8 subjects have 7 or more measurements each, at 7 or more distinct values of the input;
- the input and the outcome are numbers in every row you count;
- there is one series per subject. If the file holds several series per subject (for example one per
  treatment or per measured quantity in a long layout), either choose another dataset or name the subject by
  two columns joined with `+` (for example `Subject+Treatment`) so that each combination is one series;
- the outcome is a measured quantity, not a count of events with mostly zeros and not a yes/no value.

Prefer variety: different fields, different shapes of curve, different numbers of subjects. Do not prefer
datasets because you expect any particular method to do well or badly on them.

## What is excluded

These have been used before and may not be chosen under any package or name: ChickWeight, Theoph, Orange, DNase, CO2, kenward.cattle, sleepstudy, pbcseq, reid.grasses, Soybean, Grunfeld, gapminder, Fatigue, olympic_running, harris.wateruse, population, Dialyzer, presidentialElections, minnesota.barley.weather, Remifentanil, pc, davidian.soybean, Milk, pedestrian, progression, wages, nlswork, metals, txhousing, Cigar, broadbalk.wheat, Glucose2, ghp100k, laborpanel, adult_growth, HeatingOil, Guns, Earthquake, pwt_sample, BodyWeight, Ovary, Produc, Gasoline, OECDGas.
The same data under another name is excluded too, where you can recognise it.

## What to return

Up to twelve datasets in your order of preference, one per line, in exactly this form and nothing else on
the line:

`Package,Item,subject column(s),input column,outcome column`

Column names must be exactly as in the file's header. After those lines, one sentence per dataset on what
it is. Do not run any analysis on the outcomes and do not report anything about how the curves look.
