<!--CF:START-->
![competitive-programming-tracker](assets/banner.svg)

[![Codeforces profile](assets/card.svg)](https://codeforces.com/profile/LordOfTheSequence)
<!--CF:END-->

A personal training database and diagnosis system that syncs itself with Codeforces.

<<<<<<< HEAD
<!--CF:START-->
| Codeforces | [LordOfTheSequence](https://codeforces.com/profile/LordOfTheSequence) |
|---|---|
| Official rating | 884 (Newbie) |
| Max rating | 884 (Newbie) |
| Unique problems solved | 51 |
| Estimated skill | 950 · Low (preliminary) |
<!--CF:END-->

=======
>>>>>>> 6753d4a (update)
[Profile](PROFILE.md) · [Diagnosis](DIAGNOSIS.md)

## Setup
1. Create a GitHub repository and push this folder to its `main` branch (include the hidden `.github` folder).
2. If the workflow cannot push: **Settings → Actions → General → Workflow permissions → Read and write permissions**.
3. **Actions → Update tracker → Run workflow**.

No secrets or API keys are needed. Locally: `python scripts/main.py` (Python 3.11+).

## Layout
| Path | Content |
|---|---|
| `inbox/` | Your original files; never modified |
| `training/<rating>/<id>/` | `solution.py` and `review.md` |
| `contests/<division>/<contest>/` | One contest `review.md` and a folder per solved index |
| `data/` | JSON database, history snapshots, unresolved files |
| `templates/` | Source of new review forms |
| `scripts/`, `tests/` | Code and tests |

## Daily use
- **New problem:** solve it on Codeforces. Its folder and form appear at the next sync. To attach code, add it to `inbox/` as `4A.py` or `A. Watermelon.py`.
- **Review:** edit `review.md` on GitHub, keep one of `Yes` / `No`, and commit. Unanswered stays unanswered.
- **Contest:** problems solved during a rated, unofficial or virtual round go under `contests/`. Fill its `review.md`, copying section 4 once per problem. Contests with nothing solved get no folder; their rating still counts.
- **Unmatched file:** see `data/unresolved.json`, then map it in `data/overrides.json`.
- **Change account:** edit `config.json`.

## Automation
The workflow runs on every push to `main`, every 6 hours (GitHub may delay it) and on demand. It commits only real changes, and pushes made with the built-in token do not retrigger it. GitHub disables schedules in public repositories after 60 days without activity; re-enable it in the Actions tab if that happens.

## Estimated rating
- **Contest signal:** official rating plus the not-yet-applied new-account offsets (500, 350, 250, 150, 100, 50 over the first six rated contests).
- **Training signal:** median of your 10 hardest solves reviewed as AI level 0, minus 100 for untimed practice. Needs at least 5.
- **Blend:** contest weight is `min(0.85, max(0.5, contests / 8))`.
- **Confidence:** High needs 6 contests and 20 independent reviews; Medium needs 3 and 10; otherwise preliminary.

This is a transparent heuristic, not a statistical model; the 100-point penalty and the weights are judgement calls.

## Design decisions
- Official API only, spaced 2 s apart; all data is fetched before anything is written.
- Standard library only, so there is nothing to install or patch.
- Markdown forms are the single source of your answers; JSON is generated.
- The API gives no source code, so solutions come from `inbox/`.

## Limitations and next steps
No LLM interpretation layer yet. Editorial use and reasoning quality depend on honest forms. Gym solves count as training. Template changes apply to new forms only.