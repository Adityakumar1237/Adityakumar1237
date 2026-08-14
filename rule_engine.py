SUSPICIOUS_PATTERNS = [

    "powershell",
    "cmd.exe",
    "base64",
    "download",
    "invoke"
]


def scan_text(content):

    findings = []

    text = content.lower()

    for pattern in SUSPICIOUS_PATTERNS:

        if pattern in text:

            findings.append(
                pattern
            )

    return findings