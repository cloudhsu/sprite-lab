# Project evidence format

## Lanes and schemas

- `candidates/` and `manual-review/` retain sanitized candidate JSON with candidate schema `1.0`. Destination intake applies its own privacy scan; only a separately authorized formal review can promote a candidate into an Eval or Skill change. Candidate export is independent of project proof.
- `project-evidence/<handoff_id>-r<revision>/` is a checked, immutable handoff directory using `cloudbox-evidence-handoff-1`; each project record uses `cloudbox-project-benefit-record-1`. The source project remains authority for source facts; this retained copy is selected evidence, not live source state. The handoff manifest is authority for selected membership and declares origin pairs and source refs; `EVIDENCE_MANIFEST.json`, `README.md` and `SHA256SUMS` bind the delivered bytes. Flat paths are used for new inputs.
- `receipts/` retains separate destination receipts only after actual destination review, privacy checks, and archive/register actions. The receipt-derived status comes from the immutable receipt, never inferred from export/check PASS. `CROSSWALK.json` is a regenerable view derived from receipts and has no authority to replace or rewrite them.

## Revisions and transfer

Normal candidate and project-evidence retention is readable and creates no ZIP. Existing legacy ZIPs remain frozen historical inputs. Published handoff revisions are immutable; changed content gets a new revision bound to the exact predecessor manifest hash. `bundle --project-path <project> --output <outside-evidence.zip>` explicitly creates a whole-evidence transfer archive; `check --root <archive> --bundle` checks transport integrity only. Bundle limits are 128 evidence files, 64 MiB selected evidence bytes, and a 66 MiB physical ZIP container (69,206,016 bytes).

## Canonical templates and instructions

Use the templates and references from the actually loaded `developing-eval` Skill directory: `assets/PROJECT_BENEFIT_RECORD.template.json`, `assets/PROJECT_EVIDENCE_HANDOFF.template.json`, `references/project-evidence-export.md`, and `SKILL.md`. Do not copy or fork a second schema.
