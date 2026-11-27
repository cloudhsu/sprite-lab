// @exec: {"yield_time_ms": 120000, "max_output_tokens": 600}
const packetPath = String.raw`D:\Cloud\sprite-lab\sprite-layer-lab\evidence\experiments\R039\attempts\R039-SE-F02-BLADE-MATERIAL-A01\tool-packet.json`;
const inputsPath = String.raw`D:\Cloud\sprite-lab\sprite-layer-lab\evidence\experiments\R039\attempts\R039-SE-F02-BLADE-MATERIAL-A01\inputs.json`;
const expectedPacketHash = "db62241da3f5491f65b15b5471e254572cb1ca90f0ddc074a1dd05817738f6a0";
const expectedInputsHash = "d960d56ac843a2b242b771f57c9114da683f326b4e7acf493ac042a67816ce38";
const read = await tools.exec_command({
  cmd: `python -c "from pathlib import Path; import json,hashlib; p=Path(r'${packetPath}'); q=Path(r'${inputsPath}'); assert hashlib.sha256(p.read_bytes()).hexdigest()=='${expectedPacketHash}'; assert hashlib.sha256(q.read_bytes()).hexdigest()=='${expectedInputsHash}'; i=json.loads(q.read_text(encoding='utf-8')); assert all(hashlib.sha256(Path(x['path']).read_bytes()).hexdigest()==x['sha256'] for x in i['references']); print(p.read_text(encoding='utf-8'),end='')"`,
  shell: "C:\\Windows\\System32\\cmd.exe", login: false,
  workdir: "D:\\Cloud\\sprite-lab\\sprite-layer-lab", yield_time_ms: 10000, max_output_tokens: 6000
});
if (read.exit_code !== 0) throw new Error("Reviewed packet/reference bytes changed; no image call");
const packet = JSON.parse(read.output);
if (packet.referenced_image_paths.length !== 4 || packet.transparent_background !== true) throw new Error("Unexpected packet");
const result = await tools.image_gen__imagegen(packet);
store("R039_exact_material_result", result);
text(JSON.stringify({output_hint:result.output_hint??null,result_keys:Object.keys(result),ordered_reference_paths:packet.referenced_image_paths,transparent_background:packet.transparent_background}));
generatedImage(result);
