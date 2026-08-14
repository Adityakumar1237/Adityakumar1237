from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)

from reportlab.lib.styles import (
    getSampleStyleSheet
)

import os

# Create reports folder automatically
os.makedirs(
    "reports",
    exist_ok=True
)


def generate_report(
        file_info,
        md5_hash,
        sha1_hash,
        sha256_hash,
        score,
        risk,
        indicators):

    filename = "reports/analysis_report.pdf"

    pdf = SimpleDocTemplate(filename)

    styles = getSampleStyleSheet()

    content = []

    # ================= TITLE =================
    content.append(
        Paragraph(
            "Threat Vision Report",
            styles['Title']
        )
    )

    content.append(Spacer(1, 20))

    # ================= FILE INFO =================
    content.append(
        Paragraph(
            "<b>File Information</b>",
            styles['Heading2']
        )
    )

    for key, value in file_info.items():

        content.append(
            Paragraph(
                f"{key}: {value}",
                styles['Normal']
            )
        )

    content.append(Spacer(1, 20))

    # ================= HASHES =================
    content.append(
        Paragraph(
            "<b>File Hashes</b>",
            styles['Heading2']
        )
    )

    content.append(
        Paragraph(
            f"MD5: {md5_hash}",
            styles['Normal']
        )
    )

    content.append(
        Paragraph(
            f"SHA1: {sha1_hash}",
            styles['Normal']
        )
    )

    content.append(
        Paragraph(
            f"SHA256: {sha256_hash}",
            styles['Normal']
        )
    )

    content.append(Spacer(1, 20))

    # ================= THREAT =================
    content.append(
        Paragraph(
            "<b>Threat Analysis</b>",
            styles['Heading2']
        )
    )

    content.append(
        Paragraph(
            f"Threat Score: {score}",
            styles['Normal']
        )
    )

    content.append(
        Paragraph(
            f"Risk Level: {risk}",
            styles['Normal']
        )
    )

    content.append(Spacer(1, 20))

    # ================= INDICATORS =================
    content.append(
        Paragraph(
            "<b>Threat Indicators</b>",
            styles['Heading2']
        )
    )

    if indicators:

        for item in indicators:

            content.append(
                Paragraph(
                    f"• {item}",
                    styles['Normal']
                )
            )

    else:

        content.append(
            Paragraph(
                "No suspicious indicators found.",
                styles['Normal']
            )
        )

    print("Saving report to:", filename)

    pdf.build(content)

    print("Report saved successfully!")

    return filename