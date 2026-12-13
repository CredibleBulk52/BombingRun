"""Repair (2026-12-13): show the COL_Slot_ pieces again where the block they replaced was visible.

collision_pass.stage_raise cut ceiling slots by hiding a blockout cube and spawning cut-down COL_Slot_<block>_<n>
pieces in its place. The pieces had all ended up invisible, which left see-through holes (Block_224/225 were the
switchback wall beside the Control Wing). The record (record.json 'raise' -> 'carved') keeps each block's original
visibility; this sets every piece to match it. Run in the editor with Play stopped:
    runpy.run_path('C:/Dev/BombingRun/Tools/Art/Collision/slot_visibility.py')
Undo list: Saved/slot_visibility_undo.json (the previous visibility of each piece).
"""
import json

import unreal as ue

ROOT = 'C:/Dev/BombingRun/'
les = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
assert not les.is_in_play_in_editor(), 'stop Play first'
assert not ue.MultiUserClientStatics.get_multi_user_session_info().valid, 'leave the Multi-User session first'
world = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()
assert world.get_name() == 'Lvl_BRInduction_BlueFidelity', world.get_name()

carved = json.load(open(ROOT + 'Tools/Art/Collision/record.json'))['raise']['carved']
undo, changed = {}, []
for a in ue.get_editor_subsystem(ue.EditorActorSubsystem).get_all_level_actors():
    l = a.get_actor_label()
    if not l.startswith('COL_Slot_'):
        continue
    src = next((b for b in carved if l.startswith('COL_Slot_' + b + '_') and l[len('COL_Slot_' + b + '_'):].isdigit()), None)
    assert src, 'no carved block for ' + l
    want = carved[src]
    c = a.static_mesh_component
    undo[l] = dict(visible=c.is_visible(), hidden=a.get_editor_property('hidden'))
    if c.is_visible() != want['visible'] or a.get_editor_property('hidden') != want['hidden']:
        a.modify()
        c.modify()
        c.set_visibility(want['visible'], True)
        a.set_actor_hidden_in_game(want['hidden'])
        changed.append(l)
json.dump(undo, open(ROOT + 'Saved/slot_visibility_undo.json', 'w'), indent=1)
les.save_current_level()
result = dict(pieces=len(undo), changed=len(changed))
