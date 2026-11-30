# Shopping Total

A small NDOVU program that adds up two item prices, applies a discount, and
decides whether shipping is free.

## What it shows
- Variable declarations (`WEKA`)
- Arithmetic expressions (`+` and `-`)
- An if/else (`KAMA` ... `LAKINI` ... `MWISHO`)
- A repeat loop (`RUDIA`)

## Run it
From the project root:

```
python3 src/main.py examples/projects/shopping_total/shopping_total.kis
```

Expected output:

```
Jumla ya malipo
2000
Usafirishaji ni bure
Asante
Asante
```

The total is 1500 + 700 - 200 = 2000, which meets the free shipping limit of
2000. Lower a price and run it again to see the other branch.
