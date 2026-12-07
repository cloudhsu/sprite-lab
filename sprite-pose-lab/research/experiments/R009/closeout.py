"""Record measured outcomes and project existing A/B artifacts, no image calls."""
from pathlib import Path
import json
import hashlib
from PIL import Image
import numpy as np

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def put(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x',encoding='utf-8')as stream:
        if isinstance(value,str):stream.write(value)
        else:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write('\n')


def main():
    review='''# 原 Astra：R009 A/B 成圖覆核摘要

原會話於2026-12-02覆核，以下由root根據實際回覆轉錄摘要；不是作者接受。

A SHA6a4a58ddfb3d82dee2540098cdf588e413e94b07e3ce6e5a998127716455bf6a；B SHA977b5173927b17a2febcf18a44cfe947162dcd9837d39289597874479d99695c。

兩組F01/nativeF08均由近側銀肩甲、袖、灰護腕接握柄，持劍側錯接仍在。A F07近側護腕接腰柄；B近側護腕接身前空手，腿間露刃，但被遮握柄與遠肩連線UNKNOWN，只支持近側錯接消失。

F02 A拳柄蓋臉髮，B更清楚露出原guide遮住的遠側灰護腕/前臂，B遮擋未改善。頭頂刀刃兩組都保留。F03高舉/F05前伸控制可讀，掌指未知。F04 guide左上，A左上，B右上新增偏差。

F05 A F04側x417最高alpha14；B可辨刀尖在F05、alpha>=128從x420始，F04側仍7點alpha1含同列相連極淡像素。兩者均不給嚴格零越界PASS。A第9格984點/B2118點非零全alpha1，未見可辨人物/部件。

結論：不把可見線導引升預設，不宣稱整段修復。下一個最小對照固定B導引，改第一張SE身份參照，完整人物對比移除持劍部件；如無法乾淨分離，明列完整人物vs裁切身份參照，不歸因單一武器。新兩calls提案待預審，尚無allowance。作者尚未驗收。
'''
    put(BASE/'reviews/astra-results.md',review)
    rows=[]
    for arm in ['A','B']:
        folder=BASE/'attempts'/f'POSE-R009-W-ATLAS-{arm}-A01'
        meta=json.loads((folder/'gui-result.json').read_text(encoding='utf-8'))
        export=json.loads((BASE/f'exports/{arm}/W/extraction.json').read_text(encoding='utf-8'))
        qc=json.loads((BASE/f'checks/ATLAS-NATIVE-W-A01{arm}/receipt.json').read_text(encoding='utf-8'))
        array=np.asarray(Image.open(folder/'raw.png'))
        roi=array[556:598,390:418,3];ninth=array[836:,836:,3]
        rows.append({'arm':arm,'job_id':folder.name,'raw_sha256':meta['raw_sha256'],
          'actual_image_calls':1,'raw_candidate_cells':8,'selected_exposures':8,
          'selected_source_cells':export['selected_distinct_hashes'],
          'checker_mode_invocations':qc['checker_invocations'],
          'flagged_mode_invocations':sum(c['exit_code']!=0 for r in qc['rows']for c in r['checks']),
          'flagged_native_cells':qc['flagged_cells'],'ninth_alpha_nonzero':int((ninth>0).sum()),
          'ninth_max_alpha':int(ninth.max()),'tip_spot_check_roi_half_open':[390,556,418,598],
          'tip_F04_side_alpha_nonzero':int((roi>0).sum()),'tip_F04_side_alpha_ge128':int((roi>=128).sum()),
          'tip_F04_side_max_alpha':int(roi.max()),'strict_grid':'FAIL_LOW_ALPHA_CROSSING',
          'owner_review':{'status':'NOT_REVIEWED'}})
        for background in ['light','dark','teal']:
            montage=Image.new('RGB',(1672,836))
            for i in range(8):
                with Image.open(BASE/f'checks/ATLAS-NATIVE-W-A01{arm}/F{i+1:02}-{background}.png')as image:
                    montage.paste(image,(i%4*418,i//4*418))
            montage.save(BASE/f'checks/{arm}-{background}-contact.png')
    statistics={'id':'POSE-R009-STATISTICS-v1','image_calls':2,'returned_raw_atlases':2,
      'tool_return_failures':0,'automatic_retries':0,'raw_candidate_cells':16,'selected_exposures':16,
      'selected_distinct_source_cells':sum(r['selected_source_cells']for r in rows),
      'checker_mode_invocations':64,'flagged_mode_invocations':sum(r['flagged_mode_invocations']for r in rows),
      'flagged_unique_native_cells':16,'strict_all_criteria_satisfied_atlases':0,
      'strict_all_criteria_failed_atlases':2,
      'ai_review':'Original Astra reviewed two atlases and named affected/control cases; no full per-pixel or hidden-anatomy certification',
      'owner_new_accepted_cells':0,'owner_new_accepted_animations':0,
      'denominators':'Each atlas is one call; eight cells are correlated candidates. Flagged cells are not an art failure rate. Zero all-criteria passes is this pair only, not generalized success. Native F08 is a candidate; selected F08 is reuse F01.',
      'arms':rows}
    put(BASE/'statistics.json',statistics)
    outcome={'id':'POSE-R009-OUTCOME-v1','status':'COMPLETED_DIAGNOSTIC_NOT_ADOPTED',
      'decision':'Keep experimental; removing BODY-hidden ink alone did not resolve W ownership or F02 occlusion',
      'observed_improvement':'B F07 no longer visibly connects near left wrist to sword; far right grip/shoulder ownership remains UNKNOWN',
      'persisting_defects':['A/B F01 and native F08 near sleeve attaches to sword','A/B F02 extra visible grip; B adds exposed forearm','A/B strict zero-crossing fails on low-alpha tip pixels'],
      'new_or_differing_deviation':'B F04 blade points upper-right rather than guide upper-left; A upper-left',
      'controls':'F03 above-head and F05 forward phase remain readable; not a full anatomy PASS',
      'causal_limit':'One call per arm, same prompt/identity/grid. Supports only this observed pair; line removal is not established as sufficient or causal general improvement.',
      'next':'Separate reviewed identity-reference context comparison, hold remains active, no extra calls allocated',
      'statistics':'statistics.json','review':'reviews/astra-results.md',
      'contract_status_note':'contract.json preserves preparation-time state; exact authorization is contracts/preflight-v1.json; this outcome is closeout',
      'owner_review':{'status':'NOT_REVIEWED'}}
    put(BASE/'outcome.json',outcome)
    path=APP/'viewer/catalog.json';catalog=json.loads(path.read_text(encoding='utf-8'))
    for arm in ['A','B']:
        version=next(s for s in catalog['sequences']if s['id']=='ATLAS-W-'+arm+'009')
        version['status']='R009 '+arm+'｜W單向對照；已知缺陷保留，作者尚未驗收。'
        version['comparison_version']='ATLAS-V002'if arm=='A'else'ATLAS-W-A009'
        version['variant_note']='本輪只研究W，不替換原八方向V002。A用完整線，B僅去除BODY遮住的線；各一張新圖集。'
        version['summary']=[['對照組','A全線／B去除BODY遮住的線；只改第二張導引的可見性'],
          ['實際投入','本組1call、8原生候選格、8曝光；F08播放重用F01'],
          ['目前結果','兩組F01/F08錯接及F02遮擋仍在；B F07局部改善、F04新增刀角偏差'],
          ['格界','兩組刀尖低alpha越界；沒有清圖或移裁窗'],['接受','作者尚未驗收；可見線方法未升預設']]
    path.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    path=APP/'viewer/qa-findings.json';findings=json.loads(path.read_text(encoding='utf-8'))
    for arm in ['A','B']:
        frames={
          'F01':[{'message':'近側肩甲—袖—灰護腕仍接下垂握柄，持劍側錯接。'}],
          'F02':[{'message':'拳柄與下段刀刃蓋到臉髮，遠側遮擋不足。'if arm=='A'else'臉前握拳斜接可見灰護腕與前臂，比A露出更多，未遵循遠側遮擋。'}],
          'F03':[{'message':'頭頂拳柄與刀刃仍可辨；僅支持合理露出控制，掌指未知。'}],
          'F04':[{'message':'刀尖在握柄左上，與導引同向。'if arm=='A'else'新增偏差：刀尖在握柄右上，導引要求左上。'}],
          'F05':[{'message':'前伸相位可讀，但刀尖有5點低alpha跨到F04，最高14；edge-clip旗標保留。'if arm=='A'else'前伸相位可讀，可辨刀尖在格內；F04側仍7點alpha1，嚴格零越界未過。'}],
          'F07':[{'message':'近側護腕仍接腰間握柄，錯接未解。'if arm=='A'else'近側護腕接空手、腿間露刃；近側錯接消失有支持，但遮住的遠手握柄及肩鏈UNKNOWN。'}],
          'F08':[{'message':'原生F08仍由近側袖接握柄；播放F08copyF01不能當作自然回站改善。','native_only':True}]}
        findings['versions']['ATLAS-W-'+arm+'009']={'version_id':'ATLAS-W-'+arm+'009','directions':{'W':{
          'status':'DIAGNOSTIC_NOT_ADOPTED','common':['原Astra依同一判準覆核；各組一張，不推一般成功率。',
           '格9保留'+str(rows[0 if arm=='A'else 1]['ninth_alpha_nonzero'])+'個alpha1殘留，未清除。'],
          'frames':frames,'unknowns':['掌指解剖側別','遮住的持劍肩臂與握柄連線','實際承重'],
          'source':'evidence/experiments/R009/reviews/astra-results.md','owner_review':'NOT_REVIEWED'}}}
    path.write_text(json.dumps(findings,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    path=APP/'evidence/workflows/report-sources.json';registry=json.loads(path.read_text(encoding='utf-8'))
    registry['sources'] += [
      {'method':'POSE-W-OWNER-DIAGNOSIS','source_md':'evidence/amendments/OWNER-W-OCCLUSION-20261202/ANALYSIS.md'},
      {'method':'POSE-R009','source_md':'evidence/experiments/R009/WORKFLOW.md'}]
    path.write_text(json.dumps(registry,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'calls':2,'candidate_cells':16,'checker_invocations':64,
      'flagged_invocations':statistics['flagged_mode_invocations'],'strict_atlas_pass':0,
      'new_owner_acceptance':0,'viewer_versions':['ATLAS-W-A009','ATLAS-W-B009'],'contacts':6}))


if __name__=='__main__':main()
