"""Exact existing-session transport; only the four deliberately selected refs."""
from pathlib import Path
import hashlib
import json

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
SESSION="01a1ec7e-b958-7c41-a61c-63f19eba1669"
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
TEMPLATE=r'''// @exec: {"yield_time_ms": 120000, "max_output_tokens": 600}
const packetPath = String.raw__BT____PACKET____BT__;
const inputsPath = String.raw__BT____INPUTS____BT__;
const expectedPacketHash = "__PACKET_HASH__";
const expectedInputsHash = "__INPUTS_HASH__";
const read = await tools.exec_command({
  cmd: __BT__python -c "from pathlib import Path; import json,hashlib; p=Path(r'__EXPR__packetPath}'); q=Path(r'__EXPR__inputsPath}'); assert hashlib.sha256(p.read_bytes()).hexdigest()=='__EXPR__expectedPacketHash}'; assert hashlib.sha256(q.read_bytes()).hexdigest()=='__EXPR__expectedInputsHash}'; i=json.loads(q.read_text(encoding='utf-8')); assert all(hashlib.sha256(Path(x['path']).read_bytes()).hexdigest()==x['sha256'] for x in i['references']); print(p.read_text(encoding='utf-8'),end='')"__BT__,
  shell: "C:\\Windows\\System32\\cmd.exe", login: false,
  workdir: "D:\\Cloud\\sprite-lab\\sprite-layer-lab", yield_time_ms: 10000, max_output_tokens: 6000
});
if (read.exit_code !== 0) throw new Error("Reviewed packet/reference bytes changed; no image call");
const packet = JSON.parse(read.output);
if (packet.referenced_image_paths.length !== 4 || packet.transparent_background !== true) throw new Error("Unexpected packet");
const result = await tools.image_gen__imagegen(packet);
store("__KEY__", result);
text(JSON.stringify({output_hint:result.output_hint??null,result_keys:Object.keys(result),ordered_reference_paths:packet.referenced_image_paths,transparent_background:packet.transparent_background}));
generatedImage(result);
'''.replace("__BT__",chr(96)).replace("__EXPR__",chr(36)+chr(123))


def main():
    for group in "AB":
        job=BASE/"attempts"/f"R036-SE-F03-CONTACT-{group}-A01"
        code=TEMPLATE.replace("__PACKET__",str(job/"tool-packet.json")).replace("__INPUTS__",str(job/"inputs.json")).replace("__PACKET_HASH__",sha(job/"tool-packet.json")).replace("__INPUTS_HASH__",sha(job/"inputs.json")).replace("__KEY__",f"R036_{group}_exact_imagegen_result")
        with (job/"function-call.js").open("x",encoding="utf-8") as stream:stream.write(code)
        relative=job.relative_to(APP).as_posix()
        prompt=(f"R036 {group}, existing Luna only; cwd D:\\Cloud\\sprite-lab\\sprite-layer-lab. Job {relative}. "
            "Read R036/contracts/preflight-v1.json under evidence/experiments and job inputs; verify all hashes/hold allowance and raw absent. "
            "View only4 submitted refs; prior2D sources intentionally selected. Execute job/function-call.js VERBATIM via functions.exec. "
            "ONE built-in image_gen, alpha true, zero retries; no other agents/services/config/Git or cleanup. "
            "Byte-copy only exact output_hint artifact to job/raw.png, native pixels/alpha unchanged; never latest search. "
            "Save gui-result.json: actual_tool_packet, actual_submitted_prompt, ordered_reference_paths, raw_source, raw_sha256, source_sha256, dimensions, alpha, exposed model info(null if unknown). "
            "Mapping/tool failure means stop, no second image call. Return saved paths.")
        assert len(prompt.encode())<=1000
        with (job/"dispatch-message.json").open("x",encoding="utf-8") as stream:
            json.dump({"threadId":SESSION,"prompt":prompt},stream,ensure_ascii=False,indent=2);stream.write("\n")
    print("Exact GUI messages and hash-checked function code prepared; no dispatch")


if __name__=="__main__":main()
