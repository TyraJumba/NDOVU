"""NDOVU lexer (Week 4): turns lowercase Swahili source code into tokens."""


class LexError(Exception):
    """Lexical error with a Kiswahili message and an English meaning."""
    def __init__(self, line, sw, en):
        super().__init__(sw)
        self.sw = f"Kosa la herufi (mstari {line}): {sw}"
        self.en = f"Lexical error (line {line}): {en}"
        self.line = line


KEYWORDS = {
    "weka", "badilisha", "andika",
    "kama", "basi", "vinginevyo", "mwisho",
    "wakati", "rudia", "mara",
    "kwa", "kutoka", "hadi",
    "na", "au", "si",
}

BOOLEANS = {"kweli", "uongo"}

NUMBER_WORDS = {
    "sifuri": 0, "moja": 1, "mbili": 2, "tatu": 3, "nne": 4, "tano": 5,
    "sita": 6, "saba": 7, "nane": 8, "tisa": 9, "kumi": 10,
    "ishirini": 20, "thelathini": 30, "arobaini": 40, "hamsini": 50,
    "sitini": 60, "sabini": 70, "themanini": 80, "tisini": 90,
    "mia": 100, "elfu": 1000,
}

TWO_CHAR_OPS = {"==", "!=", ">=", "<="}
ONE_CHAR_OPS = set("+-*/><")


class Token:
    def __init__(self, kind, value, line):
        self.kind = kind
        self.value = value
        self.line = line

    def __repr__(self):
        return f"Token({self.kind}, {self.value!r}, line {self.line})"


def tokenize(source):
    tokens = []
    i, n, line = 0, len(source), 1

    while i < n:
        ch = source[i]

        if ch == "\n":
            line += 1
            i += 1
        elif ch in " \t\r":
            i += 1
        elif ch == "#":                                   # comment
            while i < n and source[i] != "\n":
                i += 1
        elif ch == '"':                                   # string
            j = i + 1
            while j < n and source[j] not in '"\n':
                j += 1
            if j >= n or source[j] == "\n":
                raise LexError(line, "neno halijafungwa (hakuna \" ya mwisho).",
                               "the string is not closed (missing closing quote).")
            tokens.append(Token("STRING", source[i + 1:j], line))
            i = j + 1
        elif ch.isdigit():                                # number
            j = i
            while j < n and source[j].isdigit():
                j += 1
            if j + 1 < n and source[j] == "." and source[j + 1].isdigit():
                j += 1
                while j < n and source[j].isdigit():
                    j += 1
                tokens.append(Token("NUMBER", float(source[i:j]), line))
            else:
                tokens.append(Token("NUMBER", int(source[i:j]), line))
            i = j
        elif ch.isalpha() or ch == "_":                   # word
            j = i
            while j < n and (source[j].isalnum() or source[j] == "_"):
                j += 1
            word = source[i:j]
            if word in BOOLEANS:
                tokens.append(Token("BOOL", word, line))
            elif word in NUMBER_WORDS:
                tokens.append(Token("NUMWORD", NUMBER_WORDS[word], line))
            elif word in KEYWORDS:
                tokens.append(Token("KW", word, line))
            else:
                tokens.append(Token("IDENT", word, line))
            i = j
        elif source[i:i + 2] in TWO_CHAR_OPS:
            tokens.append(Token("OP", source[i:i + 2], line))
            i += 2
        elif ch == "=":
            tokens.append(Token("ASSIGN", "=", line))
            i += 1
        elif ch in ONE_CHAR_OPS:
            tokens.append(Token("OP", ch, line))
            i += 1
        elif ch == "(":
            tokens.append(Token("LPAREN", "(", line))
            i += 1
        elif ch == ")":
            tokens.append(Token("RPAREN", ")", line))
            i += 1
        elif ch == ",":
            tokens.append(Token("COMMA", ",", line))
            i += 1
        else:
            raise LexError(line, f"herufi '{ch}' hairuhusiwi.",
                           f"the character '{ch}' is not allowed.")

    tokens.append(Token("EOF", None, line))
    return tokens


def format_tokens(tokens):
    return "\n".join(f"  line {t.line:<3} {t.kind:<8} {t.value!r}" for t in tokens)