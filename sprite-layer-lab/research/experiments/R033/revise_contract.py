"""Append reviewed contract v2 before any raw-region observation or pair result."""
from pathlib import Path
import hashlib
import json

BASE = Path(__file__).resolve().parent
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def save(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def main():
    prior = BASE / "contracts/trial-v1.json"
    assert sha(prior) == "db5a7b109bfa1abe960d2a68cee7148be44ab052b32bb3fa0d7aa580050dad55"
    save(BASE / "reviews/astra-protocol-v1-review.json", {
        "source": "Actual existing /root/astra_art_review response; root transcription", "status": "REVISE_TWO_SEMANTIC_DETAILS_BEFORE_DECISION",
        "prior_contract_sha256": sha(prior), "copied_source_hashes_verified": 13,
        "requests": ["Fix entire grip/pommel/crossguard-wing envelope, shared weapon bound for both pairs", "Separate envelope exclusion from grasp status; ignore floating-point-only microgap"],
        "raw_or_pair_images_seen_this_review": False, "distances_computed": False})
    contract = json.loads(prior.read_text("utf-8"))
    contract["id"] = "R033-FIXED-REGISTRATION-CONTACT-REJECTION-v2"
    contract["supersedes_contract_sha256"] = sha(prior)
    contract["observation_protocol"]["hilt"] = "Conservative axis-aligned rectangle enclosing the ENTIRE hilt assembly: grip, whole pommel AND BOTH CROSSGUARD WINGS. Same single weapon observation for both pairs. If incomplete or no defensible boundary uncertainty bound, use null/UNKNOWN."
    contract["decision"]["numerical_epsilon_canonical_px"] = 1e-8
    contract["decision"]["reject"] = "Only both independently supported conservative full envelopes and post-padding separation >1e-8canonical pixel permit REJECT_FIXED_REGISTRATION_CONTACT. Numericalepsilon suppresses floating-point tail noise; it is not a loosened anatomy or art threshold."
    contract["decision"]["separate_fields"] = "Projected envelope exclusion, actual grasp axis, finger/palm depth and owner acceptance remain separate. All actual grip/contact confirmation remainsUNKNOWN; no overlap-to-PASS and no new biological verdict."
    save(BASE / "contracts/trial-v2.json", contract)
    save(BASE / "checks/contract-v2-amendment.json", {"status": "APPENDED_BEFORE_OBSERVATION_OR_RESULT", "v1_sha256": sha(prior), "v2_sha256": sha(BASE / "contracts/trial-v2.json"),
        "changes": ["Always include both guard wings", "Explicit1e-8canonical numericalepsilon", "Separate actual grasp and occlusion status"], "copied_inputs_changed": False, "image_calls": 0})
    print(sha(BASE / "contracts/trial-v2.json"))


if __name__ == "__main__":
    main()
