import hashlib
import json
import re
from pathlib import Path

def verify_bytes(raw,metadata):

    if not isinstance(metadata,dict):
        return False

    size = metadata.get("SizeBytes")
    expected = metadata.get("SHA256")

    if type(size) is not int or size < 0:
        return False

    if not isinstance(expected,str):
        return False

    if re.fullmatch(r"[0-9A-Fa-f]{64}",expected) is None:
        return False

    actual = hashlib.sha256(raw).hexdigest().upper()

    return len(raw) == size and actual == expected.upper()

def self_test():

    raw = b"Synthetic test data."

    metadata = {
        "SizeBytes":len(raw),
        "SHA256":hashlib.sha256(raw).hexdigest()
    }

    results = {
        "Matching content":verify_bytes(raw,metadata),

        "Modified content rejected":
            not verify_bytes(b"synthetic test data.",metadata),

        "Incorrect size rejected":
            not verify_bytes(
                raw,{**metadata,"SizeBytes":0}
            ),

        "Incorrect hash rejected":
            not verify_bytes(
                raw,{**metadata,"SHA256":"0"*64}
            ),

        "Malformed hash rejected":
            not verify_bytes(
                raw,{**metadata,"SHA256":"invalid"}
            ),

        "Invalid metadata rejected":
            not verify_bytes(raw,None)
    }

    if not all(results.values()):
        raise RuntimeError("Demonstration self-test failed")

    return results

def main():

    results = self_test()

    for name in results:
        print("[PASS]",name)

    root = Path(__file__).resolve().parent

    sample_path = root / "sample.txt"
    manifest_path = root / "sample_manifest.json"

    for path in [sample_path,manifest_path]:

        if (
            path.is_symlink()
            or path.resolve() != path
            or not path.is_file()
            or path.stat().st_size > 1024*1024
        ):
            raise RuntimeError("Invalid demo file")

    metadata = json.loads(
        manifest_path.read_text(encoding="utf-8")
    )

    if metadata.get("Filename") != "sample.txt":
        raise RuntimeError("Unexpected demo filename")

    matched = verify_bytes(
        sample_path.read_bytes(),metadata
    )

    print("Evidence integrity:", "MATCH" if matched else "MISMATCH")
    print("Self-tests passed:",len(results))

    if not matched:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
