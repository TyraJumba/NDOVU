class NdovuError(Exception):
    def __init__(self, stage, message, line=0, col=0):
        super().__init__(message)
        self.stage, self.message, self.line, self.col = stage, message, line, col

    def __str__(self):
        return f"[{self.stage} Error] line {self.line}, col {self.col}: {self.message}"


class SemanticErrors(NdovuError):
    """Bundles every semantic error found in one program."""
    def __init__(self, errors):
        super().__init__("Semantic", f"{len(errors)} semantic error(s)")
        self.errors = errors

    def __str__(self):
        return "\n".join(str(e) for e in self.errors)