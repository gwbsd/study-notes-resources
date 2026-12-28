held_bowl = robo.segment(point=(267, 339))
print('held localization', held_bowl)
assert held_bowl.found and held_bowl.world_xyz[2] > 1.05
carry_state = robo.state()
grip_offset = np.array(carry_state.eef_pos[:2]) - np.array(held_bowl.world_xyz[:2])
place_xy = np.array(plate.world_xyz[:2]) + grip_offset
print('grip offset', grip_offset, 'place xy', place_xy)
mid_xy = (np.array(carry_state.eef_pos[:2]) + place_xy)/2
for waypoint_xy in [mid_xy, place_xy]:
    move = robo.move_to([*waypoint_xy, carry_state.eef_pos[2]], gripper=+1, step_clip=0.012)
    print('carry', move)
    if not move.reached or move.terminated:
        break
robo.show('agentview')
