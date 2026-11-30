# NDOVU Grammar (EBNF)

    program      → statement*
    statement    → declaration | assignment | output | conditional | repeat | while
    declaration  → "WEKA" IDENT "=" expression
    assignment   → IDENT "=" expression
    output       → "ONYESHA" expression
    conditional  → "KAMA" expression statement* [ "LAKINI" statement* ] "MWISHO"
    repeat       → "RUDIA" expression statement* "MWISHO"
    while        → "WAKATI" expression statement* "MWISHO"
    expression   → or_expr
    or_expr      → and_expr ( "AU" and_expr )*
    and_expr     → not_expr ( "NA" not_expr )*
    not_expr     → "SIO" not_expr | comparison
    comparison   → additive [ ( ">" | "<" | ">=" | "<=" | "==" | "!=" ) additive ]
    additive     → term ( ( "+" | "-" ) term )*
    term         → factor ( ( "*" | "/" ) factor )*
    factor       → NUMBER | STRING | IDENT | "KWELI" | "SIKWELI"
                 | "(" expression ")" | "-" factor

Precedence, lowest to highest: AU, NA, SIO, comparison, + -, * /, unary minus.