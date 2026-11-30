// @exec: {"yield_time_ms": 120000, "max_output_tokens": 700}
const checked = await tools.exec_command({
  cmd: "python -X utf8 dispatch.py --arm B --claim",
  workdir: String.raw`D:\Cloud\sprite-lab\sprite-pose-lab\evidence\experiments\R001`, login: false,
  sandbox_permissions: "require_escalated",
  justification: "Execute only the reviewed pose-lab job guard; one image call, no retries.",
  max_output_tokens: 5000
});
if (checked.exit_code !== 0) throw new Error("Pose preflight/hold/destination/once-only guard failed; no image call");
const packet = JSON.parse(checked.output);
const result = await tools.image_gen__imagegen(packet);
store("POSE_R001_B_exact_result", result);
text(JSON.stringify({output_hint:result.output_hint??null,result_keys:Object.keys(result),ordered_reference_paths:packet.referenced_image_paths,transparent_background:packet.transparent_background}));
generatedImage(result);
