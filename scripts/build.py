#!/usr/bin/env python3
"""Build the portable Sage Midnight exports with Python 3.11 or newer."""

import argparse
import json
from pathlib import Path

from sage_core import compile_system

SOURCE = Path(__file__).resolve().parents[1] / "design-system"


def exports(source):
    system = compile_system(source, "sage")
    # Adapter usage belongs to the integrating application.
    presentation = system.presentation.catalog()
    for token in presentation.values():
        del token["consumers"]
    tokens = {"theme": "sage", "symbols": "unicode",
              "presentation": presentation, "semantic_states": system.states}
    return {"colors.json": json.dumps(system.colors, indent=2) + "\n",
            "tokens.json": json.dumps(tokens, indent=2, ensure_ascii=False) + "\n"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail on missing or stale exports")
    args = parser.parse_args()
    directory = SOURCE / "generated"
    if not args.check:
        directory.mkdir(exist_ok=True)
    for name, content in exports(SOURCE).items():
        path = directory / name
        if args.check:
            if not path.is_file() or path.read_bytes() != content.encode():
                parser.exit(1, f"Stale {name}. Run python3 scripts/build.py.\n")
        else:
            path.write_bytes(content.encode())


if __name__ == "__main__":
    main()
