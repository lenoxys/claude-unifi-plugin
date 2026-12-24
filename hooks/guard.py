"""Ask before a shell command that may change something through api.ui.com.

Commands recognized as read-only get no output, so the usual permissions apply. Anything else
that mentions the host asks. This catches mistakes; it is not a security barrier (see README).
"""
import json
import re
import shlex
import sys

HOST = "api.ui.com"
# Programs that send nothing to the API, even when the host is in their arguments.
HARMLESS = set("[ [[ : cat cd column cut date diff do done echo elif else esac export false fi for git grep head jq ls "
               "mkdir printf pwd read rg set sleep sort tail tee test then tr true uniq wc".split())
KEYWORDS = {"do", "then", "else", "elif", "if", "while", "until", "!", "{", "}", "time"}
CURL_FLAGS = set("--silent --show-error --fail --fail-with-body --get --globoff --include --head --compressed "
                 "--location --verbose --no-progress-meter --no-buffer --disable --http1.1 --http2".split())
CURL_VALUES = set("--max-time --connect-timeout --retry --retry-delay --retry-max-time --header --write-out "
                  "--output --request --url --url-query".split())
CURL_DATA = {"--data", "--data-raw", "--data-binary", "--data-urlencode"}
SHORT_FLAGS = set("sSfgiIqvLNG")
SHORT_VALUES = {"m": "--max-time", "H": "--header", "w": "--write-out", "o": "--output", "X": "--request", "d": "--data"}
ASSIGNMENT = re.compile(r"([A-Za-z_]\w*)=(.*)", re.S)
HEREDOC = re.compile(r"<<-?\s*(['\"]?)(\w+)\1([^\n]*)\n(.*?)^\s*\2[ \t]*$", re.S | re.M)
SUBSTITUTION = re.compile(r"\$\(([^()]*)\)")


class Unsure(Exception):
    pass


def flatten(text):
    """Drop comments and turn line breaks outside quotes into separators."""
    out, quote, i = [], None, 0
    while i < len(text):
        c = text[i]
        if c == "\\" and quote != "'":
            if text[i + 1:i + 2] != "\n":
                out.append(text[i:i + 2])
            i += 2
            continue
        if quote:
            quote = None if c == quote else quote
        elif c in "'\"":
            quote = c
        elif c == "#" and (i == 0 or text[i - 1] in " \t\n;"):
            while i < len(text) and text[i] != "\n":
                i += 1
            continue
        elif c == "\n":
            c = " ; "
        out.append(c)
        i += 1
    return "".join(out)


def check_curl(args, variables):
    def is_url(value):
        value = re.sub(r"\$\{?(\w+)\}?", lambda m: variables.get(m[1], m[0]), value)
        return re.match(r"https?://", value, re.I)

    reads_with_get = "--get" in args or any(re.fullmatch(r"-[sSfgiIqvLN]*G[sSfgiIqvLN]*", a) for a in args)
    args = iter(args)
    for arg in args:
        value = None
        if arg.startswith("--"):
            option = arg
            if option in CURL_FLAGS:
                continue
        elif arg.startswith("-") and len(arg) > 1:
            letters = arg[1:].lstrip("".join(SHORT_FLAGS))
            if not letters:
                continue
            option, value = SHORT_VALUES.get(letters[0]), letters[1:] or None
        elif is_url(arg):
            continue
        else:
            raise Unsure("curl has an argument that is not a clear URL")
        if option not in CURL_VALUES | CURL_DATA:
            raise Unsure("curl uses an option that is not known to be read-only")
        value = next(args, "") if value is None else value
        if option == "--request" and value.upper() not in ("GET", "HEAD"):
            raise Unsure("curl uses a method other than GET")
        if option in CURL_DATA and not reads_with_get:
            raise Unsure("curl sends data")
        if option == "--header" and "method-override" in value.lower():
            raise Unsure("curl overrides the request method")
        if option == "--url" and not is_url(value):
            raise Unsure("curl has an argument that is not a clear URL")


def check_command(words, variables):
    while words and (words[0] in KEYWORDS or ASSIGNMENT.match(words[0])):
        found = ASSIGNMENT.match(words[0])
        if found:
            name, value = found.groups()
            if re.search(r"(^|\s)-", value):
                raise Unsure("a variable holds command options")
            variables[name] = value
        words = words[1:]
    if not words:
        return
    program = words[0].rsplit("/", 1)[-1]
    if program == "export":
        check_command(words[1:], variables)
    elif program in ("curl", "curl.exe"):
        check_curl(words[1:], variables)
    elif program in HARMLESS or words[0] in variables or words[:3] == ["python3", "-m", "json.tool"]:
        if words[0] in variables:
            raise Unsure("the program comes from a variable")
    else:
        raise Unsure(f"'{program[:30]}' may send a request that cannot be checked")


def check_script(text, variables):
    def heredoc(found):
        quoted, _, rest, body = found.groups()
        if not quoted and re.search(r"\$\(|`", body):
            raise Unsure("a here-document runs commands")
        return rest

    def substitution(found):
        check_script(found[1], variables)
        return "$_"

    text, count = HEREDOC.subn(heredoc, text), 1
    text = text[0]
    while count:
        text, count = SUBSTITUTION.subn(substitution, text)
    if re.search(r"\$\(|`|[<>]\(", re.sub(r"'[^']*'", "", text)):
        raise Unsure("the command is built by another command")
    text = re.sub(r"(?<=\s)\d?>&\d|(?<=\s)\d(?=[<>])", "", flatten(text))
    lexer = shlex.shlex(text, posix=True, punctuation_chars="();<>|&")
    lexer.whitespace_split, lexer.commenters = True, ""
    words, tokens = [], iter(lexer)
    for token in tokens:
        if set(token) <= set("();|&"):
            check_command(words, variables)
            words = []
        elif set(token) <= set("();<>|&"):
            next(tokens, None)  # redirection target
        else:
            words.append(token)
    check_command(words, variables)


def reason(command):
    """Why the command needs a confirmation, or None."""
    if HOST not in re.sub(r"['\"\\]", "", command).lower():
        return None
    try:
        check_script(command, {})
    except Unsure as why:
        return str(why)
    except Exception:
        return "the command could not be analyzed"
    return None


if __name__ == "__main__":
    why = reason(str((json.load(sys.stdin).get("tool_input") or {}).get("command") or ""))
    if why:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": f"UniFi: this may change your network ({why}). Check the command before you allow it.",
        }}))
