# Augur prototype entry point (churn analytics).
import argparse
import sys


def main(argv=None):
    parser = argparse.ArgumentParser(prog="Augur")
    parser.add_argument("--version", action="store_true")
    args = parser.parse_args(argv)
    if args.version:
        print("Augur 0.1.0-proto")
    else:
        print("Augur: prototype ready")
    return 0


if __name__ == "__main__":
    sys.exit(main())
