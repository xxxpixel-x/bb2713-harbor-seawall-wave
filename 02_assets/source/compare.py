"""Summarize paired solve readbacks. Fail closed on missing frames or failed tests."""
import csv,json,sys
from pathlib import Path
src,dst=map(Path,sys.argv[1:3]);dst.mkdir(exist_ok=True,parents=True)
report={};allrows=[]
for side in 'AB':
    r=list(csv.DictReader((src/(side+'.csv')).open()))
    assert [int(i['frame']) for i in r]==list(range(1,385))
    allrows.extend([dict(group=side,**i) for i in r])
    d=json.loads((src/(side+'.json')).read_text())
    def peak(key):return max(float(i[key]) for i in r)
    def total(key):return sum(int(i[key]) for i in r)
    def peakf(key):return int(max(r,key=lambda i:float(i[key]))['frame'])
    d['peak']={k:peak(k) for k in ['impact_p95_m','impact_max_m','spray_top_m','clear_spray','high_spray','rising','falling','up_p95_mps','down_p95_mps','internal_vertices','foam_all','spray_all']}
    d['frame_at_peak']={k:peakf(k) for k in d['peak']}
    d['foam_cos_weighted']=sum(int(i['foam_links'])*float(i['cos_mean']) for i in r)/max(1,total('foam_links'))
    d['return_links_146_205']=sum(int(i['offshore_links']) for i in r[145:205])
    d['links_146_205']=sum(int(i['foam_links']) for i in r[145:205])
    d['return_fraction']=d['return_links_146_205']/max(1,d['links_146_205'])
    d['high_spray_samples']=total('high_spray')
    d['around_links_240_384']=sum(int(i['around_links']) for i in r[239:])
    d['links_240_384']=sum(int(i['foam_links']) for i in r[239:])
    d['around_fraction']=d['around_links_240_384']/max(1,d['links_240_384'])
    for track in d['tracks']:
        if track['kind']!='corner':continue
        path=[[track['first'],*track['start']]]+track['path']
        tx=next((row[0] for row in path if row[1]>2),None)
        ty=next((row[0] for row in path if row[2]>0),None)
        inside=sum(x<2 and 0<y<6.4 for f,x,y,*_ in path)
        ordered=bool(tx and ty and tx<ty and track['start'][0]<2 and track['start'][1]<0 and inside==0)
        track.update(first_past_tip_x=tx,first_in_harbor_y=ty,inside_quay_plan_samples=inside,ordered_crossing=ordered)
    print('LATE CORNER',side,d['around_links_240_384'],d['links_240_384'],d['around_fraction'],[(t['first'],t['last'],t['first_past_tip_x'],t['first_in_harbor_y'],t['inside_quay_plan_samples'],t['ordered_crossing']) for t in d['tracks'] if t['kind']=='corner'])
    print(side,d['peak'],d['return_fraction'],d['foam_cos_weighted'],d['track_counts'])
    report[side]=d
a,b=report['A'],report['B'];p=a['peak'];q=b['peak']
g=9.81*.32**2
report['gravity']={'time_scale':.32,'target_shot_accel_mps2':-g,'best_arc_physical_accel_mps2':a['ballistic_tracks'][0]['accel_mps2']/.32**2 if a['ballistic_tracks'] else None}
report['criteria']={
    'same_resolution_and_flags':a['res']==b['res'] and a['flags']==b['flags']==[True,True,False],
    'runup':p['impact_p95_m']>max(4.3,q['impact_p95_m']+1.25) and p['impact_max_m']>max(5.3,q['impact_max_m']+2),
    'spray':p['clear_spray']>=60 and p['high_spray']>10*q['high_spray'] and min(p['rising'],p['falling'])>20 and a['frame_at_peak']['rising']<a['frame_at_peak']['falling'],
    'foam':a['foam_cos_weighted']>.80 and a['return_fraction']>b['return_fraction']*1.5 and all(any(t['kind']==k and t['distance_m']>1 and t['cos_mean']>.8 for t in a['tracks']) for k in ['return','corner']),
    'ballistic_arc':any(t['frames']>=48 and abs(t['accel_mps2']+g)<.05 and t['rms_m']<.02 and t['v_first_mps']>0>t['v_last_mps'] for t in a['ballistic_tracks']),
    'corner_crossing':any(t['kind']=='corner' and t['ordered_crossing'] and t['distance_m']>=2 and t['cos_mean']>.8 and t['first']>=166 for t in a['tracks']),
    'late_corner_transport':a['around_fraction']>1.5*b['around_fraction'] and a['links_240_384']>0 and b['links_240_384']>0,
    'quay_core':p['internal_vertices']==a['diagnostics']['crown_core']==0}
print('GRAVITY',report['gravity'],'CLEARANCE',a['diagnostics'])
report['method']={'region_m':'-10<=x<=2, -2.5<=y<=0.8, z>-1.5; peak of per-frame mesh vertex P95 and maximum. Deck z=3.30. Crown z=3.90.',
'spray':'-10<x<2.6, -4<y<4, z>4.90. Clear subset >0.18 m over max of neighboring 3x3 half-voxel surface bins. Unique cached horizontal velocity matches over successive frames with 3D step <0.36 m. Vertical displacement times 24, shot m/s, deadband 0.25 m/s.',
'foam':'Unique unchanged stored particle velocity triples matched across successive frames (inferred links, not permanent IDs). x [-10,8], y [-8,8], z [-1.45,2.75], 3D steps <0.36 m, XY length 0.006..0.28 m. XY cos vs trilinear MAC velocity at previous location, grid speed >0.03. All valid steps from F120. Deterministic key subsample for paths >=24 steps, excursions >1 m. Return fraction F146-205 = count x<2, y<0, dY<-0.012 divided by valid links. Counts are particle-frames.',
'corner':'Additional check of F240-384. Count links ending 2<x<7 and y>-2 with dY>0.012 m / all valid links. Candidate track counts are broad endpoint filters. Ordered crossings on retained examples start x<2 and y<0, pass x>2 before y>0, have zero samples with x<2 and 0<y<6.4. B uses the missing quay footprint for reference. This is a diagnostic subset, not a census.',
'core':'A raw surface vertices more than one cell inside body and parapet, excluding perimeter of basin and bottom. Fittings are separate overlap diagnostics. B has no body.',
'ballistic':'Contiguous high clear spray runs inferred from unique horizontal velocity keys, subsampled 1/13. Quadratic least-squares fit of Z versus shot seconds on tracks with both ascent and descent. Physical acceleration divides by time scale squared.'}
with (dst/'causal_ab_frames.csv').open('w',newline='') as h:
    w=csv.DictWriter(h,fieldnames=allrows[0].keys());w.writeheader();w.writerows(allrows)
(dst/'causal_ab_metrics.json').write_text(json.dumps(report,indent=1))
print(report['criteria'])
assert all(report['criteria'].values())
