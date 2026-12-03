"""Foreground approval and terminal JSON delivery."""
import json
import sys


def is_terminal():
    return bool(sys.stdin.isatty() and sys.stdout.isatty())


def require_terminal():
    if not is_terminal():
        raise ValueError("a foreground terminal is required")


def approve(summary, *, check_terminal=True):
    if check_terminal and not is_terminal():
        return False
    print(summary)
    try:
        return input("Type APPROVE to continue: ") == "APPROVE"
    except EOFError:
        return False


def _render_json(value):
    return json.dumps(value, ensure_ascii=True, indent=2, sort_keys=True)


def display_json(value):
    """Show progress before the final report."""
    print(_render_json(value), flush=True)


def deliver_line(text, *, stream):
    """Return only after a complete line has been written and flushed."""
    line = text + "\n"
    if stream.write(line) != len(line):
        raise OSError("incomplete terminal report")
    stream.flush()


def deliver_json(value):
    deliver_line(_render_json(value), stream=sys.stdout)
