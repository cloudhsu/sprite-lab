// @exec: {"yield_time_ms": 120000, "max_output_tokens": 600}
const packetPath = String.raw`D:\Cloud\sprite-lab\sprite-layer-lab\evidence\experiments\R042\attempts\R042-SE-F02-VISIBLE-BLADE-A01\tool-packet.json`;
const inputsPath = String.raw`D:\Cloud\sprite-lab\sprite-layer-lab\evidence\experiments\R042\attempts\R042-SE-F02-VISIBLE-BLADE-A01\inputs.json`;
const expectedPacketHash = "17a5429061d2c139eaa1f166a50a441ce9096b73b1b98dbe375d95758832b462";
const expectedInputsHash = "1e61d1264ead4f91e7638a0d66e7be1e796020f22d65b4ffee61e600f917e145";
const read = await tools.exec_command({
  cmd: `python -c "from pathlib import Path; import json,hashlib; p=Path(r'${packetPath}'); q=Path(r'${inputsPath}'); assert hashlib.sha256(p.read_bytes()).hexdigest()=='${expectedPacketHash}'; assert hashlib.sha256(q.read_bytes()).hexdigest()=='${expectedInputsHash}'; i=json.loads(q.read_text(encoding='utf-8')); assert all(hashlib.sha256(Path(x['path']).read_bytes()).hexdigest()==x['sha256'] for x in i['references']); print(p.read_text(encoding='utf-8'),end='')"`,
  shell: "C:\\Windows\\System32\\cmd.exe", login: false,
  workdir: "D:\\Cloud\\sprite-lab\\sprite-layer-lab", yield_time_ms: 10000, max_output_tokens: 6000
});
if (read.exit_code !== 0) throw new Error("Reviewed packet/reference bytes changed; no image call");
const packet = JSON.parse(read.output);
if (packet.referenced_image_paths.length !== 4 || packet.transparent_background !== true) throw new Error("Unexpected packet");
const result = await tools.image_gen__imagegen(packet);
store("R042_exact_blade_result", result);
text(JSON.stringify({output_hint:result.output_hint??null,result_keys:Object.keys(result),ordered_reference_paths:packet.referenced_image_paths,transparent_background:packet.transparent_background}));
generatedImage(result);
