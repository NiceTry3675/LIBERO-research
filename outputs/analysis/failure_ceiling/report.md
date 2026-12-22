# 판단 유형별 성공 상한 (8과제 기준선 80 에피소드)

실패 47개, 성공 33개를 정답 자세로 다시 코딩했다. 기준은 outputs/analysis/failure_ceiling/rubric.md, 에피소드 요약은 digests/, 코딩 원자료는 coding.json에 있다.

## 1. 판단 유형별 상한

'유력'은 그 회차에 정답을 한 문장으로 알려 줬다면 성공했을 가능성이 더 큰 실패, '가능'은 20~50% 정도인 실패다.

| 판단 | 1차 코딩 유력/유력+가능 | 판정 후 유력/유력+가능 | 반박 검토 후 유력/유력+가능 | 이미 프롬프트에 있던 정보 | 카메라에 보임(예/부분/아니오) |
|---|---|---|---|---|---|
| 방향(앞코·QR 면) (`facing`) | 3 / 5 | 3 / 5 | 3 / 5 | 0/5 | 0/2/0 (+3 모름) |
| 대상 정체 (`identity`) | 1 / 3 | 1 / 3 | 1 / 2 | 0/2 | 2/0/0 |
| 닫기 전 정렬 (`alignment`) | 2 / 21 | 1 / 21 | 1 / 19 | 1/19 | 7/10/0 (+2 모름) |
| 넘어짐·밀림 감지 (`topple_watch`) | 0 / 2 | 0 / 1 | 0 / 1 | 0/1 | 0/1/0 |
| 충돌 예측 (`collision_risk`) | 3 / 22 | 2 / 22 | 0 / 16 | 0/16 | 3/11/1 (+1 모름) |
| 놓기 위치 (`placement`) | 4 / 7 | 5 / 7 | 4 / 7 | 0/7 | 1/6/0 |
| 쥠 유지 (`held_state`) | 0 / 0 | 0 / 0 | 0 / 0 | 0/0 | 0/0/0 |
| 숨은 채점 조건 (`task_condition`) | 0 / 3 | 0 / 4 | 0 / 3 | 0/3 | 0/0/3 |
| 정체 감지 (`progress_stall`) | 0 / 0 | 0 / 0 | 0 / 0 | 0/0 | 0/0/0 |

## 2. 합친 상한 (반박 검토 후)

| 범위 | 유력 | 유력+가능 |
|---|---|---|
| 어떤 판단이든 | 9 | 34 |
| 새 정보만(이미 프롬프트에 있던 것 제외) | 9 | 34 |
| 새 정보이면서 카메라에 보이는 것 | 7 | 29 |

- 기준선 성공 33/80. 80 에피소드 두 팔 비교(독립, 검정력 80%, 양측 5%)가 감지하는 최소 차이는 약 17 에피소드다.

### 과제별 (반박 검토 후, 유력/유력+가능)

| 과제 | 실패 | 방향(앞코·QR 면) | 대상 정체 | 닫기 전 정렬 | 넘어짐·밀림 감지 | 충돌 예측 | 놓기 위치 | 쥠 유지 | 숨은 채점 조건 | 정체 감지 |
|---|---|---|---|---|---|---|---|---|---|---|
| pick_diverse_bottles | 9 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 |
| place_bread_basket | 4 | 0/0 | 1/1 | 1/2 | 0/0 | 0/2 | 0/0 | 0/0 | 0/0 | 0/0 |
| place_dual_shoes | 6 | 0/0 | 0/0 | 0/6 | 0/0 | 0/4 | 0/0 | 0/0 | 0/0 | 0/0 |
| place_object_scale | 6 | 0/0 | 0/1 | 0/4 | 0/1 | 0/1 | 4/5 | 0/0 | 0/0 | 0/0 |
| place_shoe | 3 | 0/1 | 0/0 | 0/1 | 0/0 | 0/2 | 0/0 | 0/0 | 0/0 | 0/0 |
| put_bottles_dustbin | 6 | 0/0 | 0/0 | 0/1 | 0/0 | 0/2 | 0/0 | 0/0 | 0/0 | 0/0 |
| rotate_qrcode | 6 | 3/4 | 0/0 | 0/3 | 0/0 | 0/1 | 0/0 | 0/0 | 0/2 | 0/0 |
| scan_object | 7 | 0/0 | 0/0 | 0/2 | 0/0 | 0/4 | 0/2 | 0/0 | 0/1 | 0/0 |

## 3. 결정적 판단과 주 원인 (반박 검토 후)

- 결정적 판단: collision_risk 26, alignment 8, placement 6, facing 5, identity 1, task_condition 1
- 주 원인: collision_knockover 25, localization_error 6, placement_error 6, orientation_error 5, identity_error 1, grasp_pose_error 1, two_arm_coordination 1, unstable_grasp_slip 1, goal_misunderstanding 1
- 물체가 탁자를 벗어났다고 코딩된 실패: 17개 (pick_diverse_bottles#6, pick_diverse_bottles#9, place_bread_basket#3, place_bread_basket#9, place_dual_shoes#3, place_dual_shoes#4, place_dual_shoes#5, place_dual_shoes#6, place_dual_shoes#7, place_shoe#3, place_shoe#8, put_bottles_dustbin#0, put_bottles_dustbin#2, put_bottles_dustbin#3, scan_object#0, scan_object#1, scan_object#4). 병·빵 과제의 일부는 정답 자세가 없어 Gemini의 말이나 하네스 멈춤에서 추정했다.

## 4. 코더 간 일치 (판정 전, 이중 코딩한 실패 25개)

| 항목 | kappa | 단순 일치 | n |
|---|---|---|---|
| 주 원인 | 0.67 | 76% | 25 |
| 결정적 판단 | 0.67 | 76% | 25 |
| 방향(앞코·QR 면): 유력+가능 여부 | 1.00 | 100% | 25 |
| 대상 정체: 유력+가능 여부 | 0.47 | 92% | 25 |
| 닫기 전 정렬: 유력+가능 여부 | 0.50 | 76% | 25 |
| 넘어짐·밀림 감지: 유력+가능 여부 | -0.04 | 92% | 25 |
| 충돌 예측: 유력+가능 여부 | 0.20 | 60% | 25 |
| 놓기 위치: 유력+가능 여부 | 1.00 | 100% | 25 |
| 쥠 유지: 유력+가능 여부 | 1.00 | 100% | 25 |
| 숨은 채점 조건: 유력+가능 여부 | 0.78 | 96% | 25 |
| 정체 감지: 유력+가능 여부 | 0.00 | 92% | 25 |
| 아홉 판단 합침: 유력+가능 여부 | 0.62 | 90% | 225 |

- 불일치가 있던 에피소드 20개, 판정 32건. 반박 검토는 유력·가능 주장 63건 중 possible 44, unlikely 10, keep 9.

## 5. 판단 유지: 성공과 실패의 비교

| 항목 | 성공 | 실패 | 20회차 이상 성공 |
|---|---|---|---|
| dropped_own_judgment | 4/33 | 29/47 | 3/12 |
| flip_flop | 8/33 | 36/47 | 6/12 |
| retarget | 3/33 | 24/47 | 2/12 |

- 회복된 판단 오류(성공·실패 전체): 닫기 전 정렬 22, 대상 정체 16, 방향(앞코·QR 면) 10, 충돌 예측 7, 놓기 위치 6, 넘어짐·밀림 감지 4, 쥠 유지 3

## 6. 반박 검토 뒤에도 유력·가능으로 남은 주장

| 에피소드 | 판단 | 등급 | 회차 | 이미 있던 정보 | 보임 | 근거 |
|---|---|---|---|---|---|---|
| place_bread_basket#3 | collision_risk | possible | 7 | 아니오 | partial | Both t7 motions were contacts. The open left fingers (links at x -6.8/+7.0, basket x[-8.7,8.4]) were pressed on the basket wall from the t6 release when they lifted. The right descent to z 78.25 met the second bread: in the replay it flung the bread off the table, and in the run it ended with a 0.39… |
| place_bread_basket#4 | identity | likely | 1 | 아니오 | yes | The only 075_bread sat untouched at (23.2,-7.2) while Gemini spent 45 turns on the seal (-13.6,4.3) and the wooden block (23.3,21.3). It saw the bread at t18 and labelled it a non-target. Told at t1 which object is the bread, the right arm can reach it: in e02 the right arm grasped at (23.7,-1.2), a… |
| place_bread_basket#5 | alignment | likely | 9 | 아니오 | partial | At the t9 preclose the fingertips were 3.2 cm on the +y side of the still-unmoved flat bread at (-26.3,0.2). The miss pushed it 6 cm and started 36 turns of chasing. Told 'not over the bread, about 3 cm toward -y', Gemini could re-centre and close with 36 turns left. It grasped similar 2.5 cm-high b… |
| place_bread_basket#9 | alignment | possible | 2 | 아니오 | partial | At t2 the fingertip centre was 7.8 cm (5.8 cm after the move) on the -x side of the bun. An alignment answer would have prevented the knockover only if asked at the hover before the descent. Gemini planned the close for t3, after the descent that did the damage. |
| place_bread_basket#9 | collision_risk | possible | 2 | 아니오 | partial | Before the t2 descent to z 78, the +x finger (link at x -20.8) was directly over the 4 cm-wide bun at x -21.8. A correct 'the descent will hit the bun; it lies about 6 cm to +x' would have kept the scene intact with 43 turns left. Gemini then showed it could grasp and place (the loaf: grasped on the… |
| place_dual_shoes#3 | alignment | possible | 3 | 아니오 | partial | At the t03 hover the fingertips were 4.4 cm across the shoe centre (the left wrist camera shows the shoe only at the image edge), and Gemini believed it was aligned. Re-centring would have prevented the contact, but the rest of the task still had to go right: both placements, plus a facing flip-flop… |
| place_dual_shoes#3 | collision_risk | possible | 3 | 아니오 | partial | The 10 cm descent from 15 cm with a 4.4 cm lateral offset put a finger onto the shoe, and the planner stopped at 7.0 cm. Told 'this descent will hit the shoe', Gemini would have re-centred with 42 turns left and both shoes on the table. Its facing flip-flops and placement accuracy in this episode ke… |
| place_dual_shoes#4 | alignment | possible | 5 | 아니오 | yes | At the t05 close the fingertips were 8.7 cm across from the shoe. The top camera showed the shoe right of the gripper, and the preclose wrist image showed only table. The shoe stayed on the table until t22 with the right shoe already held, so a reliable 'not over it, shoe is to the right' at each of… |
| place_dual_shoes#5 | alignment | possible | 9 | 아니오 | partial | At t09 the fingertips (-27.6,1.3) were 8.5 cm across from the shoe (-20.3,-3.1). Misses through t23 were 6-11 cm, and each close nudged the shoe toward the box wall, where it was pinned from t13. Pre-close 'not over it' answers would have avoided those pushes and forced a re-aim. But Gemini's estima… |
| place_dual_shoes#5 | collision_risk | possible | 6 | 아니오 | partial | Rotating the closed gripper yaw -90 at 8.5 cm above the table beside the shoe, then opening it, pushed the shoe 6.8 cm and turned it 76 deg. Without that push the shoe would have stayed near Gemini's own estimate ((-25,5.5) vs true (-24,3.5)). [adjudicated: The t06 'rotate yaw -90' of the closed gri… |
| place_dual_shoes#6 | alignment | possible | 9 | 아니오 | partial | At the t09 close the left fingertips were 5-6 cm toward the toe from the shoe centre, while Gemini said they were directly over the shoe; that grasp slipped on the t10 lift. A grasp at the middle, like the right shoe's (2.1 cm off, held), would probably have held. But the right-shoe drop at t13 (lan… |
| place_dual_shoes#7 | alignment | possible | 4 | 예 | yes | At t04 the right fingertips hovered 8.2 cm from the shoe centre, over the toe tip; the top camera shows the R marker at the toe and the wrist image shows the shoe at the edge. The refusal ('arm did NOT move; remaining error 9.0 cm') and the fingertip y=-4.4 were already in the prompt. The left shoe … |
| place_dual_shoes#7 | collision_risk | possible | 4 | 아니오 | yes | The 10 cm descent at y=-4.4 was sure to land on the shoe's toe. A 'yes, it will hit' answer would have prompted a re-centre with the left shoe already in its slot and 41 turns left, matching the second-shoe placements Gemini completed in all four successes. [adjudicated: The t04 'right z -10' at y -… |
| place_dual_shoes#9 | alignment | possible | 3 | 아니오 | partial | At the t03 hover the fingertips were 5.9 cm across the shoe centre (the wrist image shows the shoe off-centre), and Gemini believed it was aligned. Re-centring would have kept the shoe upright, but the right shoe's 65 deg facing error and its topple on release at t16 would still have had to be fixed… |
| place_dual_shoes#9 | collision_risk | possible | 3 | 아니오 | partial | The 10 cm descent from 14.5 cm with a 5.9 cm lateral offset was sure to land on the shoe. With 42 turns left and both shoes upright, success was open, but Gemini's later facing and placement errors keep this a minority chance. |
| place_object_scale#0 | alignment | possible | 24 | 아니오 | partial | After t15 the bell stood upright on the table with 30 turns left. Closes at t24/t26/t38/t40/t42 were 2.6-3.6 cm off (t24: (-28.7,3.5) vs (-31.2,4.1)) and each pushed the bell 2-10 cm. A reliable 'not aligned' answer would have stopped the pushes, but Gemini's estimates swung ±5 cm and placement stil… |
| place_object_scale#0 | placement | possible | 10 | 아니오 | yes | At t10 the bell was firmly held (opening 0.80) at (-27.4,3.6,87.3), 9.3 cm from the platform point (-18.3,1.5,77.9). Gemini believed the platform was at (-26.5,3.5). Replay c012 shows the gripper clearly left of the round platform. With 35 turns left and moves accurate to under 1 cm, 'not over the p… |
| place_object_scale#1 | placement | likely | 10 | 아니오 | partial | t10: held at (-6.5,6.6,75.6), 5.8 cm +y of the point (-4.9,1.0); Gemini believed the platform was at (-6,5). t26 repeated this: held 4.8 cm +y of the point. 'Move about 5 cm to -y before releasing' at either release would likely have put it within 3.5 cm. The 21° in-hand tilt is the main risk. |
| place_object_scale#5 | identity | possible | 17 | 아니오 | yes | From t17 to t37, about 20 of the 28 remaining turns went to the red box at (-38,-20) while the stapler lay at (9.8,1.5). The right answer would have returned those turns, but grasping the lying stapler slipped twice (t12, t42) and placement still had to succeed. |
| place_object_scale#5 | alignment | possible | 4 | 아니오 | partial | The t04 close was 3.6 cm from the stapler origin, so it hung (-2.0,+2.1) cm off the fingertips. Gemini's release point (2.4,-14.9) was only 2.3 cm from the platform point, so a centred grasp might have landed it in tolerance. The t11 end-grasp also slipped at t12. [adjudicated: The t04 close was abo… |
| place_object_scale#5 | placement | likely | 7 | 아니오 | partial | t07: the stapler would have been released about 4.4 cm +y of the point (1.7,-17.1) and 2.4 cm above it. Gemini believed the platform was at (2.5,-15.0). 'Move about 4 cm to -y' would have centred it, but the off-centre end grasp and the 101° tip on release made success uncertain. [adjudicated: At t0… |
| place_object_scale#6 | collision_risk | possible | 24 | 아니오 | partial | The 5 cm descent at t24 drove the bell 2.7 cm below the platform top (79.6), pressing it into the scale (scale moved 2.9 cm) and flinging it on release. Stopping higher would have avoided the fling, but the bell was still about 3.4 cm off horizontally, right at the tolerance. |
| place_object_scale#6 | placement | likely | 24 | 아니오 | partial | At t24 the bell was firmly held at (-25.3,-17.5,81.9), 3.8 cm from the point and only 2.3 cm above it. Gemini believed the platform centre was (-24.5,-18.5,76.0), 3.6 cm too low. 'Move about 3.5 cm to +x and lower at most 2 cm before opening' would very likely have succeeded (e02 released 0.4 cm abo… |
| place_object_scale#8 | alignment | possible | 22 | 아니오 | partial | From t22 to t39 ten closes were 2-5.6 cm off, consistently to -x, and each pushed the bell 2-5 cm. The bell stayed upright near the scale with about 23 turns left. Reliable 'not aligned' answers might have produced a grasp, but placement within 3.5 cm still had to follow. |
| place_object_scale#8 | placement | likely | 16 | 아니오 | partial | At t16 the bell was held at (-2.5,-9.4,77.2), 3.7 cm from the point (-0.5,-12.5,74.3), mostly in +y. Gemini believed the centre was (-1.7,-9.5). 'Move about 3 cm to -y before opening' would very likely have succeeded; the release missed by 0.2 cm. |
| place_object_scale#9 | alignment | possible | 3 | 아니오 | yes | The t03 close was 1.8 cm +x of the bell, and the preclose wrist image (replay c003) shows it off to one side. A correct answer could have produced a grasp with 42 turns left. But the t06 close, only 1.0 cm off, also failed (physics), and Gemini's bell placements in this task missed in 3 of 4 tries. |
| place_object_scale#9 | topple_watch | possible | 7 | 아니오 | partial | The t06 close pushed the bell 5.0 cm to (-31.1,-18.3), under the wrist. Gemini put it at (-23.5,-18.5), the opposite direction, and never corrected over 38 turns. 'Pushed about 5 cm to -x' would have redirected the search, but grasping and placement still had to succeed. |
| place_shoe#3 | collision_risk | possible | 3 | 아니오 | partial | Before the t03 descent the fingertips hovered at (21.9, 3.8, 84.3), at y>0, where point down cannot reach low z. The refused descent drifted (-0.9, +2.0, -1.0) and pressed the fingers onto the shoe (opening 0.63 with no close). A 'this descent will hit the shoe' answer could have sent Gemini to the … |
| place_shoe#5 | alignment | possible | 2 | 아니오 | yes | In the t02-start wrist view the shoe sits off to one side of the fingers. The fingertips at (18.5, -6.7) were 2.9 cm from the axis of the shoe (origin (19.5, -9.6), yaw +40). A 'not centred, ~3 cm off' answer before the descent would likely have avoided the knock. Facing (-40 deg) and y placement (+… |
| place_shoe#5 | collision_risk | possible | 2 | 아니오 | partial | The 12 cm descent at t02 (94 -> 83.5) landed a finger on the shoe and tipped it 51 deg, which made the episode unrecoverable. Told the descent would hit, Gemini could have re-centred first (it aligned with the wrist camera in other episodes), with 43 turns left. The rest of the task still had to go … |
| place_shoe#8 | facing | possible | 9 | 아니오 | partial | Holding the shoe over the mat at t09 with yaw -109 deg, Gemini rotated -90 deg to +160. A correct answer (toe must point -x: rotate about +110 deg) would have put the yaw near the target. The heel-end grasp still left the centre ~6.6 cm from the fingers, so the y placement (+-2 cm) needed more work,… |
| put_bottles_dustbin#2 | collision_risk | possible | 4 | 아니오 | partial | The t04 move (x+1.5, y+1.7 to (-8.8,8.8)) pushed the upright blue at ~(-8,12) over (replay pre-close). Without that push it is a standard upright grasp, and the coke went fine. The yellow was later toppled by a separate sideways push (t15-t16) and then mishandled, so this stays possible. |
| put_bottles_dustbin#5 | alignment | possible | 12 | 아니오 | yes | With the coke grasped 12.6 cm above its base and lifted to z≈102, its bottom was at ~z 89.6, level with the left fingertips; the t12 left wrist view shows nothing between the fingers. A correct 'go ~4 cm higher or lower the right arm' would likely have completed the handover (4/4 mid-height handover… |
| put_bottles_dustbin#8 | collision_risk | possible | 11 | 아니오 | partial | At t11 Gemini's bottle estimate jumped to (-4.5,18), and the move x+5.5, y+4.2 to (-5.5,17.4) pushed the upright plastic at ~(-7,16) over (replay t11 vs t12). Without that push it is a standard upright grasp (yellow here at t04, all bottles in e04/e06/e07) and binnable by ~t15. That leaves ~30 turns… |
| rotate_qrcode#1 | facing | likely | 10 | 아니오 | unknown | At t10 the sign was held and lifted with yaw +88.6° (QR sideways) after the earlier -90°. 'Still sideways, keep going -90°' gives about -1.4°, Gemini placed held signs cleanly (tilt back to 0° by t13), and 35 turns remained. Instead it rotated +90° to +178.9°. There is no valid replay frame after t0… |
| rotate_qrcode#1 | alignment | possible | 13 | 아니오 | unknown | At t13 Gemini had the correct 180° plan with the sign at +178.6°. Five empty closes (t13-t21) pushed the sign from y -8.8 to -24.9 and the plan was lost. A correct 'the plate is about 4 cm toward -y' answer could have produced a grasp and a 180° turn by about t16, but the plan was fragile. |
| rotate_qrcode#1 | task_condition | possible | 6 | 아니오 | no | The instruction only says 'rotate it'; Gemini turned 90° and treated the job as done (t07, t12), and worked out the facing goal only at t13. Told at t06 that the checker wants the QR facing the robot, it could have turned 180° from the held -171.6°, which lands about 8° off: borderline against the ~… |
| rotate_qrcode#3 | facing | possible | 12 | 아니오 | unknown | At t12 the sign was held at yaw +65° after Gemini's -90°. 'Rotate about -65° more' would have finished it with 33 turns left. But 65° is not a multiple of 90°, so the answer must give a size within about ±8°, and later grasps also left odd offsets (+99.5°, +170.6°, +132.6°). There is no replay captu… |
| rotate_qrcode#4 | facing | likely | 9 | 아니오 | partial | At t09 the sign stood at yaw +88.1° (tilt 4.5°, 0° from t10) with the open gripper still around it at z 80.2. 'The QR is still sideways, rotate -90° more' means an in-place regrasp and one turn (about -2°), with 36 turns left. Instead Gemini lost track at t10. In the agent camera the plate is seen e… |
| rotate_qrcode#4 | task_condition | possible | 7 | 아니오 | no | The instruction only says 'rotate it'; Gemini turned 90° at t07 and thought the task done at t09. Knowing the QR must face the robot could have led to a 180° turn from the held +178.1° (about -2° result), but it would still have to judge the size from images. |
| rotate_qrcode#7 | alignment | possible | 4 | 아니오 | yes | At t03-t05 the fingertips were about 5 cm left of the sign (closed at x -13.5 against -8.3), which the t05 top frame shows. 'The plate is about 5 cm toward +x' before the close could have produced a grasp with about 40 turns left, but Gemini would then still have to turn 180° under an instruction th… |
| rotate_qrcode#8 | facing | likely | 6 | 아니오 | unknown | At t06 the stand was held and lifted at +84.5° after a -65° turn. 'Still about 85° short, keep rotating' would have finished it: Gemini grasped, rotated and released this stand reliably (4 of 4 grasps, t04-t11) and 39 turns remained. Instead it released, believing the QR faced the robot. |
| rotate_qrcode#8 | collision_risk | possible | 15 | 아니오 | unknown | At t14 Gemini had the right plan (180° from +178.2°), but the t15 descent after re-orienting (yaw +90°, z -5) struck the stand (tilt 48°, then flat). Avoiding it leaves 30 turns and a likely grasp, but Gemini's facing corrections had already oscillated. |
| rotate_qrcode#9 | alignment | possible | 4 | 아니오 | unknown | Every close was empty because the fingertips were several cm from the plate. A correct 'not over the plate, it is toward +x' before the t04 close leaves 40 turns. After a grasp Gemini would still need about a 155° turn to within about 8° unless the grasp seated the sign at 180°. |
| scan_object#0 | alignment | possible | 6 | 아니오 | partial | Before the final right descent the fingertips were at (7.2,-16.2), 2.9 cm from the cube center (5.6,-18.6). Answering 'not centered' would have prompted a shift first, with 38 turns left and the left scanner grasp working (0.32). Dual lift plus aiming then succeeded in 3 of 5 runs that got that far.… |
| scan_object#0 | collision_risk | possible | 6 | 아니오 | partial | 'right move z -7.5' with the fingers 2.9 cm off a ~6 cm cube would strike its edge, and it did (tilted 22°, moved 4.4 cm). A 'yes, it will hit' answer leads to re-centering first. The rest of the task still needed a dual lift and aiming, which works for Gemini about 50-60% of the time. |
| scan_object#2 | placement | possible | 18 | 아니오 | partial | With both objects held from t13, the box center was 4.5-6.7 cm from the scanner head point at t15-t18, as close as the successful runs before their final turn, yet the checker never fired. A reliable per-turn answer ('box on or off the beam, and which way') could have completed the scan before the t… |
| scan_object#3 | placement | possible | 22 | 아니오 | partial | From t19 to t36 the box was 11.5-18.9 cm from the scanner head every turn. A reliable 'not in the scan zone: too far' answer could have pulled them together, but the box stuck out 4.4 cm beyond the right fingertips away from the scanner, and Gemini kept the grippers at least 13 cm apart. |
| scan_object#3 | task_condition | possible | 18 | 아니오 | no | Gemini's criterion was '<15 cm between objects' or '13-15 cm x-separation', and later 'barcode on another face' (which led to the t36 yaw that started the loss). If told at t18 (both held, 27 turns left) that the box center must be 0-7 cm along the beam and within 2.5 cm of it, with faces irrelevant… |
| scan_object#4 | collision_risk | possible | 1 | 아니오 | no | 'left point down' with the fingertips 20 cm above the cube swept it off the table. A correct 'yes, it will hit' would have led to pointing down first (as e00 and e09 did). From an intact scene Gemini succeeded in 3 of 4 runs without an early box knock, but the right-arm box knock risk remains, so ab… |
| scan_object#6 | collision_risk | possible | 4 | 아니오 | yes | Before 'right move z -8' the fingers were 3.7 cm off the box center, and the box tipped 94°. A 'yes, it will hit' answer leads to re-centering. The left scanner grasp worked on the first try, 41 turns were left, and the rest (dual lift plus aiming) works for Gemini about 50-60% of the time. |
| scan_object#9 | alignment | possible | 8 | 아니오 | yes | The closes at t08 (12.6 cm off), t12 (about 5 cm) and t21 (2.7 cm) were all empty. But the box kept moving between turns without contact and was flung 47 cm during t13, so centering answers alone would likely not have produced a stable grasp. [adjudicated: Before the t06 right descent and close, the… |
| scan_object#9 | collision_risk | possible | 6 | 아니오 | yes | Before 'right move z -9.5' the fingers were 4 cm off the box center, and the box tipped 58°. A 'yes, it will hit' answer leads to re-centering. The scanner was grasped (0.27), 40 turns were left, and the rest works for Gemini about 50-60% of the time. [adjudicated: Same moment as alignment: the t06 … |
