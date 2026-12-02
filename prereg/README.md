# Pre-registrations, results notes and schedule logs

Copied from the research notebook and lightly redacted for publication: machine names are replaced by labels (amd-1
and amd-2 are the two machines of the determinism class used in §§4–5; intel-1 is a second class, used only in the
addendum's B replication; cpu3 was not used),
and a few lines about the job scheduler or local files are replaced by a marker or shortened. Nothing about designs,
predictions, probabilities or outcomes was changed. Because of the redaction, the SHA-256 hashes recorded at
registration time do not apply to these copies. They apply to the originals, and the two scorers are shipped
unredacted in `../repro/frozen_scorers/`, where `reproduce_numbers.py` checks their hashes.

| File | What | Registered |
|---|---|---|
| expRP_evolved_credit_window.md | Exp RP pre-registration: RP-0..RP-6b | frozen 2026-11-30 23:34:42 (commit efa4cff) |
| expRP_RESULTS.md | Exp RP results note, written at scoring (incidents, RP-4 deviation, exploratory section) | 2026-12-01 4:42–4:46 |
| expRPTX_window_transplant.md | Exp RP-TX pre-registration: TX-G..TX-6, with the pre-freeze red-team responses | frozen 2026-12-01 4:55:58 (commit c36b92c) |
| expRPTX_RESULTS.md | Exp RP-TX results note, written at scoring | 2026-12-01 7:11 |
| expRPA_addenda.md | Addenda A and B pre-registration (paper §11), with the pre-freeze red-team responses | frozen 2026-12-01 14:30:26 (commit fed822f) |
| expRPA_redteam.md | The pre-freeze red-team of the addenda, by an independent agent | 2026-12-01 |
| schedule_log_RP_pilot.txt, schedule_log_RP_main.txt, schedule_log_TX.txt, schedule_log_addenda.txt | job start / finish / failure times from the scheduler, filtered (free-memory and temperature fields dropped from the addenda log) | |

Registered SHA-256 (of the unredacted originals):

| File | SHA-256 |
|---|---|
| expRP_evolved_credit_window.md | 9962fc0badf3db549d22e4450582d74846e5c7f2aa6f71878f95600537b56752 |
| rp_score.py | 05d0090761698b293d2dae33984a5c6179d060b153c3801abaf0e86df5f8cf77 |
| expRPTX_window_transplant.md | dda5e4a19798c4b16fc07f1c45f2a4a717048bb9d36e1876ccc2241283c9ce8c |
| tx_score.py | 4a6b76ce88eb8c43b08892e3c30b7fde096519328d499fd47ef82b04c3084f13 |
| expRPA_addenda.md | 59d57cfc83194bb09e784f41da0cabdb616f9e0418857dbec6062149547afffa |
| rpa_score.py | 5d38e64f45a4ac0385fe80c61e3f4a8b5aa1c932165d1f310c9ff3e77d9193c1 |

Notes:
- The first Exp RP job started at 23:35:01 (pilot), 19 seconds after the freeze commit; the first Exp RP-TX job started
  at 4:56:16, 18 seconds after its freeze commit (`schedule_log_*`).
- Incident 1 shows in `schedule_log_RP_main.txt` as the scheduler crash at about 2:19 and the restart at 2:20:32,
  which reran the 7 killed jobs among the 66 not yet finished. Incident 2 shows as the FAILED lines at 3:58–4:00.
- The results notes are working notes written at scoring time; the paper is the reference version. One statement in
  `expRP_RESULTS.md` is superseded: its exploratory table uses only one of the two agent groups in diag.csv, which is
  the whole population in these runs (the other group has 0 agent-steps in every run), so its numbers are unaffected.
- The first addendum job started at 14:30:49, 23 seconds after the addenda freeze commit. In the addenda files, scorer
  keys and file names keep the original class names: `AMD` is amd-1/amd-2 and `msi` is intel-1.
