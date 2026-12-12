import unreal as ue
ue.get_editor_subsystem(ue.UnrealEditorSubsystem).set_level_viewport_camera_info(ue.Vector(*L), ue.Rotator(roll=0, pitch=R[0], yaw=R[1]))
