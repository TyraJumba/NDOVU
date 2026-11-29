from parser import parse, ParseError


def run_valid_test(title, code):
    print(f"--- VALID TEST: {title} ---")
    ast = parse(code)
    print(repr(ast))
    print("RESULT: PASSED\n")


def run_invalid_test(title, code):
    print(f"--- INVALID TEST: {title} ---")
    try:
        parse(code)
        print("RESULT: FAILED (Expected ParseError, but none was raised)\n")
    except ParseError as e:
        print(f"CAUGHT ERROR: {e}")
        print("RESULT: PASSED\n")


if __name__ == "__main__":
    run_valid_test(
        "Variable assignment and operator precedence",
        """
        weka matokeo = 10 + 5 * 2
        andika matokeo
        """,
    )

    run_valid_test(
        "Conditional (kama / vinginevyo / mwisho)",
        """
        weka alama = 75
        kama alama >= 50 basi
            andika "Umefaulu"
        vinginevyo
            andika "Jaribu tena"
        mwisho
        """,
    )

    run_valid_test(
        "While loop (wakati ... basi ... mwisho)",
        """
        weka i = 1
        wakati i <= 3 basi
            andika i
            badilisha i = i + 1
        mwisho
        """,
    )

    run_valid_test(
        "Repeat loop (rudia ... mara ... mwisho)",
        """
        rudia 3 mara
            andika "Karibu Ndovu"
        mwisho
        """,
    )

    run_valid_test(
        "For loop (kwa ... kutoka ... hadi ... basi ... mwisho)",
        """
        kwa i kutoka 1 hadi 3 basi
            andika i
        mwisho
        """,
    )

    run_invalid_test(
        "Missing '=' in weka",
        "weka umri 20",
    )

    run_invalid_test(
        "Missing 'mwisho' in kama block",
        """
        kama 10 > 5 basi
            andika "Kweli"
        """,
    )

    run_invalid_test(
        "Unexpected token in expression",
        "andika +",
    )