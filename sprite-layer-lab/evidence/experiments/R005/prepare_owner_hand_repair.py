"""Owner feedback repair: retained complete BODY edit, using LEFT-only anatomy.

Additional retry authorized by new owner correction, outside the earlier two
F03 strategy retries. Never changes the already published diagnostic sources.
"""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json
from PIL import Image

root = Path(__file__).resolve().parent
project = root.parents[2]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

def put(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8', newline='\n') as f:
        if isinstance(value, str):
            f.write(value)
        else:
            json.dump(value, f, ensure_ascii=False, indent=2)
            f.write('\n')

original = root/'attempts/R005-NW-F05-BODY-A01/raw.png'
calibration = project/'evidence/experiments/R002/attempts/R002-RIGHT-CONTEXT-CALIB-A04/raw.png'
crop = root/'guides/LEFT-A04-owner-repair-reference.png'
box = [735, 580, 845, 755]
assert not crop.exists()
Image.open(calibration).convert('RGBA').crop(box).save(crop)
put(root/'contracts/owner-left-hand-repair-v1.json', {
    'created_at_utc': datetime.now(timezone.utc).isoformat(),
    'trigger': 'OWNER-F05-FREE-HAND-001: wrong free-hand chirality and unnatural arm/wrist bend',
    'source_body_sha256': sha(original),
    'reference': {'source': str(calibration), 'sha256': sha(calibration),
                  'crop_xyxy': box, 'crop_sha256': sha(crop),
                  'no_mirror_rotation': True,
                  'review': 'Astra LEFT_SUPPORTED medium confidence; dorsal/side visible thumb root and web. Relaxed hand reference, not a fist-pose guarantee.'},
    'additional_calls_authorized_by_new_owner_feedback': 1,
    'outside_previous_F03_two_retry_strategy': True,
    'preserve': 'Prior raw, reviews, recipes and V001/V002/V003 unchanged; new diagnostic version only.',
    'evaluation': ['LEFT thumb root/web and fingers independently readable',
                   'continuous shoulder-elbow-forearm-neutral wrist-palm chain',
                   'same elbow/forearm length and compatible perspective',
                   'preserve all body/lunge/clothing outside local repair',
                   'existing right-arm source remains unchanged'],
    'qualification': 'This repairs a newly reported local defect; it does not clear the existing F05 raw pose/scale FAIL or certify the 8-frame sequence.'
})
folder = root/'attempts/R005-NW-F05-BODY-A02'
folder.mkdir(exist_ok=False)
prompt = f'''Use case: precise-object-edit.
Asset: a complete BODY layer for an NW-facing white-haired swordsman sprite,1254x1254 RGBA with transparent background.

Image1 EDIT TARGET: {original}
Image2 LEFT-HAND ANATOMY REFERENCE ONLY: {crop}

Edit Image1 locally to repair the character's EMPTY ANATOMICAL LEFT forearm,wrist and hand beside the near hip. This is the only arm in the BODY layer. Its present fist has confused thumb topology and an awkward wrist bend. Replace that fist with a believable relaxed half-open LEFT hand,with gently curled distinct fingers and a clearly traceable left thumb root/web. The LEFT reference shows the thumb,web and dorsal-side structure; it is not an instruction to move this arm down into a standing pose. Do not copy a right hand or mirror a hand. Determine left-hand anatomy from the actual wrist roll and palm/dorsum surface,not a screen-side shortcut.

Keep the existing LEFT elbow position and the gray forearm bracer length. Make the sleeve-elbow-bracer-wrist-palm chain continuous. The wrist should be approximately neutral: the long axis of the palm continues the distal forearm axis naturally toward lower-right in this view,without a sharp sideways kink,folded-back palm,broken wrist or impossible elbow twist. A little natural finger flexion is fine; do not force a tight fist. Preserve the arm's existing counterbalance function and projected length. Keep the gray cuff/bracer; do not shorten the forearm to hide the anatomy.

Preserve the exact1254x1254 canvas,white hair,head,neck,navy coat,shoulder armor,belt,torso rotation,both legs,boots,lunge and margins. Preserve all pixels outside the elbow-to-hand repair as closely as possible. Keep the far anatomical RIGHT arm and sword absent: those are a separate retained layer. No extra arm or weapon. Same crisp dark line art,flat colors and two-step cel shading. No text,reference borders,floor,glow,checkerboard or opaque background.

Output one complete edited BODY layer on genuine transparency. Do not recenter,scale,crop or rotate the character. The new left hand must be anatomically readable at close zoom; merely attaching an ambiguous fist to the left shoulder is insufficient.'''
put(folder/'prompt.txt', prompt)
put(folder/'inputs.json', {
    'frame': 'F05', 'part': 'BODY', 'strategy': 'OWNER_LOCAL_LEFT_HAND_AND_WRIST_EDIT',
    'ordered_references': [
        {'role': 'EDIT TARGET', 'path': str(original), 'sha256': sha(original)},
        {'role': 'LEFT anatomy only; no right-hand reference', 'path': str(crop), 'sha256': sha(crop)}],
    'feedback_record': 'reviews/OWNER-F05-FREE-HAND-001.md',
    'original_pose_FAIL_preserved': True,
    'review_required_after_generation': True
})
with (root/'workflow-events.jsonl').open('a',encoding='utf-8') as f:
    f.write(json.dumps({'timestamp_utc': datetime.now(timezone.utc).isoformat(),
                        'step': 'S03', 'status': 'OWNER_REPAIR_PREREGISTERED',
                        'job': folder.name, 'contract': 'contracts/owner-left-hand-repair-v1.json'},ensure_ascii=False)+'\n')
print(folder)
