import argparse
import json

from pathlib import Path

def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("session_file")

    args = parser.parse_args()

    session_path = Path(args.session_file)

    with session_path.open("r", encoding="utf-8") as file:
        session = json.load(file)

    results = analyze_session(session)

    print(json.dumps(results, indent=4, ensure_ascii=False))


if __name__ == "__main__":
    main()