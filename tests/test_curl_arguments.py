from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
CREDENTIAL_ARGUMENT = re.compile(
    r"""(-H|--header)[ =]"[^"]*(Token|Key|Authorization)[^"]*\$"""
    r"""|(-d|--data\S*)[ =]"[^"]*(pass|secret|token)[^"]*\$"""
    r"""|^(?!.*<\(printf).*[?&]token=\$""",
    re.IGNORECASE,
)


def test_scripts_pass_credentials_to_curl_through_a_file_descriptor():
    scripts = list(ROOT.glob("roles/*/templates/**/*.sh.j2"))
    assert scripts
    assert [
        f"{path.relative_to(ROOT)}:{number}"
        for path in scripts
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
        if CREDENTIAL_ARGUMENT.search(line)
    ] == []
