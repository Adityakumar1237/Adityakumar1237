import hashlib


def calculate_hash(
        filepath,
        algorithm):

    hash_obj = hashlib.new(
        algorithm
    )

    with open(
            filepath,
            "rb") as file:

        while True:
            # OPTIMIZATION: Read in 4MB chunks instead of 4KB to massively speed up hashing of GB-sized ISOs
            chunk = file.read(4 * 1024 * 1024)

            if not chunk:
                break

            hash_obj.update(chunk)

    return hash_obj.hexdigest()


def md5(filepath):

    return calculate_hash(
        filepath,
        "md5"
    )


def sha1(filepath):

    return calculate_hash(
        filepath,
        "sha1"
    )


def sha256(filepath):

    return calculate_hash(
        filepath,
        "sha256"
    )