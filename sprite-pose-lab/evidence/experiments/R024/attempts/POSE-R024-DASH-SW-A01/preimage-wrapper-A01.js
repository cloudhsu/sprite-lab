// @exec: {"yield_time_ms": 120000, "max_output_tokens": 600}
const filePath = "D:\\Cloud\\sprite-lab\\sprite-pose-lab\\evidence\\experiments\\R024\\attempts\\POSE-R024-DASH-SW-A01\\function-call.js";
const expectedHash = "9826d7bdfa5f1b435d9a03e55835f0d4caa0769bd538cc691f2839be011bbbb6";
const cmd = `$p='${filePath}'\n$h=(Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLower()\n$b=[IO.File]::ReadAllBytes($p)\n[Console]::WriteLine($h)\n[Console]::WriteLine([Convert]::ToBase64String($b))`;
const read = await tools.exec_command({
  cmd,
  shell: "powershell",
  login: false,
  workdir: "D:\\Cloud\\sprite-lab\\sprite-pose-lab",
  max_output_tokens: 5000
});
if (read.exit_code !== 0) {
  text(JSON.stringify({job_id:"POSE-R024-DASH-SW-A01",image_calls:0,error:read.output}));
  exit();
}
const lines = read.output.trim().split(/\r?\n/);
const actualHash = lines.find(s => /^[0-9a-f]{64}$/i.test(s))?.toLowerCase();
if (actualHash !== expectedHash) {
  text(JSON.stringify({job_id:"POSE-R024-DASH-SW-A01",image_calls:0,error:"function-call.js SHA-256 mismatch",actual_sha256:actualHash??null}));
  exit();
}
const b64 = lines.find(s => /^[A-Za-z0-9+/]+={0,2}$/.test(s) && !/^[0-9a-f]{64}$/i.test(s));
if (!b64) {
  text(JSON.stringify({job_id:"POSE-R024-DASH-SW-A01",image_calls:0,error:"Could not read verified wrapper bytes as base64"}));
  exit();
}
const bytes = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
const source = new TextDecoder("utf-8").decode(bytes);
const match = source.match(/const packet=(\{[\s\S]*?\});\r?\nconst result=await tools\.image_gen__imagegen\(packet\);/);
if (!match) {
  text(JSON.stringify({job_id:"POSE-R024-DASH-SW-A01",image_calls:0,error:"Could not extract the packet from the verified wrapper"}));
  exit();
}
const packet = JSON.parse(match[1]);
const expectedRefs = [
  "D:\\Cloud\\sprite-lab\\sprite-pose-lab\\evidence\\experiments\\R024\\inputs\\identity.png",
  "D:\\Cloud\\sprite-lab\\sprite-pose-lab\\evidence\\experiments\\R024\\guides\\dash\\SW\\volume-atlas.png",
  "D:\\Cloud\\sprite-lab\\sprite-pose-lab\\evidence\\experiments\\R024\\guides\\dash\\SW\\motion-volume-atlas.png"
];
if (packet.transparent_background !== true || JSON.stringify(packet.referenced_image_paths) !== JSON.stringify(expectedRefs)) {
  text(JSON.stringify({job_id:"POSE-R024-DASH-SW-A01",image_calls:0,error:"Verified wrapper packet fields did not match the delegated job"}));
  exit();
}
try {
  const result = await tools.image_gen__imagegen(packet);
  text(JSON.stringify({
    job_id:"POSE-R024-DASH-SW-A01",
    output_hint:result.output_hint??null,
    image_calls:1,
    model_info:null
  }));
  generatedImage(result);
} catch (error) {
  text(JSON.stringify({job_id:"POSE-R024-DASH-SW-A01",image_calls:1,error:String(error),model_info:null}));
}