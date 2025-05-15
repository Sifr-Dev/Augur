# Augur prototype entry point (churn analytics).
import argparse
import sys

from .words import count_words


def greet(name):
    return f"hello, {name}"


def main(argv=None):
    parser = argparse.ArgumentParser(prog="Augur")
    parser.add_argument("--version", action="store_true")
    parser.add_argument("args", nargs="*")