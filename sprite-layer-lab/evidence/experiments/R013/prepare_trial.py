"""Freeze the new asymmetric-geometry trial; no generation permission yet."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
r=Path(__file__).resolve().parent;p=r.parents[2];sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def put(path,value):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('x',encoding='utf-8') as f:json.dump(value,f,ensure_ascii=False,indent=2);f.write('\n')
attempt=r/'attempts/R013-NW-F05-PAIRED-BOOTS-A01';attempt.mkdir(parents=True,exist_ok=False)
target=r/'guides/boot-pair-edit-target.png';anatomy=r/'guides/paired-lasts-multiview.png';style=r/'inputs/torso-style-no-shoes.png'
prompt=f'''Use case: precise-object-edit. Game sprite component patch, not a character sheet.
Anatomical LEFT boot in left tile, anatomical RIGHT boot in right tile. Both feet face NW / upper-left in the SAME orthographic30degree oblique camera. Keep their different shin angles and original positions.

Image1 EDIT TARGET: {target}
Image2 ANATOMICAL SHAPE GUIDE ONLY: {anatomy}
Image3 STYLE ONLY, contains no shoes: {style}

Redraw the two gray proxy boot fragments in Image1 as finished dark navy/purple fitted leather boots matching Image3's crisp ink outlines, flat local colors and two-step cel shading. Preserve Image1's paired LEFT/RIGHT shoe-last geometry and NW projection. The gray foot volume represents the whole shoe, NOT a thick platform sole: draw a modest thin outsole, rounded toe cap, natural vamp/ankle folds, and partial leather shafts continuing upward beyond the adopted patch. No cuff rim, exposed toes, zipper, symbols or extra accessories.

The LEFT shoe shows its OUTER/LATERAL side: smoother continuous outer edge, with the big-toe bulge on the far medial side. The RIGHT shoe shows its INNER/MEDIAL side: a real concave inner waist/arch between forefoot and heel, with the big-toe side nearer the viewer. These are a left/right pair, not two versions of the same shoe. Image2 confirms toe and arch geometry from multiple views; do not copy its colored dots, text, background or other viewpoints. Do not mirror either2D tile or rotate the right foot to face screen-right.

Keep the visible upper vamp planes and diagonal toe-to-heel ground projection from Image1. Do not flatten the shoes into horizontal side-view soles. Keep the calf axes and ankle junctions fixed. The left fragment occupies the627square starting at[0,313], the right fragment the627square starting at[627,313], within a1254x1254 RGBA canvas. Preserve this placement, size, separation and surrounding transparency; do not crop/recenter or rescale either object to fill a tile.

Output one1254x1254 genuine transparent RGBA image with only these two partial boot/lower-calf fragments. Natural2D leather shading, not visible3D mesh facets, block shoes or thick rubber platforms. No hands, weapons, torso, ground, cast shadow, text, guide colors, labels or effects. Image3 defines finish, not pose or geometry. Preserve the paired anatomical differences from Image1 throughout the final illustration.
'''
(attempt/'prompt.txt').write_text(prompt,encoding='utf-8')
refs=[{'order':1,'role':'EDIT_TARGET_ASYMMETRIC_LASTS','path':str(target),'sha256':sha(target)}, {'order':2,'role':'ANATOMICAL_MULTIVIEW_NOT_OUTPUT','path':str(anatomy),'sha256':sha(anatomy)}, {'order':3,'role':'STYLE_ONLY_NO_FOOT_POSE','path':str(style),'sha256':sha(style)}]
put(attempt/'inputs.json',{'action':'atk01','direction':'NW','frame':'F05','purpose':'Pairedshoegeometryandprojectionrepair','references':refs,'transparent_background':True,'no_old_wrong_boot_target':True,'method_version':'0.16','backing_image_model':None})
contract={'id':'R013-ASYMMETRIC-LAST-TRIAL-v1','created_at_utc':datetime.now(timezone.utc).isoformat(),'method_version':'0.16','source_subject':'R009-V002/NW/F05','source_sha256':'d5a21cecb550276e5bbfdc73c10cf1922a5eb73a5064fd9630bb653a35759aa6','max_new_image_calls':2,'calls_spent':0,
 'new_intervention':'Actualasymmetricpaired3Dshoelasttarget,oppositemedialsides,multiviewsupport;stylecropcontainsnoboots. NotoldR009promptretry.',
 'fixed':['originalF05leg/ankle/shinpositions','sameNWcameraandscale','originalhand/body/swordoutsidebootROIs','1254canvas/pivot','no2Dmirroring','pure2Dfinalexport'],
 'criteria':['PairreadableasanatomicalLEFTandRIGHT;filenames/dotsnotproof','NWtoe/heelaxisandankleprojectionconsistentwithactualnewmesh','Forefoot/heelboundsandrasterdifferencesreportedbesideoldproxyvalues','Natural2Dleathermatchesexistingart','Nooldcorners,seam,matteorclipping','ReplayRGBA0;outsidebootROIdifference0;guidepixelinputs0'],
 'limits':'Geometryisapproximate,notmedicalproof;modelcompliancerequiresactualraw/finalreview;hiddenfeaturesremainUNKNOWN;nofull8directionclaim.',
 'guide_receipts':{f.relative_to(r).as_posix():sha(f) for f in [target,anatomy,r/'model/foot-frames-and-landmarks.json',r/'contracts/tile-layout.json']},'initial_status':'AWAITING_ACTUAL_GUIDE_REVIEW'}
put(r/'contracts/trial-v1.json',contract)
print(json.dumps({'attempt':attempt.name,'references':3,'max_new_calls':2,'generation_allowed':False}))
