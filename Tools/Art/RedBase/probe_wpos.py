"""List loaded materials/functions that read world-space position or direction, for the blue base material set."""
import json
import unreal as ue

KINDS = ['MaterialExpressionWorldPosition', 'MaterialExpressionCameraPositionWS', 'MaterialExpressionActorPositionWS',
         'MaterialExpressionObjectPositionWS', 'MaterialExpressionCameraVectorWS', 'MaterialExpressionReflectionVectorWS',
         'MaterialExpressionTransform', 'MaterialExpressionTransformPosition', 'MaterialExpressionVertexNormalWS',
         'MaterialExpressionPixelNormalWS', 'MaterialExpressionObjectOrientation', 'MaterialExpressionPreSkinnedPosition',
         'MaterialExpressionLocalPosition']


def run():
    out = {}
    for k in KINDS:
        cls = getattr(ue, k, None)
        if cls is None:
            continue
        for e in ue.ObjectIterator(cls):
            o = e.get_outer()
            while o and not isinstance(o, (ue.Material, ue.MaterialFunction)):
                o = o.get_outer()
            if o:
                out.setdefault(o.get_path_name(), set()).add(k.replace('MaterialExpression', ''))
    return {p: sorted(v) for p, v in sorted(out.items()) if p.startswith('/Game/')}
