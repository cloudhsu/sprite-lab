"""Bounded R048 diagnostic: select the named cap, never a positional last layer."""
from copy import deepcopy

CAP_ID = 'NEW-PAULDRON-above-sleeve'

def omit_named_cap(recipe):
    """Return an independent recipe and omitted source; absent means NA.

    This is source ablation, not an automatic artistic recommendation. No pixel,
    placement, or relative order of surviving layers is changed.
    """
    indices = [i for i, layer in enumerate(recipe['layers']) if layer['id'] == CAP_ID]
    if len(indices) > 1:
        raise ValueError('Ambiguous duplicate cap source IDs')
    result = deepcopy(recipe)
    if not indices:
        return result, None
    return result, result['layers'].pop(indices[0])
