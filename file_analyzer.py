import os
from datetime import datetime


def analyze_file(filepath):

    info = {}

    info["Filename"] = os.path.basename(
        filepath
    )

    info["Extension"] = os.path.splitext(
        filepath
    )[1]

    size = os.path.getsize(
        filepath
    )

    info["Size KB"] = round(
        size / 1024,
        2
    )

    created = os.path.getctime(
        filepath
    )

    info["Created"] = str(
        datetime.fromtimestamp(
            created
        )
    )

    return info