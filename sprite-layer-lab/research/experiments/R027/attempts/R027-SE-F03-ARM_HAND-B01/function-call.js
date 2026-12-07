// @exec: {"yield_time_ms": 120000, "max_output_tokens": 600}
const packetPath = String.raw`D:\Cloud\sprite-lab\sprite-layer-lab\evidence\experiments\R027\attempts\R027-SE-F03-ARM_HAND-B01\tool-packet.json`;
const read = await tools.exec_command({
  cmd: `python -c "from pathlib import Path; print(Path(r'${packetPath}').read_text(encoding='utf-8'),end='')"`,
  shell: "C:\\Windows\\System32\\cmd.exe", login: false,
  workdir: "D:\\Cloud\\sprite-lab\\sprite-layer-lab", yield_time_ms: 10000, max_output_tokens: 6000
});
if (read.exit_code !== 0) throw new Error("Packet read failed before image call");
const packet = JSON.parse(read.output);
if (packet.referenced_image_paths.length !== 4 || packet.transparent_background !== true || packet.referenced_image_paths.some(p=>p.endsWith("raw.png"))) {
  throw new Error("Unexpected reference packet; stop before image call");
}
const result = await tools.image_gen__imagegen(packet);
store("R027_ARM_HAND_exact_imagegen_result", result);
text(JSON.stringify({output_hint:result.output_hint??null,result_keys:Object.keys(result),ordered_reference_paths:packet.referenced_image_paths,transparent_background:packet.transparent_background}));
generatedImage(result);
