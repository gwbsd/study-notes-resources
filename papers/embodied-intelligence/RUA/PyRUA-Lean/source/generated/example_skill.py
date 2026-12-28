def lower_guarded(arm_name, target_tcp_z):
    initial=robo.state().arm(arm_name)
    target=np.array(initial.eef_pos)
    final_eef_z=target_tcp_z-0.12*initial.approach[2]
    while target[2]>final_eef_z+0.001 and not robo.done:
        before=robo.state().arm(arm_name)
        target[2]=max(final_eef_z,target[2]-0.008)
        result=robo.move_to(arm_name,target,substeps=8)
        after=robo.state().arm(arm_name)
        print('descent',result.reached,tuple(round(v,4) for v in after.tcp_pos))
        if result.terminated or not result.planned or not result.reached or after.eef_pos[2]>=before.eef_pos[2]-0.001 or np.linalg.norm(np.array(after.eef_pos[:2])-target[:2])>0.01:
            print('stop',result)
            break
lower_guarded('right',0.800)
robo.show('right_wrist')
robo.show('head')
