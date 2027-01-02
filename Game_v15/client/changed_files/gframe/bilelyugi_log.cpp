//BILEL&&YUGI (CLAUDE-LEAD, chat 5_Lead, v13): THE DUEL LOG. Every action of the duel, with card pictures, in the tab "Duel log" next to the normal log.
//DuelLogMessage reads every message of the engine BEFORE the client changes its field. It only reads: it can never change the duel.
//A card the player may not see has the number 0 here too: the log never tells a hidden card.
#include <algorithm>
#include <cmath>
#include "game_config.h"
#include <irrlicht.h>
#include "game.h"
#include "client_card.h"
#include "client_field.h"
#include "duelclient.h"
#include "data_manager.h"
#include "image_manager.h"
#include "bufferio.h"
#include "core_utils.h"
#include "bilelyugi_ui.h"
#include "CGUITTFont/CGUITTFont.h"

namespace ygo {

using Rect = irr::core::recti;
using Color = irr::video::SColor;
using irr::s32;

namespace {
//colour of the action word
constexpr uint32_t C_SUMMON = 0xffffd27a, C_ACT = 0xff7fe0a6, C_MOVE = 0xffc3cbd8, C_BAD = 0xffff8f86, C_VEX = 0xffc3a5ff, C_PY = 0xff7fd6c6, C_BATTLE = 0xffffa070, C_LP = 0xffff9ab0, C_INFO = 0xff9ecbff;
constexpr uint32_t R_DESTROY = 0x1, R_RELEASE = 0x2, R_MATERIAL = 0x8, R_BATTLE = 0x20, R_COST = 0x80, R_DISCARD = 0x4000;

std::wstring Place(int location, uint32_t sequence, bool pyramid) {
	if(pyramid) return L"Pyramid";
	if(location & LOCATION_OVERLAY) return L"Xyz material";
	switch(location) {
	case LOCATION_DECK: return L"Deck";
	case LOCATION_HAND: return L"hand";
	case LOCATION_MZONE: return sequence >= 7 ? L"Vex Monster Zone " + std::to_wstring(sequence - 6) : sequence >= 5 ? L"Extra Monster Zone" : L"Monster Zone " + std::to_wstring(sequence + 1);
	case LOCATION_SZONE: return sequence >= 8 ? L"Vex Spell/Trap Zone " + std::to_wstring(sequence - 7) : sequence == 5 ? L"Field Zone" : sequence >= 6 ? (mainGame->HasMargin() ? (sequence == 6 ? L"place at the phase bar" : L"neutral zone") : L"Pendulum Zone") : L"Spell/Trap Zone " + std::to_wstring(sequence + 1);
	case LOCATION_GRAVE: return L"Graveyard";
	case LOCATION_REMOVED: return L"banished cards";
	case LOCATION_EXTRA: return L"Extra Deck";
	}
	return L"";
}
std::wstring PhaseName(uint16_t phase) {
	switch(phase) {
	case PHASE_DRAW: return L"Draw Phase";
	case PHASE_PYRAMID: return L"Pyramid Phase";
	case PHASE_RELOAD: return L"Reload Phase";
	case PHASE_STANDBY: return L"Standby Phase";
	case PHASE_MAIN1: return L"Main Phase 1";
	case PHASE_BATTLE_START: return L"Battle Phase";
	case PHASE_MAIN2: return L"Main Phase 2";
	case PHASE_END: return L"End Phase";
	}
	return L"";
}
std::wstring Position(uint8_t p) {
	return p == POS_FACEUP_ATTACK ? L"face-up Attack" : p == POS_FACEDOWN_ATTACK ? L"face-down Attack" : p == POS_FACEUP_DEFENSE ? L"face-up Defense" : L"face-down Defense";
}
}

void Game::LogAdd(int who, uint32_t code, const std::wstring& title, uint32_t color, const std::wstring& detail, int kind) {
	//the same hidden or simple action several times in a row = one line with a number
	if(kind == 2 && !duelLog.empty()) {
		auto& last = duelLog.back();
		if(last.kind == 2 && last.who == who && last.code == code && last.title == title && last.detail == detail && last.link == log_link && code == 0) {
			++last.count;
			return;
		}
	}
	const bool at_end = log_scroll < 0;
	duelLog.push_back({ kind, who, log_link, 1, code, color, title, detail });
	if(at_end) log_scroll = -1;
}
//a card that moved to the field: the next message says if it was a Summon, a Set or an activation. Not said = a simple move
void Game::LogFlushMoves(uint32_t used_code, int used_player, std::wstring* from) {
	for(auto it = log_moves.begin(); it != log_moves.end();) {
		if(from && it->code == used_code && it->who == used_player) {
			*from = it->from;
			it = log_moves.erase(it);
			from = nullptr;
			continue;
		}
		++it;
	}
	if(used_code || used_player >= 0)
		return;
	const auto moves = std::exchange(log_moves, {});
	for(const auto& m : moves)
		LogAdd(m.who, m.code, m.title, m.color, m.from + L"  \u2192  " + m.to);
}
void Game::DuelLogMessage(uint8_t type, const uint8_t* p) {
	if(dInfo.compat_mode)
		return;
	const auto Loc = [&] { auto i = CoreUtils::ReadLocInfo(p, false); i.controler = static_cast<uint8_t>(LocalPlayer(i.controler)); return i; };
	const auto Who = [&] { return static_cast<int>(LocalPlayer(BufferIO::Read<uint8_t>(p))); };
	const auto CardAt = [&](const CoreUtils::loc_info& i) { return i.location ? dField.GetCard(i.controler, i.location & 0x7f, i.sequence) : nullptr; };
	const auto NewDuel = [&] { //the opening hands are drawn before turn 1: keep them, but nothing of the duel before
		if(std::any_of(duelLog.begin(), duelLog.end(), [](const DuelLogEntry& e) { return e.kind == 0; })) { duelLog.clear(); log_scroll = -1; }
	};
	std::unique_lock<epro::mutex> lock(gMutex, std::defer_lock);
	if(!dInfo.isCatchingUp) lock.lock();
	switch(type) { //these messages do not end a move
	case MSG_HINT: case MSG_UPDATE_DATA: case MSG_UPDATE_CARD: case MSG_MOVE: case MSG_SUMMONING: case MSG_SPSUMMONING: case MSG_FLIPSUMMONING: case MSG_SET: case MSG_CHAINING: case MSG_CARD_HINT: case MSG_PLAYER_HINT: case MSG_FIELD_DISABLED:
		break;
	default: LogFlushMoves();
	}
	switch(type) {
	case MSG_START: {
		duelLog.clear(); log_moves.clear(); log_link = 0; log_scroll = -1;
		ClearSide();
		break;
	}
	case MSG_NEW_TURN: {
		const int who = Who();
		if(dInfo.turn == 0) NewDuel();
		log_link = 0;
		LogAdd(who, 0, epro::format(L"TURN {}", dInfo.turn + 1), 0xffffffff, who == 0 ? L"Your turn" : L"Opponent's turn", 0);
		break;
	}
	case MSG_NEW_PHASE: {
		const auto name = PhaseName(BufferIO::Read<uint16_t>(p));
		if(!name.empty()) {
			if(!duelLog.empty() && duelLog.back().kind == 1) duelLog.pop_back(); //a phase where nothing happened
			LogAdd(-1, 0, name, 0xffe0b95f, L"", 1);
		}
		break;
	}
	case MSG_DRAW: {
		if(dInfo.turn == 0) NewDuel();
		const int who = Who();
		const auto n = BufferIO::Read<uint32_t>(p);
		for(uint32_t i = 0; i < n; ++i) {
			const auto code = BufferIO::Read<uint32_t>(p) & 0x7fffffff;
			BufferIO::Read<uint32_t>(p);
			LogAdd(who, code, L"Draw", C_INFO, L"Deck  \u2192  hand");
		}
		break;
	}
	case MSG_MOVE: {
		const auto code = BufferIO::Read<uint32_t>(p);
		const auto from = Loc(), to = Loc();
		const auto reason = BufferIO::Read<uint32_t>(p);
		const auto* card = from.location ? CardAt(from) : nullptr;
		const bool py_from = card && card->IsPyramidHidden(), py_to = (reason & 0x80000000u) != 0;
		if(from.location == to.location && from.controler == to.controler && from.sequence == to.sequence)
			break;
		const uint32_t face = code ? code : (card && !py_from && !py_to && (from.location & LOCATION_ONFIELD) ? card->code : 0);
		LogMove m;
		m.code = py_to ? 0 : face;
		m.who = to.location ? (to.controler <= 1 ? to.controler : 0) : from.controler;
		m.from = from.location ? Place(from.location, from.sequence, py_from) : L"new";
		m.to = Place(to.location, to.sequence, py_to);
		if(from.location && to.location && from.controler != to.controler) { //whose zone, when it changes side
			m.from = (from.controler ? L"opponent's " : L"your ") + m.from;
			m.to = (to.controler ? L"opponent's " : L"your ") + m.to;
		}
		m.title = L"Move"; m.color = C_MOVE;
		const bool vex = (to.location == LOCATION_MZONE && to.sequence >= 7) || (to.location == LOCATION_SZONE && to.sequence >= 8);
		bool wait = false;
		if(py_to) m.title = L"Into the Pyramid", m.color = C_PY;
		else if(py_from) m.title = L"Out of the Pyramid", m.color = C_PY;
		else if(from.location == LOCATION_DECK && vex) m.title = L"Vex-set", m.color = C_VEX;
		else if(to.location & LOCATION_OVERLAY) m.title = L"Becomes Xyz material";
		else if(from.location & LOCATION_OVERLAY) m.title = L"Detached";
		else if((reason & R_DESTROY) && !(to.location & LOCATION_ONFIELD)) m.title = (reason & R_BATTLE) ? L"Destroyed by battle" : L"Destroyed", m.color = C_BAD;
		else if(reason & R_MATERIAL) m.title = L"Used as material", m.color = C_SUMMON;
		else if(reason & R_RELEASE) m.title = L"Tributed", m.color = C_SUMMON;
		else if(reason & R_DISCARD) m.title = L"Discarded", m.color = C_BAD;
		else if(to.location == LOCATION_REMOVED) m.title = L"Banished", m.color = C_BAD;
		else if(to.location == LOCATION_GRAVE) m.title = L"Sent to the Graveyard", m.color = C_BAD;
		else if(to.location == LOCATION_HAND) m.title = L"To the hand", m.color = C_INFO;
		else if(to.location == LOCATION_DECK || to.location == LOCATION_EXTRA) m.title = L"Returned";
		else if((to.location & LOCATION_ONFIELD) && !(from.location & LOCATION_ONFIELD)) m.title = L"Placed on the field", wait = true;
		else if(from.controler != to.controler) m.title = L"Changes side", m.color = C_BAD;
		if(reason & R_COST) m.title += L" (cost)";
		if(wait) log_moves.push_back(m);
		else {
			LogFlushMoves();
			LogAdd(m.who, m.code, m.title, m.color, m.from + L"  \u2192  " + m.to);
		}
		break;
	}
	case MSG_SUMMONING:
	case MSG_SPSUMMONING:
	case MSG_FLIPSUMMONING: {
		const auto code = BufferIO::Read<uint32_t>(p);
		const auto at = Loc();
		std::wstring from;
		LogFlushMoves(code, at.controler, &from);
		LogAdd(at.controler, code, type == MSG_SUMMONING ? L"Normal Summon" : type == MSG_SPSUMMONING ? L"Special Summon" : L"Flip Summon", C_SUMMON,
			(from.empty() ? L"" : from + L"  \u2192  ") + Place(at.location, at.sequence, false) + L", " + Position(static_cast<uint8_t>(at.position)));
		break;
	}
	case MSG_SET: {
		const auto code = BufferIO::Read<uint32_t>(p);
		const auto at = Loc();
		std::wstring from;
		LogFlushMoves(code, at.controler, &from);
		LogAdd(at.controler, code, L"Set", C_SUMMON, (from.empty() ? L"" : from + L"  \u2192  ") + Place(at.location, at.sequence, false));
		break;
	}
	case MSG_CHAINING: {
		const auto code = BufferIO::Read<uint32_t>(p);
		const auto at = Loc();
		const int who = Who();
		const auto loc = BufferIO::Read<uint8_t>(p);
		const auto seq = BufferIO::Read<uint32_t>(p);
		BufferIO::Read<uint64_t>(p);
		const auto link = BufferIO::Read<uint32_t>(p);
		std::wstring from;
		LogFlushMoves(code, at.controler, &from);
		LogFlushMoves();
		log_link = static_cast<int>(link);
		LogAdd(who, code, epro::format(L"Activates (Chain Link {})", link), C_ACT, from.empty() ? L"in the " + Place(loc, seq, false) : L"from the " + from);
		break;
	}
	case MSG_BECOME_TARGET: {
		const auto n = BufferIO::Read<uint32_t>(p);
		for(uint32_t i = 0; i < n; ++i) {
			const auto at = Loc();
			const auto* c = CardAt(at);
			LogAdd(at.controler, c ? c->ShownCode() : 0, L"Targeted", C_INFO, L"in the " + Place(at.location, at.sequence, c && c->IsPyramidHidden()));
		}
		break;
	}
	case MSG_CHAIN_SOLVING: {
		const auto link = BufferIO::Read<uint8_t>(p);
		log_link = link;
		if(link >= 1 && link <= dField.chains.size())
			LogAdd(dField.chains[link - 1].controler, dField.chains[link - 1].code, epro::format(L"Chain Link {} resolves", link), C_ACT, L"");
		break;
	}
	case MSG_CHAIN_NEGATED:
	case MSG_CHAIN_DISABLED: {
		const auto link = BufferIO::Read<uint8_t>(p);
		if(link >= 1 && link <= dField.chains.size())
			LogAdd(dField.chains[link - 1].controler, dField.chains[link - 1].code, type == MSG_CHAIN_NEGATED ? L"Activation negated" : L"Effect negated", C_BAD, epro::format(L"Chain Link {}", link));
		break;
	}
	case MSG_CHAIN_END: {
		log_link = 0;
		break;
	}
	case MSG_POS_CHANGE: {
		const auto code = BufferIO::Read<uint32_t>(p);
		const int who = Who();
		const auto loc = BufferIO::Read<uint8_t>(p);
		const auto seq = BufferIO::Read<uint8_t>(p), before = BufferIO::Read<uint8_t>(p), after = BufferIO::Read<uint8_t>(p);
		const auto* c = dField.GetCard(who, loc, seq);
		LogAdd(who, code ? code : c ? c->code : 0, (before & POS_FACEDOWN) && (after & POS_FACEUP) ? L"Turned face-up" : (before & POS_FACEUP) && (after & POS_FACEDOWN) ? L"Turned face-down" : L"Changes position", C_MOVE,
			loc == LOCATION_MZONE ? Position(before) + L"  \u2192  " + Position(after) : L"in the " + Place(loc, seq, false));
		break;
	}
	case MSG_SWAP: {
		for(int i = 0; i < 2; ++i) {
			const auto code = BufferIO::Read<uint32_t>(p);
			const auto at = Loc();
			LogAdd(at.controler, code, L"Changes side", C_BAD, L"swapped");
		}
		break;
	}
	case MSG_ATTACK: {
		const auto a = Loc(), d = Loc();
		const auto *c1 = CardAt(a), *c2 = CardAt(d);
		const auto Name = [](const ClientCard* c) { return c && c->code ? std::wstring{ gDataManager->GetName(c->code) } : std::wstring{ L"a face-down monster" }; };
		LogAdd(a.controler, c1 ? c1->code : 0, d.location ? L"Attacks" : L"Attacks directly", C_BATTLE, d.location ? L"\u2192  " + Name(c2) : d.controler == a.controler ? L"" : L"\u2192  the player");
		break;
	}
	case MSG_BATTLE: {
		const auto a = Loc();
		const auto atk = static_cast<int32_t>(BufferIO::Read<uint32_t>(p)); BufferIO::Read<uint32_t>(p); BufferIO::Read<uint8_t>(p);
		const auto d = Loc();
		const auto datk = static_cast<int32_t>(BufferIO::Read<uint32_t>(p)), ddef = static_cast<int32_t>(BufferIO::Read<uint32_t>(p));
		const auto* c1 = CardAt(a);
		const auto* c2 = CardAt(d);
		if(c1 && c2)
			LogAdd(a.controler, c1->code, L"Battle", C_BATTLE, epro::format(L"ATK {}  against  {} {}", atk, (c2->position & POS_ATTACK) ? L"ATK" : L"DEF", (c2->position & POS_ATTACK) ? datk : ddef));
		break;
	}
	case MSG_ATTACK_DISABLED: {
		LogAdd(-1, dField.attacker ? dField.attacker->code : 0, L"The attack is stopped", C_BATTLE, L"");
		break;
	}
	case MSG_DAMAGE:
	case MSG_RECOVER:
	case MSG_PAY_LPCOST: {
		const int who = Who();
		const auto n = BufferIO::Read<uint32_t>(p);
		const int now = dInfo.lp[who], after = type == MSG_RECOVER ? now + static_cast<int>(n) : std::max(0, now - static_cast<int>(n));
		LogAdd(who, 0, epro::format(L"{}{} LP", type == MSG_RECOVER ? L"+" : L"-", n), type == MSG_RECOVER ? C_ACT : C_LP, epro::format(L"{}{}  \u2192  {}", type == MSG_PAY_LPCOST ? L"paid:  " : L"", now, after), 3);
		break;
	}
	case MSG_EQUIP: {
		const auto a = Loc(), b = Loc();
		const auto *c1 = CardAt(a), *c2 = CardAt(b);
		LogAdd(a.controler, c1 ? c1->code : 0, L"Equipped", C_MOVE, c2 && c2->code ? L"to " + std::wstring{ gDataManager->GetName(c2->code) } : L"");
		break;
	}
	case MSG_ADD_COUNTER:
	case MSG_REMOVE_COUNTER: {
		const auto counter = BufferIO::Read<uint16_t>(p);
		const int who = Who();
		const auto loc = BufferIO::Read<uint8_t>(p), seq = BufferIO::Read<uint8_t>(p);
		const auto n = BufferIO::Read<uint16_t>(p);
		const auto* c = dField.GetCard(who, loc, seq);
		LogAdd(who, c ? c->code : 0, epro::format(L"{}{} counter{}", type == MSG_ADD_COUNTER ? L"+" : L"-", n, n == 1 ? L"" : L"s"), C_INFO, std::wstring{ gDataManager->GetCounterName(counter) });
		break;
	}
	case MSG_TOSS_COIN:
	case MSG_TOSS_DICE: {
		const int who = Who();
		const auto n = BufferIO::Read<uint8_t>(p);
		std::wstring r;
		for(int i = 0; i < n; ++i) {
			const auto v = BufferIO::Read<uint8_t>(p);
			r += (i ? L", " : L"") + (type == MSG_TOSS_DICE ? std::to_wstring(v) : std::wstring{ v ? L"heads" : L"tails" });
		}
		LogAdd(who, 0, type == MSG_TOSS_DICE ? L"Rolls dice" : L"Tosses a coin", C_INFO, r, 3);
		break;
	}
	case MSG_CONFIRM_DECKTOP:
	case MSG_CONFIRM_CARDS: {
		const int viewer = Who();
		const auto n = BufferIO::Read<uint32_t>(p);
		for(uint32_t i = 0; i < n && i < 20; ++i) {
			const auto code = BufferIO::Read<uint32_t>(p) & 0x7fffffff;
			const int who = Who();
			const auto loc = BufferIO::Read<uint8_t>(p);
			const auto seq = BufferIO::Read<uint32_t>(p);
			const auto* c = type == MSG_CONFIRM_CARDS && loc == LOCATION_REMOVED ? dField.GetCard(who, loc, seq) : nullptr;
			LogAdd(who, code, viewer == 0 || type == MSG_CONFIRM_DECKTOP ? L"Shown to you" : L"Shown to your opponent", C_INFO, L"in the " + Place(loc, seq, c && c->IsPyramidHidden()));
		}
		break;
	}
	case MSG_SHUFFLE_DECK: {
		LogAdd(Who(), 0, L"Shuffles the Deck", C_MOVE, L"", 3);
		break;
	}
	case MSG_WIN: {
		const auto raw = BufferIO::Read<uint8_t>(p);
		log_link = 0;
		LogAdd(raw > 1 ? -1 : LocalPlayer(raw), 0, raw > 1 ? L"DRAW" : LocalPlayer(raw) == 0 ? L"YOU WIN" : L"YOUR OPPONENT WINS", 0xffffffff, L"", 0);
		break;
	}
	case MSG_HINT: {
		const auto hint = BufferIO::Read<uint8_t>(p);
		const int who = Who();
		const auto data = BufferIO::Read<uint64_t>(p);
		if(hint != HINT_LOG)
			break;
		LogFlushMoves();
		std::wstring text{ gDataManager->GetDesc(data, false) }, symbol;
		if(!text.empty() && text[0] >= 0xE900 && text[0] < 0xE920) { symbol = text.substr(0, 1); text.erase(0, 1); }
		const auto cut = text.find(L'|');
		auto title = text.substr(0, cut);
		while(!title.empty() && title.back() == L'!') title.pop_back();
		LogAdd(who, 0, symbol + title, C_VEX, who == 0 ? L"Your Vex window" : L"Opponent's Vex window", 3);
		break;
	}
	}
}
//---------------------------------------------------------------- the picture of the log
class DuelLogView final : public irr::gui::IGUIElement {
public:
	DuelLogView(irr::gui::IGUIEnvironment* env, irr::gui::IGUIElement* parent) : IGUIElement(irr::gui::EGUIET_ELEMENT, env, parent, -1, Rect(0, 0, 10, 10)) { drop(); }
	void draw() override {
		if(IsVisible) mainGame->DrawDuelLog(AbsoluteRect, AbsoluteClippingRect);
	}
	bool OnEvent(const irr::SEvent& event) override {
		if(event.EventType == irr::EET_MOUSE_INPUT_EVENT) {
			const auto& m = event.MouseInput;
			if(m.Event == irr::EMIE_MOUSE_WHEEL) {
				mainGame->ScrollDuelLog(static_cast<int>(-m.Wheel * mainGame->Scale(96)));
				return true;
			}
			const bool bar = m.X > AbsoluteRect.LowerRightCorner.X - mainGame->Scale(18);
			if(m.Event == irr::EMIE_LMOUSE_PRESSED_DOWN) {
				if(bar) { drag = true; Environment->setFocus(this); Jump(m.Y); }
				else for(const auto& r : mainGame->log_rows)
					if(r.second && r.first.isPointInside({ m.X, m.Y })) mainGame->ShowCardInfo(r.second);
				return true;
			}
			if(m.Event == irr::EMIE_LMOUSE_LEFT_UP) { drag = false; return true; }
			if(m.Event == irr::EMIE_MOUSE_MOVED && drag) { if(m.isLeftPressed()) Jump(m.Y); else drag = false; return true; }
		}
		return IGUIElement::OnEvent(event);
	}
private:
	bool drag{ false };
	void Jump(int y) {
		const float k = (y - AbsoluteRect.UpperLeftCorner.Y) / static_cast<float>(std::max(1, AbsoluteRect.getHeight()));
		mainGame->log_scroll = static_cast<int>(std::min(1.f, std::max(0.f, k)) * mainGame->log_height) - AbsoluteRect.getHeight() / 2;
		mainGame->ScrollDuelLog(0);
	}
};
void Game::CreateDuelLog(irr::gui::IGUIElement* tab) {
	duelLogView = new DuelLogView(env, tab);
}
void Game::ScrollDuelLog(int by) {
	const int most = std::max(0, log_height - log_page);
	const int now = (log_scroll < 0 ? most : log_scroll) + by;
	log_scroll = now >= most ? -1 : std::max(0, now); //-1 = follow the newest line
}
void Game::DrawDuelLog(const Rect& area, const Rect& clip) {
	driver->draw2DRectangle(0xff10131b, area, &clip);
	driver->draw2DRectangleOutline(area, 0xff4d5667);
	const int turn_h = Scale(26), phase_h = Scale(18), card_h = Scale(46), line_h = Scale(30), pad = Scale(4), bar = Scale(10);
	const auto Height = [&](const DuelLogEntry& e) { return e.kind == 0 ? turn_h : e.kind == 1 ? phase_h : e.kind == 2 ? card_h : line_h; };
	int total = pad;
	for(const auto& e : duelLog) total += Height(e);
	log_height = total + pad; log_page = area.getHeight();
	const int most = std::max(0, log_height - log_page), scroll = log_scroll < 0 ? most : std::min(log_scroll, most);
	Rect in = area;
	in.UpperLeftCorner += irr::core::vector2di(1, 1); in.LowerRightCorner -= irr::core::vector2di(1, 1);
	in.clipAgainst(clip);
	log_rows.clear();
	const auto Text = [&](irr::gui::CGUITTFont* font, const std::wstring& t, const Rect& r, Color c, bool centre = false) {
		Rect cl = r; cl.clipAgainst(in);
		font->drawustring(t, r + irr::core::vector2di(1, 1), 0xff000000, centre, true, &cl);
		font->drawustring(t, r, c, centre, true, &cl);
	};
	int y = area.UpperLeftCorner.Y + pad - scroll;
	const int x1 = area.UpperLeftCorner.X + pad, x2 = area.LowerRightCorner.X - bar - pad;
	for(const auto& e : duelLog) {
		const int h = Height(e), y0 = y;
		y += h;
		if(y0 > in.LowerRightCorner.Y) break;
		if(y < in.UpperLeftCorner.Y) continue;
		if(e.kind == 0) { //turn
			const Rect r(x1, y0 + 2, x2, y0 + h - 2);
			const Color a(e.who == 0 ? 0xff7a3a16 : e.who == 1 ? 0xff17427a : 0xff4a4a4a), b(e.who == 0 ? 0xffb8622a : e.who == 1 ? 0xff2f74bd : 0xff777777);
			driver->draw2DRectangle(r, a, b, a, b, &in);
			Text(vexTitleFont, e.title + (e.detail.empty() ? L"" : L"   " + e.detail), r, 0xffffffff, true);
			continue;
		}
		if(e.kind == 1) {
			const Rect r(x1, y0, x2, y0 + h);
			const int half = static_cast<int>(textFont->getDimensionustring(e.title).Width) / 2 + Scale(8), my = r.getCenter().Y, mx = r.getCenter().X;
			driver->draw2DRectangle(0x80e0b95f, Rect(x1, my, mx - half, my + 1), &in);
			driver->draw2DRectangle(0x80e0b95f, Rect(mx + half, my, x2, my + 1), &in);
			Text(textFont, e.title, r, e.color, true);
			continue;
		}
		const int indent = e.link > 1 ? std::min(e.link - 1, 4) * Scale(8) : 0;
		const Rect r(x1 + indent, y0 + 1, x2, y0 + h - 1);
		const bool hover = r.isPointInside(vexui::ButtonFace::mouse) && in.isPointInside(vexui::ButtonFace::mouse) && e.code;
		const Color base(e.who == 0 ? 0xff2c1d18 : e.who == 1 ? 0xff162335 : 0xff20232c);
		driver->draw2DRectangle(hover ? base.getInterpolated(0xffffffff, 0.86f) : base, r, &in);
		driver->draw2DRectangle(e.who == 0 ? 0xffff9a6e : e.who == 1 ? 0xff74b0ff : 0xff8a90a0, Rect(r.UpperLeftCorner.X, r.UpperLeftCorner.Y, r.UpperLeftCorner.X + Scale(3), r.LowerRightCorner.Y), &in); //orange = me, blue = the opponent, like the board
		int tx = r.UpperLeftCorner.X + Scale(8);
		if(e.kind == 2) {
			const int ph = h - Scale(6), pw = ph * 7 / 10;
			const Rect pic(tx, y0 + Scale(3), tx + pw, y0 + Scale(3) + ph);
			auto* t = e.code ? imageManager.GetTextureCard(e.code, imgType::ART) : imageManager.tCover[e.who == 1 ? 1 : 0];
			if(t) imageManager.draw2DImageFilterScaled(t, pic, Rect(irr::core::vector2di(0, 0), irr::core::dimension2di(t->getOriginalSize())), &in, nullptr, true);
			tx = pic.LowerRightCorner.X + Scale(7);
			if(e.code) log_rows.emplace_back(r, e.code);
		}
		std::wstring title = e.title;
		if(!title.empty() && title[0] >= 0xE900 && title[0] < 0xE920) {
			const Rect ic(tx, y0 + h / 2 - Scale(10), tx + Scale(20), y0 + h / 2 + Scale(10));
			vexui::ButtonFace::draw_icon(title[0], ic, in);
			title.erase(0, 1);
			tx = ic.LowerRightCorner.X + Scale(6);
		}
		if(e.count > 1) title += epro::format(L"  \u00d7{}", e.count);
		const int right = r.LowerRightCorner.X - Scale(3);
		if(e.kind == 3) {
			const int w = static_cast<int>(textFont->getDimensionustring(title).Width) + Scale(10);
			Text(textFont, title, Rect(tx, y0, right, y0 + h), e.color);
			Text(guiFont, e.detail, Rect(tx + w, y0, right, y0 + h), 0xffc3cbd8);
		} else {
			const int third = h / 3;
			Text(textFont, title, Rect(tx, y0 + 1, right, y0 + third + 1), e.color);
			Text(textFont, e.code ? std::wstring{ gDataManager->GetName(e.code) } : L"Hidden card", Rect(tx, y0 + third, right, y0 + 2 * third + 1), e.code ? 0xffffffff : 0xff9aa2b1);
			Text(guiFont, e.detail, Rect(tx, y0 + 2 * third - 1, right, y0 + h - 1), 0xffaeb7c6);
		}
	}
	if(duelLog.empty())
		Text(textFont, L"The actions of the duel appear here", area, 0xff8a90a0, true);
	if(most > 0) {
		const Rect track(area.LowerRightCorner.X - bar, area.UpperLeftCorner.Y + 1, area.LowerRightCorner.X - 1, area.LowerRightCorner.Y - 1);
		driver->draw2DRectangle(0xff262b36, track, &in);
		const int th = std::max(Scale(24), track.getHeight() * log_page / log_height), ty = track.UpperLeftCorner.Y + (track.getHeight() - th) * scroll / most;
		driver->draw2DRectangle(0xff8a7440, Rect(track.UpperLeftCorner.X + 1, ty, track.LowerRightCorner.X - 1, ty + th), &in);
	}
}

}
