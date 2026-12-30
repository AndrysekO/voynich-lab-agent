"""Build the manuscript samples in data/simple and data/table from the ZL transliteration.

Downloads data/ZL3b-n.txt from voynich.nu when it is missing and checks its
SHA-256, so every run starts from the same file.
"""

import collections
import hashlib
import re
import ssl
import sys
import urllib.request
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
SOURCE = DATA / "ZL3b-n.txt"
SOURCE_URL = "https://www.voynich.nu/data/ZL3b-n.txt"
SOURCE_SHA256 = "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"
GLYPH = re.compile(r"c[tkpf]h|ch|sh|i+[nrlm]|e+|.")
PREFIX = re.compile(r"(?:q?o|y|d|s|l|r)?(?:c[tkpf]h|[tkpf])?(?:ch|sh)?")
SAMPLE_WORDS = 1700  # half to fit the key, half to test it
TABLE_WORDS = 8000
TABLE_MIN_COUNT = 3


def ssl_context():
    """Default TLS context, falling back to the system CA bundle.

    The python.org installer on macOS ships without CA certificates until
    "Install Certificates.command" is run; /etc/ssl/cert.pem covers that case.
    """
    paths = ssl.get_default_verify_paths()
    if not (paths.cafile or paths.capath) and Path("/etc/ssl/cert.pem").exists():
        return ssl.create_default_context(cafile="/etc/ssl/cert.pem")
    return ssl.create_default_context()


def download():
    print("downloading", SOURCE_URL)
    # The server answers 406 to urllib's default User-Agent.
    request = urllib.request.Request(SOURCE_URL, headers={"User-Agent": "voynich-lab"})
    try:
        with urllib.request.urlopen(request, timeout=60, context=ssl_context()) as response:
            return response.read()
    except OSError as e:  # URLError, HTTPError and timeouts
        sys.exit(f"error: could not download {SOURCE_URL}: {e}\n"
                 f"Download it by hand to {SOURCE} and run this script again.")


def fetch_source():
    """Download the transliteration if needed and stop unless its hash matches."""
    content = SOURCE.read_bytes() if SOURCE.exists() else download()
    digest = hashlib.sha256(content).hexdigest()
    if digest != SOURCE_SHA256:
        where = SOURCE if SOURCE.exists() else SOURCE_URL
        sys.exit(f"error: {where} has SHA-256 {digest},\n"
                 f"expected {SOURCE_SHA256}.\n"
                 "The transliteration changed, so the results would not be comparable. Stopping.")
    if not SOURCE.exists():
        SOURCE.write_bytes(content)
        print("wrote", SOURCE)


def read_lines(path):
    """Yield (Currier language, starts a paragraph, words) for each paragraph line."""
    page_language = {}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if m := re.match(r"<(f\w+)>\s+<!(.*)>", line):
            page_language[m[1]] = dict(re.findall(r"\$(\w)=(\w)", m[2])).get("L")
        m = re.match(r"<(f\w+)\.(\w+),(.)(P)\w?>\s*(.*)", line)
        if not m or page_language.get(m[1]) not in ("A", "B"):
            continue
        text = m[5].replace("<->", ".")
        starts_paragraph = "<%>" in text
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)  # keep the first reading
        text = re.sub(r"[{}'\s]", "", text)
        words = [w for w in re.split("[.,]", text) if re.fullmatch("[a-z]+", w)]
        if words:
            yield page_language[m[1]], starts_paragraph, words


def strip_line_start(words, letters):
    """Drop a line-initial letter that seems to mark the line, not to belong to the word."""
    first = words[0]
    if len(first) > 1 and first[0] in letters and not first.startswith("sh"):
        first = first[1:]
    return [first, *words[1:]]


def split_word(word):
    """Split a word into the prefix and suffix that the table cipher solver works with."""
    m = PREFIX.match(word)
    prefix, suffix = m[0], word[m.end():]
    return (prefix, suffix) if prefix and suffix else ("-", "-")


def encode(words):
    return " ".join(" ".join(w) + " _" for w in words)


def write_simple(lines):
    """Samples for the simple substitution test, one glyph at a time."""
    words = {"A": [], "B": []}
    for language, starts_paragraph, row in lines:
        words[language] += row if starts_paragraph else strip_line_start(row, "yds")
    for language in words:
        split = [GLYPH.findall(w) for w in words[language]]
        counts = collections.Counter(g for w in split for g in w)
        common = {g for g, _ in counts.most_common(23)}
        split = [w for w in split if all(g in common for g in w)]
        start = len(split) // 2 - SAMPLE_WORDS // 2
        sample = split[start : start + SAMPLE_WORDS]
        half = SAMPLE_WORDS // 2
        save(DATA / "simple" / f"voy{language}_q_gly",
             encode(sample[:half]) + "\n" + encode(sample[half:]))


def write_table(lines):
    """Samples for the table cipher test, one word at a time.

    First lines of paragraphs are left out, and so is a line-final m, because
    both follow their own rules. Words rarer than TABLE_MIN_COUNT become gaps (-1).
    """
    words = {"A": [], "B": []}
    for language, starts_paragraph, row in lines:
        if starts_paragraph:
            continue
        row = strip_line_start(row, "ydst")
        if len(row[-1]) > 1:
            row[-1] = row[-1].removesuffix("m")
        words[language] += row
    for language in words:
        sample = words[language][:TABLE_WORDS]
        counts = collections.Counter(sample)
        kept = [w for w in dict.fromkeys(sample) if counts[w] >= TABLE_MIN_COUNT]
        number = {w: i for i, w in enumerate(kept)}
        out = [f"{len(kept)} {len(sample)}"]
        out += [" ".join((w, *split_word(w))) for w in kept]
        out.append(" ".join(str(number.get(w, -1)) for w in sample))
        save(DATA / "table" / f"voy{language}.tok", "\n".join(out) + "\n")


def save(path, text):
    path.write_text(text)
    print("wrote", path)


def main():
    fetch_source()
    lines = list(read_lines(SOURCE))
    write_simple(lines)
    write_table(lines)


if __name__ == "__main__":
    main()