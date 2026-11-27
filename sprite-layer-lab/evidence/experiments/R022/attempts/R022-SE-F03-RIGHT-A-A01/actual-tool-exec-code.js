// @exec: {"yield_time_ms": 120000, "max_output_tokens": 500}
const prompt = String.raw`Use case: precise 2D game-sprite component generation from a fixed orthographic guide.
Generate exactly ONE square1024x1024 RGBA image with genuine transparent background. This is a SINGLE frame, not a sheet. Output ONLY the complete anatomical RIGHT upper arm from its shoulder attachment, elbow, gray forearm bracer, RIGHT gripping hand, sword handle, pommel, crossguard and complete straight blade. Keep the whole unoccluded component even where the real body will later cover it. No torso, head, hair, legs, other arm/hand, shoulder armor, labels, panels, ground or effects in the output.

Reference1 is the fixed EDIT TARGET and controls viewpoint, pose, placement, scale and full component silhouette. Convert the block proxy into crisp dark line art with fully filled flat colors and two-step cel shading. Dark navy fitted upper sleeve, curved gray forearm bracer, natural skin, dark leather grip and gray steel sword. Do not leave blocky 3D facets in finished art. Preserve the blank canvas; never enlarge or independently recenter the isolated arm to fill it. Camera is SE front three-quarter, orthographic pitch30 degrees. The selected attack phase is grip above the head. Follow the target projection, not a preferred straight-on hand view.

Reference2 is MATERIAL/LINE FINISH only; do not copy its crops as new objects or borrow any pose. Reference3 is anatomical RIGHT grip topology only: thumb opposition and finger wrap, not its wrist angle, camera, arm scale, blade direction or colored edge residue. Do not mirror it. If Reference4 is supplied, it is ONLY a same-coordinate neutral gray body context to understand where the shoulder attaches and the arm size relative to the torso. It supplies no new clothing or hand style. Reference1 remains the same target regardless of Reference4 availability. Do not render Reference4 or any part of its body in the output.

Right shoulder attachment is near(451.03,466.59), elbow bend(449.17,417.07), grip-axis reference(480.17,358.61), crossguard center(475.54,341.07), blade tip(428.03,161.02), pommel center(485.72,379.65) on the1024 square. These are projected guide coordinates, not permission to invent anatomy. The grip-axis reference is a proxy point between guard and pommel, NOT an anatomical wrist joint. Place a natural wrist mouth at the hand-to-bracer transition; no exact wrist-bone target is specified. Keep the shoulder, elbow, real wrist and palm anatomically connected; do not exchange hands or independently stretch bones. Keep a plausible neutral gripping wrist and correct right-thumb root. Fingers close around the handle between pommel and guard. The centerline from pommel through handle, guard center and blade tip is ONE straight axis. Guard is transverse. Preserve the projected blade extent; foreshortening is already in the target. No bent handle or blade/guard offset.

Finish all source surfaces, including the shoulder cap of the sleeve and currently hidden hand/weapon portions. No duplicate shoulder plate. Preserve clean anti-aliased alpha and consistent ink width; no background haze, magenta spill, white matte halo or image references printed into the asset. Exactly one raw result; no second cleaned version. Do not use any previous incorrect hand result as anatomy reference.

INPUT REFERENCES (in this order; inspect only these current-call files):
Image1 [EDIT_TARGET_COMPLETE_RIGHT_POSE]: D:\Cloud\sprite-lab\sprite-layer-lab\evidence\experiments\R022\inputs\01-complete-RIGHT-target1024.png
Image2 [MATERIAL_ONLY]: D:\Cloud\sprite-lab\sprite-layer-lab\evidence\experiments\R022\inputs\02-material-only.png
Image3 [RIGHT_GRIP_TOPOLOGY_NOT_CAMERA]: D:\Cloud\sprite-lab\sprite-layer-lab\evidence\experiments\R022\inputs\03-RIGHT-grip-anatomy-only.png`;
const refs = [
  "D:\\Cloud\\sprite-lab\\sprite-layer-lab\\evidence\\experiments\\R022\\inputs\\01-complete-RIGHT-target1024.png",
  "D:\\Cloud\\sprite-lab\\sprite-layer-lab\\evidence\\experiments\\R022\\inputs\\02-material-only.png",
  "D:\\Cloud\\sprite-lab\\sprite-layer-lab\\evidence\\experiments\\R022\\inputs\\03-RIGHT-grip-anatomy-only.png"
];
const result = await tools.image_gen__imagegen({
  prompt,
  referenced_image_paths: refs,
  transparent_background: true
});
store("R022_SE_F03_RIGHT_A_A01_imagegen_result", result);
text(JSON.stringify({
  output_hint: result.output_hint ?? null,
  result_keys: Object.keys(result),
  prompt_sha256_expected_from_wrapper: "c6f4b293fe1ce26e6da34f1b6f7c7a591af6bcefec113e9a6297a8d3257193a1"
}));
generatedImage(result);
