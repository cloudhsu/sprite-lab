// @exec: {"yield_time_ms":120000,"max_output_tokens":700}
const loaded = await tools.exec_command({"cmd": "python -X utf8 sprite-comfyui-lab/tools/face_source_reader.py --job COMFY-R004-FACE-B02", "workdir": "D:/Cloud/sprite-lab", "shell": "C:/Windows/System32/cmd.exe", "login": false, "max_output_tokens": 6000});
if (loaded.exit_code !== 0) throw new Error("Frozen source read failed; stop");
const bundle = JSON.parse(loaded.output);
if (bundle.job_id !== "COMFY-R004-FACE-B02" || bundle.sha256 !== "7f7ae68f106f9c8aedfb6b8f9e03e62357037794556e35735caac34d3e00c625") throw new Error("Source identity mismatch; stop");
const AsyncFunction = Object.getPrototypeOf(async function(){}).constructor;
await new AsyncFunction("tools", "text", bundle.source)(tools, text);
