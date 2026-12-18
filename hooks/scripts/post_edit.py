#!/usr/bin/env python3
"""No-op post-edit hook worker."""

import sys

import hooklib


def main():
    data = hooklib.load()
    if data is None:
        return 0
    # path = hooklib.file_path(data)  # the file just written/edited, when you need it
    hooklib.allow()
    return 0


if __name__ == "__main__":
    sys.exit(main())
