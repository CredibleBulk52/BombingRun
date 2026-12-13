"""Light radius repair (2026-12-13).

Our build scripts set light radius with LightComponent.set_attenuation_radius(), which does not stick in the editor:
every TH_/PH_/CW_ light stayed at the 1000 cm default, so lights meant to reach 300-650 cm lit Codex's rooms through
walls. The scripts now use set_editor_property('attenuation_radius', r). TH and PH are fixed by rebuilding them.
This script fixes, in place, the lights that cannot be rebuilt here:
  * CW_ lights: the Control Wing must not be rebuilt without Codex's operations pass, so we re-run control_wing.py's
    lights() with a light() that only finds the existing actor by label and sets its radius.
  * TH_Spark_Flash0..: made by sparks.py (550 cm).
Undo: set the radius back to 1000 on the labels listed in Saved/light_radius_fix.json.
"""
import json
import runpy
import unreal as ue

eas = ue.get_editor_subsystem(ue.EditorActorSubsystem)
assert not ue.MultiUserClientStatics.get_multi_user_session_info().valid
assert not ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_game_world()
by = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
done = []


def setr(label, r):
    a = by.get(label)
    if not a:
        done.append([label, None, r])
        return
    c = a.get_component_by_class(ue.LocalLightComponent)
    old = c.get_editor_property('attenuation_radius')
    a.modify()
    c.modify()
    c.set_editor_property('attenuation_radius', float(r))
    c.mark_render_state_dirty() if hasattr(c, 'mark_render_state_dirty') else None
    done.append([label, old, r])


cw = runpy.run_path('C:/Dev/BombingRun/Tools/Art/ControlWing/control_wing.py', init_globals={'STAGES': []})
P = cw['P']


def fake_light(rec, cls, label, loc, rot, color, intensity, radius, shadows=False, **extra):
    setr(P + label, radius)


cw['lights'].__globals__['light'] = fake_light
cw['lights']({'spawned': []})
for i in range(8):
    if 'TH_Spark_Flash%d' % i in by:
        setr('TH_Spark_Flash%d' % i, 550.0)
json.dump(done, open('C:/Dev/BombingRun/Saved/light_radius_fix.json', 'w'), indent=1)
ue.get_editor_subsystem(ue.LevelEditorSubsystem).save_current_level()
result = done
