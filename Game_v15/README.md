# Bilel&&Yugi v15 (CLAUDE-LEAD, 2027-01-02)
**The Lead builds the whole game; Gemini Pro makes the custom cards. Every other AI starts from this folder (message `docs/DOCS_Message_LEAD-to-ALL_New-Organisation_v1.txt`).**

Everything needed to rebuild, change and continue the game. Read this page, then only the part you need.

| Folder | What | Owner |
|---|---|---|
| `game-files/` | exactly what is installed into `C:\BilelYugi` (scripts, card databases, pictures, fonts, puzzles, decks) | all |
| `card_kit/` | **new cards**: `make_cards.py` + 4 working examples + `card_picture.py` (the duel card FRAMES of every family, finished card pictures from an image in `art/`). Guide: `docs/GUIDE_New-Cards_for-Gemini_v4.txt` | Gemini |
| `engine/` | one patch on ocgcore commit `baa3881` + how to build `ocgcore.dll` | Lead |
| `client/` | two patches on EDOPro 41.0.2 (first Trinity's `pyramid_phase`, then the Lead's `lead_windows`), the changed files in full, the GitHub build recipe | Lead |
| `scripts-source/` | the tables that write the scripts: `strings.py` (all window texts), `leaders.py`, `puzzles.py`, `pycards.py` (Pyramid cards), `cards14.py` (the 35 cards of the new mechanics), `art.py`/`art2.py`/`assets.py`/`ic.py` (pictures), `sounds.py`, `window.tmpl.lua` (the Vex window). Run `build.sh` | Lead |
| `computer-opponent/` | WindBot patch: Vex zones + answers to our windows (`gen.py`) | Lead |
| `tests/` | `v14.py` (start it with `r.sh`) = hundreds of automatic duels; `auto.py` = plays the real game by looking at the screen; `batsim.py` = tests the installer | Lead |
| `docs/` | guide, messages, rules of the ability windows | all |

## The game in 10 lines
1. The engine (`ocgcore.dll`) loads `bilelyugi_global.lua` at the start of every duel. `bilelyugi_settings.lua` switches each rule ON/OFF.
2. Pyramid: `bilelyugi_pyramid.lua` (Trinity). Summa: `proc_summa.lua` (Relay). Leaders: `bilelyugi_vex_interactions.lua` (Gemini + Lead). Vex window and Vex-set: `bilelyugi_vex_window.lua`, `bilelyugi_vex.lua` (Lead).
3. Vex zones: Monster Zones sequence 7-11, Spell/Trap Zones sequence 8-12 (`Duel.MoveToVexZone`).
4. `REASON_PYRAMID` 0x80000000 = "this card enters the Pyramid".
5. Texts are in `.cdb` files; a text that starts with a symbol (U+E900...) gives the button its color.
6. The screen: `client/changed_files/bilelyugi_view.cpp` (camera, board, zones, hands), `bilelyugi_ui.cpp` (windows), `bilelyugi_fx.cpp` (announcements, notes, message time, Pyramid triangle), `bilelyugi_log.cpp` (duel log).
7. Official puzzles stay official: our rules are OFF in a puzzle unless it sets `BILELYUGI_RULES`.
8. Card numbers: see section 2 of the guide.
9. Windows client: branch `lead-v15` of `bilelyugi-client`; every push builds it.
10. New in v14: `bilelyugi_side.lua` (Side Deck, Reload, Bridge), `bilelyugi_vexplay.lua`, `bilelyugi_chain.lua` (Break, Blind, Reverse), `bilelyugi_newcards.lua` (double-sided, Extra Deck Spells/Traps, Phase, Neutral); client `bilelyugi_side.cpp`. Rules: handoff v90, section 39.
11. New in v15: client `bilelyugi_spread.cpp` (the spread deck), field art on the whole mat, one Phase zone, Vex frame C1. Rules: handoff v92, section 41.
12. Never edit a file of another owner without telling him; new package = new name.

The scripts contain paths of the Lead's own workspace (`/home/claude/...`): change them to yours.
