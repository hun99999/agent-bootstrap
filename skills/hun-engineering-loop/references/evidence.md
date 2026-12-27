# When evidence is uncertain

Pick the relevant row. Keep valid results for independent claims. Preserve required checks.

| Observation | Next action |
| --- | --- |
| A command succeeded but selected nothing or skipped the case | Check discovery, filters and executed names. Run the missing case. A skipped case stays unverified even if other cases passed. |
| Reports disagree | Compare the target, inputs, runtime and exact command. Vary the first meaningful difference while holding the others fixed. Keep both observations until explained. |
| A retry passed after a failure | Preserve the failing input. Compare a nearby passing input or control timing and ordering. A single retry leaves the cause open. |
| A write timed out | Inspect the destination before repeating it. If the effect is unknown and repeating could duplicate it, stop that write and continue independent checks. |
| Parts passed separately | Exercise the smallest path through both parts. If a mock hides the boundary, move it to the external dependency. Check a failure the receiver must handle. |
| An improvement seems large | Compare the same workload, runtime and success criteria. Check correctness first, repeat with both orders and report the observed range. Limit claims to the measured stage. |
| Local proof covers only part of the request | Separate what was built, tested, installed, published or observed live. A build cannot establish user interaction. Keep missing access or approval explicit. |

On an assignment, return the tested state, command or artifact, observed result and remaining gap.
For example, “The parser accepted the sample. The import check selected zero cases. The importer
still needs a run with the same sample.” Preserve read-only limits and the original return channel.

## Reusing a costly check with uncommitted edits

Use existing evidence when it identifies the exact inputs. The same commit and list of modified
files can hide further edits. When that matters, [input_stamp.py](../scripts/input_stamp.py) can
compare selected working files without running tests, invoking Git or writing a record.

From the project root, use the script in the loaded skill. Choose relevant non-sensitive
regular files, including tests, fixtures, config and lockfiles as needed. Here is an example
for a Codex installation. For Claude Code, use the corresponding path under `~/.claude`.

```sh
tool="$HOME/.codex/skills/hun-engineering-loop/scripts/input_stamp.py"
stamp=$(python3 "$tool" -- src/reader.py tests/test_reader.py fixtures/empty.csv) &&
  printf '%s\n' "$stamp"
```

Keep the value with the command and its observed result. Compare the same inputs after the
run and again before reuse if the state may have changed.

```sh
python3 "$tool" --expect "$stamp" -- src/reader.py tests/test_reader.py fixtures/empty.csv
```

- Exit 0 on comparison means the selected paths, contents and executable bits match. Confirm
  the command, target, runtime, dependencies and actual assertions still apply.
- Exit 1 means a mismatch. Recheck affected claims. Exit 2 means the comparison was unavailable.
  Inspect the missing input or use direct proof. Do not expand scope to make the comparison work.

The tool cannot infer dependencies, see external state or recover an earlier snapshot. If the
file set can change, refresh the selection before comparing. Two matching
reads do not prove an uninterrupted run. Use an isolated target if writers overlap. Avoid passing
secrets or sharing private paths, output or file contents.
