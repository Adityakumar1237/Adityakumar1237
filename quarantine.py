import os
import shutil
import time

QUARANTINE_FOLDER = "quarantine"
os.makedirs(QUARANTINE_FOLDER, exist_ok=True)


def move_to_quarantine(filepath):

    try:
        filename = os.path.basename(filepath)

        # unique name to avoid overwrite
        unique_name = f"{int(time.time())}_{filename}"

        new_path = os.path.join(QUARANTINE_FOLDER, unique_name)

        shutil.copy2(filepath, new_path)

        return new_path

    except Exception as e:
        return str(e)