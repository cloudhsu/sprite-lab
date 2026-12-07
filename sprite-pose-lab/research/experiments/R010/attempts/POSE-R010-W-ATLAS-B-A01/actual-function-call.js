// @exec: {"yield_time_ms": 120000, "max_output_tokens": 1800}
const packet={"prompt": "Create a SINGLE transparent 1254x1254 RGBA sprite sheet with an EXACT 3-column by 3-row grid, each cell exactly418x418 pixels. ONE character per occupied cell, cells1 through8 in reading order; bottom-right cell9 stays completely transparent. No labels, borders, panels, ground, shadows or effects in the result.\nReference1 supplies only the visible character identity features. Outfit target in BOTH cases is white hair, navy SHORT coat, gray shoulder armor and bracers, brown belt, dark trousers and rounded dark boots, clean dark linework and two-step 2D cel shading. Reference2 supplies the COMPLETE eight-phase action, fixed cell layout, W orthographic camera and placement. Follow reference2 for body proportions, limb pose and visibility; do not copy reference1's facing, pose or framing. No blocky 3D surfaces in finished art.\nAcross ALL cells keep the SAME apparent head/torso/boot sizes, character proportions, camera yaw180/pitch30, visual detail and whole-cell root placement. Movement must come from the given body pose, not zoom or recenter. Keep the full sword within its own cell; no body/weapon pixels crossing into a neighboring cell or cell9.\nAnatomical RIGHT holds one sword; anatomical LEFT is empty and balances naturally with a neutral wrist. Do not mirror hands. The marked right-chain grip is a grasp-centre proxy, not a wrist cuff. Continuous shoulder/elbow/wrist/hand and natural finger wrap; no duplicated limbs, bent blade axis or left-hand weapon. Hidden palm details stay hidden rather than twisting to show them.\nW is a strict SIDE profile facing screen-left. Preserve anatomical right sword even if the torso occludes the far arm. Do not mirror E or pull the far shoulder/hand to the near side. ONE continuous non-combat practice movement:\nCELL1 F01 relaxed standing, right hand low, sword points mostly down close beside the body, not a sideways thrust.\nCELL2 F02 start lifting right elbow and grip toward head, knees prepare.\nCELL3 F03 right arm bent, grip above head, clear overhead windup, torso prepares.\nCELL4 F04 left lead foot steps into stance, torso rotates forward, right arm still raised/bent at the start of the downward movement.\nCELL5 F05 main downward-to-forward movement into left-lead lunge; bent weapon elbow transitions toward forward reach, free left hand may lower naturally.\nCELL6 F06 follow through lower forward, same lunge/support locations as cell5, sword lowered, no sudden foot reset.\nCELL7 F07 recover from lunge, bring grip back beside body, return toward neutral stance.\nCELL8 F08 return to the SAME neutral pose and down-held sword as cell1.\nCELL9 EMPTY. Preserve reference2's grid. Exactly one sheet, one raw candidate; no alternates or cleaned copy. Technical guide marks must not appear in the sprite sheet.", "transparent_background": true, "referenced_image_paths": ["D:\\Cloud\\sprite-lab\\sprite-pose-lab\\evidence\\experiments\\R010\\inputs\\B-head-identity.png", "D:\\Cloud\\sprite-lab\\sprite-pose-lab\\evidence\\experiments\\R010\\guides\\W-action-atlas.png"]};
try {
  const result = await tools.image_gen__imagegen(packet);
  text(JSON.stringify({
    job_id: "POSE-R010-W-ATLAS-B-A01",
    output_hint: result.output_hint ?? null,
    image_calls: 1,
    requested_role_model: "gpt-6-luna",
    actual_tool_name: "tools.image_gen__imagegen",
    actual_model_info_exposed: result.model ?? result.model_name ?? result.metadata?.model ?? null
  }));
  generatedImage(result);
} catch (error) {
  text(JSON.stringify({
    job_id: "POSE-R010-W-ATLAS-B-A01",
    output_hint: null,
    image_calls: 1,
    requested_role_model: "gpt-6-luna",
    actual_tool_name: "tools.image_gen__imagegen",
    error: String(error)
  }));
}
