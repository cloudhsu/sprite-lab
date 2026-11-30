// @exec: {"yield_time_ms":120000,"max_output_tokens":700}
const checked=await tools.exec_command({cmd:"python -X utf8 dispatch.py --arm SW --claim",workdir:String.raw`D:\Cloud\sprite-lab\sprite-pose-lab\evidence\experiments\R008`,login:false,sandbox_permissions:"require_escalated",justification:"One reviewed pose job, no retries.",max_output_tokens:5000});
if(checked.exit_code!==0)throw new Error("Guard failed; no image call");
const packet=JSON.parse(checked.output);
const result=await tools.image_gen__imagegen(packet);
store("POSE-R008-SW-ATLAS-A01_exact_result",result);
text({job_id:"POSE-R008-SW-ATLAS-A01",output_hint:result.output_hint??null,result_keys:Object.keys(result)});
generatedImage(result);
