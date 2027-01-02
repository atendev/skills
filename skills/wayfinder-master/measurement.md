# Measuring runs

Compare a similar amount of **verified work**. Use the same acceptance checks and comparable starting states. Ticket counts change when tasks are grouped. Check the existing ticket answers or run log for retries, review rounds, handoffs and unresolved defects. Say when scope, model or coverage differs.

Use `token-report.py` in this folder. For direct work or a solo runner, use `--current` in the chat that did the work. For a dispatched run use the [master and child tags](SKILL.md#token-report) instead. Neither mode needs a new map or a background process.

- Bound each window with `--since` at the request and `--until` immediately after verification. Use ISO timestamps with offsets. The start is inclusive and the end exclusive. Omit the end only for a live reading.
- For a comparison, capture the first command's `--json` output and pass it to the second with `--compare` and a file path, or `--compare -` on stdin. Keep snapshots local. The change is the second window minus the first.
- Elapsed time includes waiting. Count overlapping agents once for time. Token totals include cache reads, uncached input (including cache writes) and output. Native helper tokens are a subset. Untagged T3 delegates and other chats, including solo handoffs, fall outside the sample. Label partial results. Never claim a speedup from an incomplete run.

Report the observed differences and the result of the checks. Missing data or a different task cannot establish savings.
