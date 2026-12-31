GAME_Bilel-Yugi_v14_TEST  (CLAUDE-LEAD, chat 5_Lead, 2026-12-31)
EXPLORATORY VERSION: the ideas planned for v14, v15 and v16, all at once. Nothing of v13 was removed.
SAFE VERSION: keep GAME_Bilel-Yugi_v13_TEST. You can always go back (see UNDO).

INSTALL
 1. Download the game file (you must be logged in to GitHub):
    https://github.com/bilel-theGOATduelist/bilelyugi-client/actions/runs/52867179801/artifacts/18289154284
    The file is BilelYugi-client-lead-v14.zip. Leave it in Downloads (Telechargements). Do not extract it.
 2. Extract this package (right click, Extract All / Extraire tout).
 3. Close the game. Double-click INSTALL_GAME_Bilel-Yugi_v14_TEST.bat and wait for "FINISHED". It installs over v13 or over v12.
UNDO: UNINSTALL_GAME_Bilel-Yugi_v14_TEST.bat puts back exactly the version you had before.

SIX PUZZLES, ONE FOR EACH PART (Puzzles, then Load Puzzle)
 Test34 Side Deck, Reload Phase, Bridge cards. Click the pile SIDE on the left: your list. End your turn: the Reload window.
 Test35 Vex-Play and Vex Armaments. In a Vex window: button "Play a Vex-Play card".
 Test36 Break. Make a Chain of 2 cards: a window asks you between the two Links.
 Test37 Blind and Reverse. A Blind card stays face-down in the Chain. Reverse Tide: Link 1 resolves first.
 Test38 Double-sided cards. Click the monster: Activate = turn it over.
 Test39 Extra Deck Spells/Traps, Phase cards, Neutral cards. They appear at the right margin.
A FULL DUEL: LAN + AI, deck BilelYugi_All-Rules (76 cards + Side Deck 27) against BilelYugi_The-AI-Partner.
DECKS: Main Deck and Side Deck up to 120 cards; the Side Deck is never bigger than the Main Deck; 3 copies in Main + Extra + Side together.
TURN THE NEW SIDE DECK RULE OFF: expansions\script\bilelyugi_settings.lua, line BY.side = false.

FINGERPRINTS (SHA-256)
 EDOPro.exe    17255424 bytes  6d3fc7ddf42eac3b70faea73ab83f82ff2a553a1e0733c40c7a526c56ca3a747  (branch lead-v14)
 ocgcore.dll   4132833 bytes   3ce02b2ea954d5b76d9c24848f8dd6622f09444db5b8680af291bf8488b4ae5d
TESTED on Linux from the same source: about 400 automatic duels without a problem; on the screen: the Side Deck, the Reload Phase with the search, a Phase card and a Neutral card, a double-sided card turned over, a Blind card, the Break window, a duel against the computer; the installer in a simulation (over v13 and over v12).
NOT TESTED: the game file on Windows (the sound too); a duel between two PCs; replays; a Reverse card and an Extra Deck Spell on the screen (only in automatic duels).
