from file_analyzer import (
    analyze_file
)

from hash_analyzer import (
    md5,
    sha1,
    sha256
)

FILE = "samples/sample.txt"

print("\n=== FILE INFO ===")

data = analyze_file(FILE)

for key, value in data.items():

    print(
        f"{key}: {value}"
    )

print("\n=== HASHES ===")

print(
    "MD5:"
)

print(
    md5(FILE)
)

print(
    "\nSHA1:"
)

print(
    sha1(FILE)
)

print(
    "\nSHA256:"
)

print(
    sha256(FILE)
)