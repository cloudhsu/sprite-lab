// @exec: {"yield_time_ms": 120000, "max_output_tokens": 700}
const checked = await tools.exec_command({cmd: "python -B -X utf8 sprite-pixel-lab/tools/reference_context_trial.py packet --job PIXEL-R011-ORIGINAL-A02", shell: "C:\\Windows\\System32\\cmd.exe", login: false, workdir: "D:\\Cloud\\sprite-lab", sandbox_permissions: "require_escalated", justification: "Consume the reviewed one-use R011 image-input ticket and read the exact packet.", max_output_tokens: 2500});
if (checked.exit_code !== 0) throw new Error("Guarded file packet refused: " + checked.output);
const verified = JSON.parse(checked.output);
if (verified.job_id !== "PIXEL-R011-ORIGINAL-A02" || verified.packet_sha256 !== "8a13968bfd581c2b16f40594c1f434a51b6943b46b7f0c11ece7908af77c55d8" || !verified.packet || typeof verified.packet.prompt !== "string" || verified.packet.transparent_background !== true || !Array.isArray(verified.packet.referenced_image_paths) || verified.packet.referenced_image_paths.length !== 1 || Object.keys(verified.packet).sort().join(",") !== "prompt,referenced_image_paths,transparent_background") throw new Error("Wrong job/hash/packet structure");
const startedAt = new Date().toISOString(), startedMs = Date.now();
try {
  const result = await tools.image_gen__imagegen(verified.packet);
  text({job_id: "PIXEL-R011-ORIGINAL-A02", packet_sha256: verified.packet_sha256, started_at_utc: startedAt, ended_at_utc: new Date().toISOString(), image_tool_elapsed_ms: Date.now()-startedMs, image_calls: 1, output_hint: result.output_hint, requested_role_model: "gpt-6-luna", backing_image_model: "UNKNOWN"});
} catch (error) {
  text({job_id: "PIXEL-R011-ORIGINAL-A02", packet_sha256: verified.packet_sha256, started_at_utc: startedAt, ended_at_utc: new Date().toISOString(), image_tool_elapsed_ms: Date.now()-startedMs, image_calls: 1, error: String(error)});
}
