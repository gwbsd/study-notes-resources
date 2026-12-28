assert bowl.found and plate.found
approach = robo.move_to([bowl.world_xyz[0], bowl.world_xyz[1], bowl.world_xyz[2]+0.19], gripper=-1)
print('approach', approach)
if approach.reached:
    pick = robo.pi0_pick('pick up the black bowl on the stove', max_chunks=20)
    print('pick', pick)
print(robo.state())
robo.show('agentview')
robo.show('wrist')
