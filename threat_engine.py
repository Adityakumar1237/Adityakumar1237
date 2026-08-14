import os
import math

SUSPICIOUS_NAMES = [
    "crack", "keygen", "hack", "payload",
    "trojan", "backdoor", "ransom", "virus", "malware"
]


import collections

# ---------------------------
# ENTROPY CHECK (IMPORTANT)
# ---------------------------
def calculate_entropy(filepath):
    try:
        with open(filepath, "rb") as f:
            # OPTIMIZATION: Only sample the first 5 Megabytes for entropy on massive files
            # Reading GBs of ISO data into RAM will instantly freeze the application.
            data = f.read(5 * 1024 * 1024)

        if not data:
            return 0

        entropy = 0
        file_size = len(data)

        # OPTIMIZATION: Use C-based Collections.Counter instead of Python for loop
        freq = collections.Counter(data)

        for count in freq.values():
            p = count / file_size
            entropy -= p * math.log2(p)

        return entropy

    except:
        return 0


# ---------------------------
# MAIN ENGINE
# ---------------------------

import os

def calculate_threat_score(filepath):

    filename = os.path.basename(filepath).lower()

    score = 0
    indicators = []

    # 1. Generic Extension Detection (Supports ALL types of file extensions)
    _, ext = os.path.splitext(filename)
    if ext:
        ext_clean = ext.replace(".", "").upper()
        if ext_clean:
            indicators.append(f"File Type Detected: {ext_clean}")
    else:
        indicators.append("File Type Detected: UNKNOWN (No Extension)")

    # 2. Disk Image / Archive Files (User specifically requested ISO)
    if filename.endswith(".iso") or filename.endswith(".img") or filename.endswith(".vhd"):
        score += 20
        indicators.append("Virtual Disk Image Archive (ISO/IMG/VHD)")
        
    if filename.endswith(".zip") or filename.endswith(".rar") or filename.endswith(".7z") or filename.endswith(".tar"):
        score += 15
        indicators.append("Compressed Archive (ZIP/RAR/7Z)")

    # Dangerous extensions (Windows, Scripting, and Executables)
    if filename.endswith(".exe"):
        score += 25
        indicators.append("Executable File (EXE)")

    if filename.endswith(".bat") or filename.endswith(".cmd"):
        score += 30
        indicators.append("Script File (BAT/CMD)")

    if filename.endswith(".dll") or filename.endswith(".sys"):
        score += 30
        indicators.append("Windows Dynamic Library / System Driver (DLL/SYS)")

    if filename.endswith(".msi"):
        score += 25
        indicators.append("Windows Microsoft Installer (MSI)")

    if filename.endswith(".ps1"):
        score += 35
        indicators.append("PowerShell Script Binary (PS1)")

    if filename.endswith(".vbs") or filename.endswith(".scr"):
        score += 35
        indicators.append("Scripting / Screen Saver Executable (VBS/SCR)")

    # Cross-Platform Mobile Extensions (iOS / Android)
    if filename.endswith(".ipa"):
        score += 25
        indicators.append("iOS Application Archive (IPA)")

    if filename.endswith(".dylib"):
        score += 30
        indicators.append("iOS/macOS Dynamic Library (DYLIB)")

    if filename.endswith(".plist"):
        score += 10
        indicators.append("iOS/macOS Config Property List (PLIST)")

    if filename.endswith(".apk"):
        score += 25
        indicators.append("Android Application Package (APK)")

    if filename.endswith(".dex"):
        score += 30
        indicators.append("Android Dalvik Executable (DEX)")

    # macOS Platform Extensions
    if filename.endswith(".dmg") or filename.endswith(".pkg"):
        score += 25
        indicators.append("macOS Disk Image / Installer Package (DMG/PKG)")

    # Double extension attack
    if any(x in filename for x in [".pdf.exe", ".jpg.exe", ".doc.exe", ".pdf.ipa", ".pdf.apk"]):
        score += 40
        indicators.append("Double Extension Attack")

    # Suspicious keywords
    suspicious = ["crack", "hack", "keygen", "trojan", "virus", "payload", "cydia", "jailbreak", "rootkit"]

    for word in suspicious:
        if word in filename:
            score += 15
            if f"Keyword: {word}" not in indicators:
                indicators.append(f"Keyword: {word}")

    return score, indicators


def risk_level(score):

    if score < 20:
        return "LOW"
    elif score < 50:
        return "MEDIUM"
    else:
        return "HIGH"