import argparse
import sys
from main import run_source
from errors import NdovuError

DEMO_PROGRAM = """
WEKA jina = "Ndovu"
WEKA alama = 85

ONYESHA "Karibu "
ONYESHA jina

KAMA alama >= 50
    ONYESHA "Umefaulu"
LAKINI
    ONYESHA "Jaribu tena"
MWISHO

WEKA hesabu = 1
WAKATI hesabu <= 3
    ONYESHA hesabu
    hesabu = hesabu + 1
MWISHO

RUDIA 2
    ONYESHA "Inafanya kazi"
MWISHO
"""


def main():
    ap = argparse.ArgumentParser(description="NDOVU demo runner")
    ap.add_argument("--tokens", action="store_true", help="show token stream")
    ap.add_argument("--ast", action="store_true", help="show the AST")
    args = ap.parse_args()
    try:
        run_source(DEMO_PROGRAM, args.tokens, args.ast)
    except NdovuError as e:
        print(e)
        sys.exit(1)


if __name__ == "__main__":
    main()
    