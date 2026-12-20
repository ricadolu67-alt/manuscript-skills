# Scientific Claim Language｜主张形式与核验的双轴

字段与枚举以 [check_record_schema.md](check_record_schema.md) 为准，审查汇总按 [review_status_rules.md](review_status_rules.md)。

`claim_basis` records what kind of evidence the manuscript *purports* to offer; `check_status` records what checking was **actually** done. Neither substitutes for the other.

| Claim basis | Allowed as manuscript wording ONLY if actual evidence supports it | Watch-out |
|---|---|---|
| `THEOREM_CLAIM` | Under assumptions A–C, we establish/prove... | A numbered theorem is not proof of correctness; distinguish sufficient vs necessary, local vs global. |
| `CONDITIONAL_DERIVATION` | Provided X holds, the model implies... | A conjectured geometric sufficiency remains an assumption. |
| `ASYMPTOTIC_DERIVATION` | In the limit epsilon→0 with parameters fixed... | Do not swap limits or infer finite-range uniformity. |
| `NUMERICAL_RESULT` | For tested parameters, numerical calculations yield... | Do not turn parameter sweep into complete phase diagram. |
| `PHYSICAL_MEASUREMENT` | Under instrument/protocol X, we observed... | Correlation not equivalent to isolated causal mechanism. |
| `EMPIRICAL_ASSOCIATION` | X is associated with Y in data set Z... | May not generalize to all settings, materials or tasks. |
| `MECHANISM_HYPOTHESIS` | The results are consistent with a mechanism in which... | State rival explanations and needed discriminating evidence. |

`check_status`: `PASS / FAIL / INCONCLUSIVE / NOT_CHECKED / UNAVAILABLE / NOT_APPLICABLE` is independent of the claim basis above.

**Mapping to the public ledger.** `assertion` (`ESTABLISHED / CONDITIONAL / NUMERICAL / CONJECTURED`) follows the evidence actually supporting the claim and its prerequisites. An established conclusion is not weakened merely because an additional independent review remains `NOT_CHECKED`. Conversely, an unread or merely unrefuted written proof does not by itself justify `ESTABLISHED`: record the unassessed claim and missing checks, and do not pass it to the author as established without a sufficient basis. A substantive failed or unresolved prerequisite can require restriction, `CONDITIONAL` status, or withholding the unsupported claim; use [strongest_claim.md](strongest_claim.md). An auxiliary check failure does not automatically invalidate an independently supported result. `THEOREM_CLAIM + NOT_CHECKED` is not `PASS`.

### Risk-based checks for proof-like manuscripts

Select the checks relevant to the claim: definitions and quantified domain; sufficient vs necessary; regularity and boundaries; limits and their order; special cases or counterexamples; supporting lemmas and citations. Reuse valid checks for unchanged inputs. This list is not a requirement to repeat every category for a local update; report the actual scope and independence of any check performed.

A `PASS` record covers one claim–check pair, method, version and scope. List all required checks and actual `check_record_id` links; one successful check does not establish the whole theorem or claim. Critical prerequisite failures or unresolved checks propagate through genuine `REQUIRES` relationships; auxiliary support and an explanatory link do not automatically invalidate independent observations. See [claim_dependency_map.md](claim_dependency_map.md).
