# Grade Calculator

A small NDOVU program that turns a score into a grade.

## What it shows
- Variable declaration (`WEKA`)
- Nested conditionals (`KAMA` ... `LAKINI` ... `MWISHO`)
- Comparison operators (`>=`)

## Grading rules
| Score | Output |
|-------|--------|
| 80 and above | Daraja A |
| 70 to 79 | Daraja B |
| 50 to 69 | Daraja C |
| Below 50 | Umeshindwa |

## Run it
From the project root:

```
python3 src/main.py examples/projects/grade_calculator/grade_calculator.kis
```

Expected output (score is 78):

```
Daraja B
```

Change the number on the first line of the program and run it again to try
the other grades.
