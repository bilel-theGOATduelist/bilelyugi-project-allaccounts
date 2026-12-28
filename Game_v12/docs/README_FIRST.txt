GAME_Bilel-Yugi_v12_TEST  (CLAUDE-LEAD, chat 5_Lead, 2026-12-28)
WHAT: v11 improved after your test: big announcements, slower messages, one-piece field, better phase buttons, readable notes, pictures, 6 new Pyramid cards.

INSTALL
 1. Download the game file (you must be logged in to GitHub):
    https://github.com/bilel-theGOATduelist/bilelyugi-client/actions/runs/52262858043/artifacts/18036887196
    The file is BilelYugi-client-lead-v12.zip. Leave it in Downloads (Telechargements). Do not extract it.
 2. Extract this package (right click, Extract All / Extraire tout).
 3. Close the game. Double-click INSTALL_GAME_Bilel-Yugi_v12_TEST.bat and wait for "FINISHED". Install it over v11.
UNDO (back to v11): UNINSTALL_GAME_Bilel-Yugi_v12_TEST.bat. Every file of v11 comes back. Run it BEFORE you uninstall v11.
KEEP your v11 ZIP: it is your safe copy.

TEST 1 - THE PYRAMID CARDS: Puzzles > BilelYugi_Test33_PYRAMID-Cards > Load Puzzle. Both Pyramids have 3 layers. Play the 9 cards of your hand. Click a Pyramid to see its triangle.
TEST 2 - A FULL DUEL: LAN + AI > Host > OK > deck BilelYugi_All-Rules > Local AI > Add AI player > Ready > Start.
    Look at: his Vex-set (announcement, landing, sound), his abilities, the phase buttons when you zoom, the note when the mouse is on your name box.
TEST 3 - SUMMA: puzzle Summa_Test1. Click the Extra Deck, Special Summon.
MESSAGES TOO SLOW? In the duel: Quick Settings (tab on the left) > "Fast messages".
RULES ON/OFF: expansions\script\bilelyugi_settings.lua (Notepad / Bloc-notes). The installer writes a new one with everything ON.

FINGERPRINTS (SHA-256)
 EDOPro.exe    17204224 bytes  ed0c0ae2a424c0b367b354b652bb47a171263cefeac58024ce838fb9af7d3e33  (branch lead-v12)
 ocgcore.dll   4123345 bytes   bf371b1e335f8d85fdd71364fb41abe105a5f140a81ea1f79171dbfe91ca5d67
TESTED on Linux from the same source: duels against the computer, Summa, Leaders, Vex-set, 6 of the 11 Pyramid cards by hand, all zooms; more than 500 automatic duels without a problem; the installer in a simulation (no game file = nothing changed; install twice; uninstall = exactly the files of v11).
NOT TESTED: the game file on Windows; the sounds by ear; a duel between two PCs; replays; Pyramid Gift and Barrier on the screen (only in automatic duels).
SOURCES FOR THE AIs: FOR-AI_Game-v12_Sources_v1.zip or GitHub bilelyugi-project-allaccounts, folder Game_v12.
