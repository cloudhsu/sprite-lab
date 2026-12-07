// @exec: {"yield_time_ms":120000,"max_output_tokens":1400}
const frames=["S", "SW"];
const settled=await Promise.allSettled(frames.map(async frame=>{
 const job="POSE-R006-"+frame+"-ATLAS-A01";
 const checked=await tools.exec_command({cmd:"python -X utf8 dispatch.py --arm "+frame+" --claim",workdir:String.raw`D:\Cloud\sprite-lab\sprite-pose-lab\evidence\experiments\R006`,login:false,sandbox_permissions:"require_escalated",justification:"One reviewed pose job per named request, no retries.",max_output_tokens:5000});
 if(checked.exit_code!==0)throw new Error(job+":guard failed; no image call");
 const packet=JSON.parse(checked.output);
 try{
  const result=await tools.image_gen__imagegen(packet);
  store(job+"_exact_result",result);
  text({job_id:job,output_hint:result.output_hint??null,result_keys:Object.keys(result)});
  generatedImage(result);
  return {job_id:job,state:"IMAGE_RETURNED"};
 }catch(error){store(job+"_error",String(error));text({job_id:job,state:"ERROR_NO_AUTOMATIC_RETRY",error:String(error)});throw error;}
}));
text(settled.map((r,i)=>({frame:frames[i],status:r.status,...(r.status==="fulfilled"?r.value:{error:String(r.reason)})})));
