# Guard defect: spelled-out numbers

Both December 7 Prompt 5 runs returned this verbatim Item 7 quote:

> IEEPA tariff refunds, net of investment in price reductions for members, positively impacted gross margin by three basis points.

Run 1 cited `three basis points` and Run 2 cited `three`. The original
guard required a digit, so it rejected a real quotation with a traceable
number. The updated guard recognizes English cardinal number words,
including compound forms and scale words. A written citation must match
a number in the quote and in the frozen Item 7. The original digit and
verbatim-quote checks still apply.

| Same saved response, rechecked offline | Tariff claim before | Tariff claim after | Guarded assessment before and after |
|---|---|---|---|
| Run 1, `20261207-165530.guarded.json` | REJECTED, no numeric token | PASS, three matches the quote and source | insufficient_evidence |
| Run 2, `20261207-165547.guarded.json` | REJECTED, no numeric token | PASS, three matches the quote and source | does_not_support |

The original logs are preserved. The recheck required no API call. Unit
tests cover a written `three` that matches, `four` against a source that
says `three`, a digit citation, an invented number, and compound numbers.
