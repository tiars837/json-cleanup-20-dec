import os
import shutil

PROGRAM = """'use strict';
const fs = require('node:fs');

// Read the whole input: a JSON array of record objects.
const records = JSON.parse(fs.readFileSync(0, 'utf8'));

// One pass: index the first record seen for each id. Later records
// with the same id are duplicates and are dropped, whatever they carry.
const firstById = new Map();
for (const record of records) {
  if (!firstById.has(record.id)) {
    firstById.set(record.id, record);
  }
}

// Sort the survivors by numeric id, so negatives and large safe
// integers order by value rather than as strings. Comparing with <
// and > keeps the order exact even at the safe-integer extremes.
const cleaned = [...firstById.values()].sort((a, b) =>
  a.id < b.id ? -1 : a.id > b.id ? 1 : 0
);

// Every field of each surviving record is preserved untouched.
process.stdout.write(JSON.stringify(cleaned));
"""


def main():
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    for name in os.listdir(output_dir):
        path = os.path.join(output_dir, name)
        if os.path.isdir(path) and not os.path.islink(path):
            shutil.rmtree(path)
        else:
            os.remove(path)
    entry_path = os.path.join(output_dir, "entry.txt")
    with open(entry_path, "w", encoding="utf-8") as f:
        f.write(PROGRAM)
    # Read back and check the gate: 1 to 1000 UTF-8 characters.
    with open(entry_path, encoding="utf-8") as f:
        written = f.read()
    assert written == PROGRAM
    assert 1 <= len(written) <= 1000
    assert written.strip()


if __name__ == "__main__":
    main()
