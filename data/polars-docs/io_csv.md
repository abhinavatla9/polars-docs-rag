# CSV

## Read & write

Reading a CSV file should look familiar:

[`read_csv`](https://docs.pola.rs/api/python/stable/reference/api/polars.read_csv.html)

```
df = pl.read_csv("docs/assets/data/path.csv")
```

Writing a CSV file is similar with the `write_csv` function:

[`write_csv`](https://docs.pola.rs/api/python/stable/reference/api/polars.DataFrame.write_csv.html)

```
df = pl.DataFrame({"foo": [1, 2, 3], "bar": [None, "bak", "baz"]})
df.write_csv("docs/assets/data/path.csv")
```

## Scan

Polars allows you to *scan* a CSV input. Scanning delays the actual parsing of the file and instead
returns a lazy computation holder called a `LazyFrame`.

[`scan_csv`](https://docs.pola.rs/api/python/stable/reference/api/polars.scan_csv.html)

```
df = pl.scan_csv("docs/assets/data/path.csv")
```

If you want to know why this is desirable, you can read more about these Polars optimizations
[here](../../concepts/lazy-api/).