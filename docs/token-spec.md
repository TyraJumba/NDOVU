# NDOVU Token Specification

| Token      | Pattern                   | Example lexemes      |
|------------|---------------------------|----------------------|
| IDENT      | [A-Za-z_][A-Za-z0-9_]*    | umri, jumla_1        |
| NUMBER     | \d+(\.\d+)?               | 20, 3.14             |
| STRING     | "[^"\n]*"                 | "Habari"             |
| Keywords   | exact uppercase words     | WEKA ONYESHA KAMA LAKINI RUDIA WAKATI MWISHO NA AU SIO KWELI SIKWELI |
| Operators  | + - * / = == != < > <= >= | >=                   |
| Delimiters | ( )                       | (                    |
| Comment    | # to end of line          | # maelezo            |