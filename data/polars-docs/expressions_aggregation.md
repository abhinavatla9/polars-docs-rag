# Aggregation

The Polars [context](../../concepts/expressions-and-contexts/#contexts) `group_by` lets you apply
expressions on subsets of columns, as defined by the unique values of the column over which the data
is grouped. This is a very powerful capability that we explore in this section of the user guide.

We start by reading in a
[US congress `dataset`](https://github.com/unitedstates/congress-legislators):

[`DataFrame`](https://docs.pola.rs/api/python/stable/reference/dataframe/index.html) · [`Categorical`](https://docs.pola.rs/api/python/stable/reference/api/polars.datatypes.Categorical.html)

```
import polars as pl

url = "hf://datasets/nameexhaustion/polars-docs/legislators-historical.csv"

schema_overrides = {
    "first_name": pl.Categorical,
    "gender": pl.Categorical,
    "type": pl.Categorical,
    "state": pl.Categorical,
    "party": pl.Categorical,
}

dataset = (
    pl.read_csv(url, schema_overrides=schema_overrides)
    .with_columns(pl.col("first", "middle", "last").name.suffix("_name"))
    .with_columns(pl.col("birthday").str.to_date(strict=False))
)
```

## Basic aggregations

You can easily apply multiple expressions to your aggregated values. Simply list all of the
expressions you want inside the function `agg`. There is no upper bound on the number of
aggregations you can do and you can make any combination you want. In the snippet below we will
group the data based on the column “first\_name” and then we will apply the following aggregations:

* count the number of rows in the group (which means we count how many people in the data set have
  each unique first name);
* combine the values of the column “gender” into a list by referring the column but omitting an
  aggregate function; and
* get the first value of the column “last\_name” within the group.

After computing the aggregations, we immediately sort the result and limit it to the top five rows
so that we have a nice summary overview:

[`group_by`](https://docs.pola.rs/api/python/stable/reference/dataframe/api/polars.DataFrame.group_by.html)

```
q = (
    dataset.lazy()
    .group_by("first_name")
    .agg(
        pl.len(),
        pl.col("gender"),
        pl.first("last_name"),  # Short for `pl.col("last_name").first()`
    )
    .sort("len", descending=True)
    .limit(5)
)

df = q.collect()
print(df)
```

```
shape: (5, 4)
┌────────────┬──────┬───────────────────┬───────────┐
│ first_name ┆ len  ┆ gender            ┆ last_name │
│ ---        ┆ ---  ┆ ---               ┆ ---       │
│ str        ┆ u32  ┆ list[cat]         ┆ str       │
╞════════════╪══════╪═══════════════════╪═══════════╡
│ John       ┆ 4227 ┆ ["M", "M", … "M"] ┆ Walker    │
│ William    ┆ 3309 ┆ ["M", "M", … "M"] ┆ Few       │
│ James      ┆ 2414 ┆ ["M", "M", … "M"] ┆ Armstrong │
│ Charles    ┆ 1514 ┆ ["M", "M", … "M"] ┆ Carroll   │
│ Thomas     ┆ 1502 ┆ ["M", "M", … "M"] ┆ Tucker    │
└────────────┴──────┴───────────────────┴───────────┘
```

It's that easy! Let's turn it up a notch.

## Conditionals

Let's say we want to know how many delegates of a state are “Pro” or “Anti” administration. We can
query that directly in the aggregation without the need for a `lambda` or grooming the dataframe:

[`group_by`](https://docs.pola.rs/api/python/stable/reference/dataframe/api/polars.DataFrame.group_by.html)

```
q = (
    dataset.lazy()
    .group_by("state")
    .agg(
        (pl.col("party") == "Anti-Administration").sum().alias("anti"),
        (pl.col("party") == "Pro-Administration").sum().alias("pro"),
    )
    .sort("pro", descending=True)
    .limit(5)
)

df = q.collect()
print(df)
```

```
shape: (5, 3)
┌───────┬──────┬─────┐
│ state ┆ anti ┆ pro │
│ ---   ┆ ---  ┆ --- │
│ cat   ┆ u32  ┆ u32 │
╞═══════╪══════╪═════╡
│ CT    ┆ 0    ┆ 5   │
│ DE    ┆ 1    ┆ 3   │
│ NJ    ┆ 0    ┆ 3   │
│ NC    ┆ 2    ┆ 2   │
│ MD    ┆ 0    ┆ 2   │
└───────┴──────┴─────┘
```

## Filtering

We can also filter the groups. Let's say we want to compute a mean per group, but we don't want to
include all values from that group, and we also don't want to actually filter the rows from the
dataframe because we need those rows for another aggregation.

In the example below we show how this can be done.

Note

Note that we can define Python functions for clarity.
These functions don't cost us anything because they return Polars expressions, we don't apply a custom function over a series during runtime of the query.
Of course, you can write functions that return expressions in Rust, too.

[`group_by`](https://docs.pola.rs/api/python/stable/reference/dataframe/api/polars.DataFrame.group_by.html)

```
from datetime import date


def compute_age():
    return date.today().year - pl.col("birthday").dt.year()


def avg_age(gender: str) -> pl.Expr:
    return (
        compute_age()
        .filter(pl.col("gender") == gender)
        .mean()
        .alias(f"avg {gender} age")
    )


q = (
    dataset.lazy()
    .group_by("state")
    .agg(
        avg_age("M"),
        avg_age("F"),
        (pl.col("gender") == "M").sum().alias("# male"),
        (pl.col("gender") == "F").sum().alias("# female"),
    )
    .limit(5)
)

df = q.collect()
print(df)
```

```
shape: (5, 5)
┌───────┬────────────┬───────────┬────────┬──────────┐
│ state ┆ avg M age  ┆ avg F age ┆ # male ┆ # female │
│ ---   ┆ ---        ┆ ---       ┆ ---    ┆ ---      │
│ cat   ┆ f64        ┆ f64       ┆ u32    ┆ u32      │
╞═══════╪════════════╪═══════════╪════════╪══════════╡
│ NH    ┆ 193.462791 ┆ 70.363636 ┆ 438    ┆ 11       │
│ OH    ┆ 157.579961 ┆ 95.056604 ┆ 2142   ┆ 53       │
│ TX    ┆ 124.397946 ┆ 82.8      ┆ 1559   ┆ 55       │
│ CA    ┆ 115.400464 ┆ 84.409524 ┆ 1725   ┆ 210      │
│ NY    ┆ 165.204634 ┆ 97.163934 ┆ 3965   ┆ 122      │
└───────┴────────────┴───────────┴────────┴──────────┘
```

Do the average age values look nonsensical? That's because we are working with historical data that
dates back to the 1800s and we are doing our computations assuming everyone represented in the
dataset is still alive and kicking.

## Nested grouping

The two previous queries could have been done with a nested `group_by`, but that wouldn't have let
us show off some of these features. 😉 To do a nested `group_by`, simply list the columns that will
be used for grouping.

First, we use a nested `group_by` to figure out how many delegates of a state are “Pro” or “Anti”
administration:

[`group_by`](https://docs.pola.rs/api/python/stable/reference/dataframe/api/polars.DataFrame.group_by.html)

```
q = (
    dataset.lazy()
    .group_by("state", "party")
    .agg(pl.len().alias("count"))
    .filter(
        (pl.col("party") == "Anti-Administration")
        | (pl.col("party") == "Pro-Administration")
    )
    .sort("count", descending=True)
    .limit(5)
)

df = q.collect()
print(df)
```

```
shape: (5, 3)
┌───────┬─────────────────────┬───────┐
│ state ┆ party               ┆ count │
│ ---   ┆ ---                 ┆ ---   │
│ cat   ┆ cat                 ┆ u32   │
╞═══════╪═════════════════════╪═══════╡
│ CT    ┆ Pro-Administration  ┆ 5     │
│ VA    ┆ Anti-Administration ┆ 5     │
│ PA    ┆ Anti-Administration ┆ 3     │
│ NJ    ┆ Pro-Administration  ┆ 3     │
│ DE    ┆ Pro-Administration  ┆ 3     │
└───────┴─────────────────────┴───────┘
```

Next, we use a nested `group_by` to compute the average age of delegates per state and per gender:

[`group_by`](https://docs.pola.rs/api/python/stable/reference/dataframe/api/polars.DataFrame.group_by.html)

```
q = (
    dataset.lazy()
    .group_by("state", "gender")
    .agg(
        # The function `avg_age` is not needed:
        compute_age().mean().alias("avg age"),
        pl.len().alias("#"),
    )
    .sort("#", descending=True)
    .limit(5)
)

df = q.collect()
print(df)
```

```
shape: (5, 4)
┌───────┬────────┬────────────┬──────┐
│ state ┆ gender ┆ avg age    ┆ #    │
│ ---   ┆ ---    ┆ ---        ┆ ---  │
│ cat   ┆ cat    ┆ f64        ┆ u32  │
╞═══════╪════════╪════════════╪══════╡
│ NY    ┆ M      ┆ 165.204634 ┆ 3965 │
│ PA    ┆ M      ┆ 167.008592 ┆ 3205 │
│ OH    ┆ M      ┆ 157.579961 ┆ 2142 │
│ IL    ┆ M      ┆ 146.069482 ┆ 1895 │
│ CA    ┆ M      ┆ 115.400464 ┆ 1725 │
└───────┴────────┴────────────┴──────┘
```

Note that we get the same results but the format of the data is different. Depending on the
situation, one format may be more suitable than the other.

## Sorting

It is common to see a dataframe being sorted for the sole purpose of managing the ordering during a
grouping operation. Let's say that we want to get the names of the oldest and youngest politicians
per state. We could start by sorting and then grouping:

[`group_by`](https://docs.pola.rs/api/python/stable/reference/dataframe/api/polars.DataFrame.group_by.html)

```
def get_name() -> pl.Expr:
    return pl.col("first_name") + pl.lit(" ") + pl.col("last_name")


q = (
    dataset.lazy()
    .sort("birthday", descending=True)
    .group_by("state")
    .agg(
        get_name().first().alias("youngest"),
        get_name().last().alias("oldest"),
    )
    .limit(5)
)

df = q.collect()
print(df)
```

```
shape: (5, 3)
┌───────┬──────────────────────┬──────────────────┐
│ state ┆ youngest             ┆ oldest           │
│ ---   ┆ ---                  ┆ ---              │
│ cat   ┆ str                  ┆ str              │
╞═══════╪══════════════════════╪══════════════════╡
│ NM    ┆ Xochitl Torres Small ┆ José Gallegos    │
│ TX    ┆ John Cranford        ┆ Timothy Pilsbury │
│ GA    ┆ Thomas Carnes        ┆ George Mathews   │
│ FL    ┆ Charles Downing      ┆ Joseph White     │
│ MS    ┆ Narsworthy Hunter    ┆ Thomas Greene    │
└───────┴──────────────────────┴──────────────────┘
```

However, if we also want to sort the names alphabetically, we need to perform an extra sort
operation. Luckily, we can sort in a `group_by` context without changing the sorting of the
underlying dataframe:

[`group_by`](https://docs.pola.rs/api/python/stable/reference/dataframe/api/polars.DataFrame.group_by.html)

```
q = (
    dataset.lazy()
    .sort("birthday", descending=True)
    .group_by("state")
    .agg(
        get_name().first().alias("youngest"),
        get_name().last().alias("oldest"),
        get_name().sort().first().alias("alphabetical_first"),
    )
    .limit(5)
)

df = q.collect()
print(df)
```

```
shape: (5, 4)
┌───────┬──────────────────────┬────────────────┬────────────────────┐
│ state ┆ youngest             ┆ oldest         ┆ alphabetical_first │
│ ---   ┆ ---                  ┆ ---            ┆ ---                │
│ cat   ┆ str                  ┆ str            ┆ str                │
╞═══════╪══════════════════════╪════════════════╪════════════════════╡
│ NM    ┆ Xochitl Torres Small ┆ José Gallegos  ┆ Albert Fall        │
│ UT    ┆ Mia Love             ┆ John Bernhisel ┆ Allan Howe         │
│ MO    ┆ Spencer Pettis       ┆ Rufus Easton   ┆ Abram Comingo      │
│ CT    ┆ Henry Edwards        ┆ Roger Sherman  ┆ Abner Sibal        │
│ VT    ┆ Samuel Shaw          ┆ Moses Robinson ┆ Ahiman Miner       │
└───────┴──────────────────────┴────────────────┴────────────────────┘
```

We can even sort a column with the order induced by another column, and this also works inside the
context `group_by`. This modification to the previous query lets us check if the delegate with the
first name is male or female:

[`group_by`](https://docs.pola.rs/api/python/stable/reference/dataframe/api/polars.DataFrame.group_by.html)

```
q = (
    dataset.lazy()
    .sort("birthday", descending=True)
    .group_by("state")
    .agg(
        get_name().first().alias("youngest"),
        get_name().last().alias("oldest"),
        get_name().sort().first().alias("alphabetical_first"),
        pl.col("gender").sort_by(get_name()).first(),
    )
    .sort("state")
    .limit(5)
)

df = q.collect()
print(df)
```

```
shape: (5, 5)
┌───────┬──────────────────┬────────────────┬────────────────────┬────────┐
│ state ┆ youngest         ┆ oldest         ┆ alphabetical_first ┆ gender │
│ ---   ┆ ---              ┆ ---            ┆ ---                ┆ ---    │
│ cat   ┆ str              ┆ str            ┆ str                ┆ cat    │
╞═══════╪══════════════════╪════════════════╪════════════════════╪════════╡
│ AK    ┆ Mary Peltola     ┆ Thomas Cale    ┆ Anthony Dimond     ┆ M      │
│ AL    ┆ John McKee       ┆ Israel Pickens ┆ Albert Goodwyn     ┆ M      │
│ AR    ┆ Archibald Yell   ┆ James Bates    ┆ Albert Rust        ┆ M      │
│ AS    ┆ Eni Faleomavaega ┆ Fofó Sunia     ┆ Eni Faleomavaega   ┆ M      │
│ AZ    ┆ Ben Quayle       ┆ Coles Bashford ┆ Ann Kirkpatrick    ┆ F      │
└───────┴──────────────────┴────────────────┴────────────────────┴────────┘
```

## Do not kill parallelization

Python users only

The following section is specific to Python, and doesn't apply to Rust.
Within Rust, blocks and closures (lambdas) can, and will, be executed concurrently.

Python is generally slower than Rust. Besides the overhead of running “slow” bytecode, Python has to
remain within the constraints of the Global Interpreter Lock (GIL). This means that if you were to
use a `lambda` or a custom Python function to apply during a parallelized phase, Polars' speed is
capped running Python code, preventing any multiple threads from executing the function.

Polars will try to parallelize the computation of the aggregating functions over the groups, so it
is recommended that you avoid using `lambda`s and custom Python functions as much as possible.
Instead, try to stay within the realm of the Polars expression API. This is not always possible,
though, so if you want to learn more about using `lambda`s you can go
[the user guide section on using user-defined functions](../user-defined-python-functions/).