"""Conditional orthographic control-chain estimates, never a 2D->3D detector."""
import math


def conditional_length(world_a, world_b, observed_a, observed_b, normal, scale,
                       error_a=0, error_b=0, min_q=0.25):
    delta = [b-a for a,b in zip(world_a, world_b)]
    length = math.sqrt(sum(x*x for x in delta))
    norm = math.sqrt(sum(x*x for x in normal))
    if length <= 0 or norm <= 0 or scale <= 0:
        raise ValueError('Positive segment, camera normal and scale required')
    dot = sum(d*n for d,n in zip(delta, normal))/(length*norm)
    q = math.sqrt(max(0, 1-min(1, max(-1, dot))**2))
    ell = math.dist(observed_a, observed_b)
    eps = error_a+error_b
    stable = q >= min_q
    return {'q': q, 'expected_scene_length': length,
            'observed_projected_length_px': ell,
            'expected_projected_length_px': scale*q*length,
            'conditional_scene_length': ell/(scale*q) if stable else None,
            'endpoint_only_interval': [max(0,ell-eps)/(scale*q),(ell+eps)/(scale*q)] if stable else None,
            'status': 'CONDITIONAL_ESTIMATE' if stable else 'ILL_CONDITIONED',
            'assumption': 'Actual generated segment retains expected 3D direction; clothing/hand proxies are not biological bone endpoints. Interval covers supplied 2D endpoint radii only.'}


def weapon_axis(pommel, guard, tip, errors=(0,0,0), tolerance=10):
    a=[g-p for p,g in zip(pommel,guard)]
    b=[t-g for g,t in zip(guard,tip)]
    la=math.hypot(*a); lb=math.hypot(*b)
    if not la or not lb:
        return {'status':'REVIEW','reason':'Degenerate visible weapon segment'}
    angle=math.degrees(math.acos(max(-1,min(1,sum(x*y for x,y in zip(a,b))/(la*lb)))))
    # Conservative sum of direction cones; shared guard correlation not assumed.
    ea=errors[0]+errors[1]; eb=errors[1]+errors[2]
    bound=180 if ea>=la or eb>=lb else math.degrees(math.asin(ea/la)+math.asin(eb/lb))
    low=max(0,angle-bound); high=min(180,angle+bound)
    status='FAIL' if low>tolerance else ('PASS' if high<=tolerance else 'REVIEW')
    return {'status':status,'angle_deg':angle,'uncertainty_interval_deg':[low,high],
            'tolerance_deg':tolerance,'definition':'pommel->guard versus guard->tip, actual visible weapon features; not hand-centre->guard'}
