"""Prepare exact GUI envelopes and packet-reading tool code, no dispatch."""
from pathlib import Path
import json

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
SESSION = "01a1ec7e-b958-7c41-a61c-63f19eba1669"
TEMPLATE = r'''// @exec: {"yield_time_ms": 120000, "max_output_tokens": 600}
const packetPath = String.raw`__PACKET__`;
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
store("__KEY__", result);
text(JSON.stringify({output_hint:result.output_hint??null,result_keys:Object.keys(result),ordered_reference_paths:packet.referenced_image_paths,transparent_background:packet.transparent_background}));
generatedImage(result);
'''


def main():
    for group in "AV":
        job = BASE / "attempts" / f"R025-SE-F03-RIGHT-{group}-A01"
        code = TEMPLATE.replace("__PACKET__", str(job / "tool-packet.json")).replace("__KEY__", f"R025_{group}_exact_imagegen_result")
        with (job / "function-call.js").open("xb") as stream:
            stream.write(code.encode())
        relative = job.relative_to(APP).as_posix()
        prompt = (f"R025 {group}, reuse this Luna only. Explicit cwd D:\\Cloud\\sprite-lab\\sprite-layer-lab. Current job {relative}. "
            "Read evidence/experiments/R025/contracts/preflight-v1.json and this job inputs; verify hashes and raw.png absent. "
            "View only its4 refs. Execute job/function-call.js verbatim via functions.exec, loading tool-packet.json directly. "
            "ONE built-in image_gen, genuine alpha, zero retries. No prior raw as reference, other agents/services, Git/config edits or image cleanup. "
            "Byte-copy only this call's exact output_hint artifact to job/raw.png; preserve native pixels/alpha, never search latest. "
            "Save job/gui-result.json with actual packet, source/destination hashes, output_hint, dimensions/alpha and exposed model info(null if unknown). "
            "If tool or mapping unavailable stop without another call. Return saved paths.")
        assert len(prompt.encode()) <= 1000
        with (job / "dispatch-message.json").open("x", encoding="utf-8") as stream:
            json.dump({"threadId": SESSION, "prompt": prompt}, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
    print(json.dumps({"status": "PREPARED_NO_DISPATCH", "groups": ["A", "V"], "image_calls": 0}))


if __name__ == "__main__":
    main()
