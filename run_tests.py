"""Executa todos os testes de tests/*.run e compara com tests/expected/*.txt.

Uso:
    python run_tests.py             # roda e compara
    python run_tests.py --update    # regrava as saídas esperadas (revise antes de commitar!)

Convenção: arquivos valid_*.run devem terminar com código 0;
           arquivos invalid_*.run devem terminar com código 1 (erro reportado).
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent
TESTS = ROOT / "tests"
EXPECTED = TESTS / "expected"


def run(path: Path) -> tuple[int, str]:
    proc = subprocess.run(
        [sys.executable, "-B", str(ROOT / "main.py"), str(path.relative_to(ROOT))],
        capture_output=True, text=True, encoding="utf-8", cwd=ROOT,
    )
    return proc.returncode, (proc.stdout + proc.stderr).replace("\r\n", "\n")


def main() -> int:
    update = "--update" in sys.argv
    EXPECTED.mkdir(exist_ok=True)
    failures = 0
    for path in sorted(TESTS.glob("*.run")):
        code, out = run(path)
        want_code = 0 if path.name.startswith("valid_") else 1
        exp_file = EXPECTED / f"{path.stem}.txt"
        if update:
            exp_file.write_text(out, encoding="utf-8", newline="\n")
        expected = exp_file.read_text(encoding="utf-8") if exp_file.exists() else None
        problems = []
        if code != want_code:
            problems.append(f"código de saída {code} (esperado {want_code})")
        if expected is None:
            problems.append("sem arquivo de saída esperada (use --update)")
        elif out != expected:
            problems.append("saída diferente da esperada")
        status = "OK  " if not problems else "FAIL"
        print(f"[{status}] {path.name}" + ("" if not problems else " - " + "; ".join(problems)))
        failures += bool(problems)
    total = len(list(TESTS.glob("*.run")))
    print(f"\n{total - failures}/{total} testes passaram.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
