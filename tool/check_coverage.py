"""Filter LCOV records for generated Dart files, then enforce a line floor."""
import pathlib
import sys

floor = float(sys.argv[1])
raw = pathlib.Path("coverage/lcov.info").read_text()
retained = []
hits = lines = 0
for block in raw.split("end_of_record"):
    rows = block.strip().splitlines()
    source = next((r[3:] for r in rows if r.startswith("SF:")), None)
    if source is None or source.endswith((".g.dart", ".freezed.dart")):
        continue
    retained.append("\n".join(rows) + "\nend_of_record\n")
    hits += sum(int(r[3:]) for r in rows if r.startswith("LH:"))
    lines += sum(int(r[3:]) for r in rows if r.startswith("LF:"))
pathlib.Path("coverage/lcov.filtered.info").write_text("".join(retained))
if not lines:
    sys.exit("::error::No handwritten line coverage data found")
percent = 100 * hits / lines
print(f"Line coverage: {percent:.2f}% ({hits}/{lines} lines)")
if percent < floor:
    sys.exit(f"::error::Coverage {percent:.2f}% is below the required {floor:g}%")
