// @exec: {"yield_time_ms": 120000, "max_output_tokens": 500}
const packet = {
  prompt: "Create a SINGLE transparent 1254x1254 RGBA sprite sheet with an EXACT 3-column by 3-row grid, each cell exactly418x418 pixels. ONE character per occupied cell, cells1 through8 in reading order; bottom-right cell9 stays completely transparent. No labels, borders, panels, ground, shadows or effects in the result.\nReference1 supplies only the visible character identity features. Outfit target in BOTH cases is white hair, navy SHORT coat, gray shoulder armor and bracers, brown belt, dark trousers and rounded dark boots, clean dark linework and two-step 2D cel shading. Reference2 supplies the COMPLETE eight-phase action, fixed cell layout, W orthographic camera and placement. Follow reference2 for body proportions, limb pose and visibility; do not copy reference1's facing, pose or framing. No blocky 3D surfaces in finished art.\nAcross ALL cells keep the SAME apparent head/torso/boot sizes, character proportions, camera yaw180/pitch30, visual detail and whole-cell root placement. Movement must come from the given body pose, not zoom or recenter. Keep the full sword within its own cell; no body/weapon pixels crossing into a neighboring cell or cell9.\nAnatomical RIGHT holds one sword; anatomical LEFT is empty and balances naturally with a neutral wrist. Do not mirror hands. The marked right-chain grip is a grasp-centre proxy, not a wrist cuff. Continuous shoulder/elbow/wrist/hand and natural finger wrap; no duplicated limbs, bent blade axis or left-hand weapon. Hidden palm details stay hidden rather than twisting to show them.\nW is a strict SIDE profile facing screen-left. The nearest visible gray shoulder plate, navy sleeve and bracer belong to anatomical LEFT. The anatomical RIGHT sword arm is on the FAR side. In cells1,7,8 the nearest LEFT hand is EMPTY; never connect any weapon handle to that nearest bracer. Occlusion follows reference2. Keeping the full sword inside its own cell is an extent rule, NOT a requirement to expose its hidden parts. Do not move a far grip to the near side merely to make it visible. ONE continuous non-combat practice movement:\nCELL1 F01 relaxed standing in left profile. The nearest LEFT arm hangs with a clearly EMPTY relaxed hand. The FAR RIGHT arm, hand, handle and crossguard stay behind the torso/coat; there is NO visible handle or guard at the nearest hand. Only the small low silver blade fragments that emerge behind the legs in reference2 may be seen. Keep the complete original sword geometry hidden behind the occluder; do not shorten or relocate it.\nCELL2 F02 start lifting right elbow and grip toward head, knees prepare.\nCELL3 F03 right arm bent, grip above head, clear overhead windup, torso prepares.\nCELL4 F04 left lead foot steps into stance, torso rotates forward, right arm still raised/bent at the start of the downward movement.\nCELL5 F05 main downward-to-forward movement into left-lead lunge; bent weapon elbow transitions toward forward reach, free left hand may lower naturally.\nCELL6 F06 follow through lower forward, same lunge/support locations as cell5, sword lowered, no sudden foot reset.\nCELL7 F07 recover from lunge toward neutral. The nearest LEFT hand is clearly empty in front of the body; the FAR RIGHT grip recovers behind the torso. Only a low blade fragment may emerge between/behind the legs, following reference2. No weapon attached to the nearest bracer.\nCELL8 F08 return to the SAME neutral pose as cell1: nearest LEFT hand EMPTY, FAR RIGHT hand/handle/guard hidden behind torso, only the appropriate low silver blade fragments behind the legs visible. Do not reveal a handle at the nearest wrist.\nCELL9 EMPTY. Preserve reference2's grid. Exactly one sheet, one raw candidate; no alternates or cleaned copy. Technical guide marks must not appear in the sprite sheet.",
  transparent_background: true,
  referenced_image_paths: [
    "D:\\Cloud\\sprite-lab\\sprite-pose-lab\\evidence\\experiments\\R011\\inputs\\identity.png",
    "D:\\Cloud\\sprite-lab\\sprite-pose-lab\\evidence\\experiments\\R011\\guides\\W-action-atlas.png"
  ]
};
try {
  const result = await tools.image_gen__imagegen(packet);
  text(JSON.stringify({
    job_id: "POSE-R011-W-ATLAS-A-A01",
    output_hint: result.output_hint ?? null,
    image_calls: 1,
    requested_role_model: "gpt-6-luna",
    actual_tool_name: "tools.image_gen__imagegen",
    actual_model_info_exposed: result.model ?? result.model_name ?? result.metadata?.model ?? null
  }));
  generatedImage(result);
} catch (error) {
  text(JSON.stringify({
    job_id: "POSE-R011-W-ATLAS-A-A01",
    image_calls: 1,
    requested_role_model: "gpt-6-luna",
    actual_tool_name: "tools.image_gen__imagegen",
    error: String(error)
  }));
}