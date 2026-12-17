// @exec: {"yield_time_ms":120000,"max_output_tokens":700}
const loaded = await tools.exec_command({"cmd": "python -X utf8 sprite-comfyui-lab/tools/face_source_reader_v2.py --job COMFY-R004-FACE-A03", "workdir": "D:/Cloud/sprite-lab", "shell": "C:/Windows/System32/cmd.exe", "login": false, "max_output_tokens": 6000});
if (loaded.exit_code !== 0) throw new Error("Frozen source read failed; stop");
const bundle = JSON.parse(loaded.output);
if (bundle.job_id !== "COMFY-R004-FACE-A03" || bundle.sha256 !== "bcdcf6ff7b801084d814a61efd6087c1846c4a5f47892a9c19ed8b2fa0079ab9") throw new Error("Source identity mismatch; stop");
const AsyncFunction = Object.getPrototypeOf(async function(){}).constructor;
await new AsyncFunction("tools", "text", bundle.source)(tools, text);
