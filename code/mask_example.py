"""Idea only: mask names and addresses BEFORE any review text leaves your machine (for example to a cloud GPU notebook).
Keep the mapping file local and never upload it. Replace the placeholder lists with your own."""
import re

HOST_AND_STAFF_NAMES = ["ExampleHost", "ExampleCoHost"]              # from the listing data: host names, co-host names
LISTING_NAMES = ["Example Building Name"]
NAME_RE = re.compile(r"(?<![A-Za-z])(" + "|".join(map(re.escape, HOST_AND_STAFF_NAMES)) + r")(?![A-Za-z])")
ADDRESS_RE = re.compile(r"\b\d{2,5}\s+(?:[NSEW]\.?\s+)?[A-Z][a-z]+\s+(?:Ave|Avenue|St|Street|Blvd|Rd|Road)\b")
ZIP_RE = re.compile(r"\b606\d{2}\b")

def mask(text):
    text = NAME_RE.sub("[NAME]", text)
    text = ADDRESS_RE.sub("[ADDRESS]", text)
    text = ZIP_RE.sub("[ZIP]", text)
    for n in LISTING_NAMES:
        text = text.replace(n, "[LISTING]")
    return text

if __name__ == "__main__":
    print(mask("ExampleHost met us at 1234 N Example Ave, Chicago 60601 and the building was great."))
