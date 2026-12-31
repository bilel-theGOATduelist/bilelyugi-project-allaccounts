--Summa Test 1 (RELAY): two materials. A(1200/800)+B(1800/1000) = 3000/1800 -> Summa Test Dragon.
--Check: A + Near-Miss (1800/900) must NOT work (DEF 1700 != 1800).
Debug.SetAIName("Test")
Debug.ReloadFieldBegin(DUEL_ATTACK_FIRST_TURN+DUEL_SIMPLE_AI+DUEL_PSEUDO_SHUFFLE,5)
Debug.SetPlayerInfo(0,8000,0,0)
Debug.SetPlayerInfo(1,8000,0,0)
Debug.AddCard(900100001,0,0,LOCATION_EXTRA,0,POS_FACEDOWN)
Debug.AddCard(900100002,0,0,LOCATION_MZONE,0,POS_FACEUP_ATTACK)
Debug.AddCard(900100003,0,0,LOCATION_MZONE,1,POS_FACEUP_ATTACK)
Debug.AddCard(900100004,0,0,LOCATION_MZONE,2,POS_FACEUP_ATTACK)
Debug.ReloadFieldEnd()
Debug.ShowHint("Summa: Summon the Summa Test Dragon (3000/1800) with materials whose ATK and DEF add up EXACTLY.")
aux.BeginPuzzle()
