GAME_Bilel-Yugi_v11_TEST  (CLAUDE-LEAD, chat 5_Lead, 2026-12-26)
WHAT: the assembled game. Vex-set in the 10 Vex zones, 7 Vex Leaders, Pyramid (15 layers + 5 test cards), Summa, new field and camera, new symbols, and a computer opponent that plays with our rules.

INSTALL
 1. Download the game file (you must be logged in to GitHub):
    https://github.com/bilel-theGOATduelist/bilelyugi-client/actions/runs/51867737409/artifacts/17880965719
    The file is BilelYugi-client-lead-v11.zip. Leave it in Downloads (Telechargements). Do not extract it.
 2. Extract this package (right click, Extract All / Extraire tout).
 3. Close the game. Double-click INSTALL_GAME_Bilel-Yugi_v11_TEST.bat and wait for "FINISHED". Target: C:\BilelYugi. You can install it over v10.
UNDO: UNINSTALL_GAME_Bilel-Yugi_v11_TEST.bat puts back every file as it was. Run it BEFORE uninstalling an older package.

TEST 1 - A FULL DUEL AGAINST THE COMPUTER
 1. LAN + AI > Host > OK. (If a deck is refused: Host window, Allowed Cards = "Anything Goes".) You can write 900 in Time limit to have 15 minutes.
 2. Select Deck: BilelYugi_All-Rules.
 3. Click Local AI, then Add AI player. The training partner (BilelYugi_The-AI-Partner) is already chosen.
 4. Ready, then Start.
 5. In the duel: build your Pyramid when asked; during HIS turn use "Vex-set cards from your deck"; he picks blind, you accept, then you click a lit Vex zone.
    With Summa Material A + B on the field: click the Extra Deck, Special Summon, to get the Summa Test Dragon.
TEST 2 - PUZZLES: Test32_EVERYTHING first, then Test24 to Test31, Summa_Test1 and 2.
CAMERA: mouse wheel on the field = zoom. Hold the wheel button and move = move the field. All / Me / Opp = ready views.
SWITCHES: expansions\script\bilelyugi_settings.lua (open with Notepad / Bloc-notes): true = ON, false = OFF for Pyramid, Vex-set, Summa.

FINGERPRINTS (SHA-256)
 EDOPro.exe    17181696 bytes  f081e12e1b5aec39734af476bb430233fc99359ef555698468b56a62ec993c6a  (branch lead-v11)
 ocgcore.dll   4122833 bytes   b44388da9143c49ee8683b66f00f2c40d01a496b0bb42436a07950f36eec27ef
TESTED: the real game on Linux from the same source: full duels against the computer (ABC deck and training partner), Leaders, Vex-set, Pyramid, Summa; more than 900 automatic duels without a problem; the installer in a simulation (install twice, uninstall = exactly the files of before).
NOT TESTED: the game file on Windows. A Pyramid claim was tested in the automatic duels, not looked at on the screen.
CHANGED IN THE GAME FOLDER: EDOPro.exe, ocgcore.dll, WindBot (2 files), 5 databases, 20 scripts, 8 pictures, 21 textures, 1 font, 11 puzzles, 2 decks, 1 line in expansions\strings.conf.
SOURCES FOR THE AIs: FOR-AI_Game-v11_Sources_v1.zip or the GitHub repository bilelyugi-project-allaccounts, folder Game_v11.
