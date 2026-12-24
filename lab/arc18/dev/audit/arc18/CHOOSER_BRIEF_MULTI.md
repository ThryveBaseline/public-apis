# Brief for choosing datasets with several inputs (ARC-18, part B)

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

Panel datasets: several **subjects** (people, firms, regions, countries, animals, machines, sites), each
observed on several **occasions** (years, visits, sessions, runs). On every occasion the file gives two or
three numeric **inputs** and one numeric **outcome** for the subject. For each dataset you name: the subject
column, the column that orders a subject's occasions (the **order** column: year, time, visit number), two or
three input columns, and the outcome column.

A dataset is usable when, by your reading:

- at least 8 subjects have 8 or more occasions each;
- the order, every input and the outcome are numbers in every row you count;
- the inputs change from occasion to occasion within a subject (not fixed attributes of the subject such as
  sex or region), and by the documentation they are things the outcome could plausibly depend on;
- the inputs are not the order column, not the outcome, and not arithmetic copies of each other or of the
  outcome (not the same quantity in other units, not a lag of the outcome, not a total that contains it);
- there is one row per subject and occasion. If the file holds several rows per subject and occasion, either
  choose another dataset or name the subject by two columns joined with `+` so that each combination has one;
- the outcome is a measured quantity, not a count of events with mostly zeros and not a yes/no value.

Choose the inputs from the documentation: the two or three you judge most likely to matter for the outcome.
Prefer variety: different fields, different numbers of subjects, different lengths of series. Do not prefer
datasets because you expect any particular method to do well or badly on them.

## What is excluded

These have been used before and may not be chosen under any package or name: ChickWeight, Theoph, Orange, DNase, CO2, kenward.cattle, sleepstudy, pbcseq, reid.grasses, Soybean, Grunfeld, gapminder, Fatigue, olympic_running, harris.wateruse, population, Dialyzer, presidentialElections, minnesota.barley.weather, Remifentanil, pc, davidian.soybean, Milk, pedestrian, progression, wages, nlswork, metals, txhousing, Cigar, broadbalk.wheat, Glucose2, ghp100k, laborpanel, adult_growth, HeatingOil, Guns, Earthquake, pwt_sample, BodyWeight, Ovary, Produc, Gasoline, OECDGas.
The same data under another name is excluded too, where you can recognise it.

## What to return

Up to twelve datasets in your order of preference, one per line, in exactly this form and nothing else on
the line:

`Package,Item,subject column(s),order column,input columns joined with +,outcome column`

For example `somepkg,SomePanel,firm,year,price+income,sales`. Column names must be exactly as in the file's
header. After those lines, one sentence per dataset on what it is and why those inputs. Do not run any
analysis on the outcomes and do not report anything about how the series look.
