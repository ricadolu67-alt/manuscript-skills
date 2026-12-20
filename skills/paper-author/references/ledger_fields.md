# Ledger fields the author reads

The full schema lives with `science-ledger` (`ledger_schema.md`). The author reads only `LEDGER_PUBLIC.md`. Its author-facing fields follow the manuscript language (English by default).

| Field | Meaning | How to use it |
|---|---|---|
| P1 `core_contribution`, `reader_change` | The headline and what changes for the reader | The spine of the introduction |
| P2 `S#` | Shared setting: model, oracle, notation | State once in the setting/methods section. Entries marked `accounting: yes` are conventions for judging matches: mention once in a natural sentence, not as a formal definition or recurring tag |
| `role` | `DECISIVE / SUPPORTING / EXTENSION / CLASSICAL` | Scientific weight. Classical results are cited, not claimed |
| `statement` | The strongest true version | The source of formal theorem/proposition statements |
| `assertion` | `ESTABLISHED / CONDITIONAL / NUMERICAL / CONJECTURED` | Determines verb strength |
| `truth_conditions` | Conditions without which the statement becomes false | Belong inside formal statements; prose refers to them naturally |
| `reader_condition` | Conditions a typical peer needs to interpret the claim correctly, or `none`; combine concisely without a fixed count limit | Retain their full meaning wherever the abstract or introduction states the claim |
| `plain_reading` | What the claim means, in a peer's words | Raw material for the abstract and introduction |
| `mechanism` | Why it is true, in one sentence | Grows into the explanation paragraph after the main result |
| `surprise` | What is counter-intuitive about it | A candidate opening |
| `story_role` | `setup` / `payoff` / `aside` | Helps organize narrative flow; does not override scientific importance |
| `prior_work` | Closest precedent and exact supported difference | Related work and comparison table |
| `do_not_say` | The nearest stronger claim that is false | A fence: avoid it, do not print it |
| P4 implications | Consequences, improvements and separations worth stating | Cover all in-scope implications in a full manuscript; local tasks consume the relevant subset |
| P5 relations | Dependencies that constrain presentation order | Section and theorem order |
| P6 open problems | Genuine scientific open questions | Discussion |
| P7 proof units | Public proof text, by claim | Appendix proofs |
