"""Build data/simple/voyA_q_gly and voyB_q_gly from the ZL transliteration.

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
SAMPLE_WORDS = 1700  # half to fit the key, half to test it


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


def read_words(path):
    """Paragraph words by Currier language, without line-initial y/d/s."""
    page_language, words = {}, {"A": [], "B": []}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if m := re.match(r"<(f\w+)>\s+<!(.*)>", line):
            page_language[m[1]] = dict(re.findall(r"\$(\w)=(\w)", m[2])).get("L")
        m = re.match(r"<(f\w+)\.(\w+),(.)(P)\w?>\s*(.*)", line)
        if not m or page_language.get(m[1]) not in words:
            continue
        text = m[5].replace("<->", ".")
        starts_paragraph = "<%>" in text
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)  # keep the first reading
        text = re.sub(r"[{}'\s]", "", text)
        row = [w for w in re.split("[.,]", text) if re.fullmatch("[a-z]+", w)]
        if row and not starts_paragraph and len(row[0]) > 1 and re.match("y|d|s(?!h)", row[0]):
            row[0] = row[0][1:]
        words[page_language[m[1]]] += row
    return words


def encode(words):
    return " ".join(" ".join(w) + " _" for w in words)


def main():
    fetch_source()
    for language, words in read_words(SOURCE).items():
        split = [GLYPH.findall(w) for w in words]
        counts = collections.Counter(g for w in split for g in w)
        common = {g for g, _ in counts.most_common(23)}
        split = [w for w in split if all(g in common for g in w)]
        start = len(split) // 2 - SAMPLE_WORDS // 2
        sample = split[start : start + SAMPLE_WORDS]
        half = SAMPLE_WORDS // 2
        out = DATA / "simple" / f"voy{language}_q_gly"
        out.write_text(encode(sample[:half]) + "\n" + encode(sample[half:]))
        print("wrote", out)


if __name__ == "__main__":
    main()
