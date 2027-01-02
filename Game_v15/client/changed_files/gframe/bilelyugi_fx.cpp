//BILEL&&YUGI (CLAUDE-LEAD, chat 5_Lead, v12): messages, big announcements, note boxes, phase buttons and the Pyramid window.
//Scripts talk to this file with Duel.Hint:
//  HINT_BANNER (231, player, text id)   a big announcement for that player only. Text = symbol + "TITLE|sentence". The symbol chooses the colour.
//  HINT_PYRAMID (230, 0, data)          where the Pyramid cards are (see PyramidHint). Sent to everybody; it never holds a card number.
#include <cmath>
#include <algorithm>
#include <cwctype>
#include "game_config.h"
#include <irrlicht.h>
#include "game.h"
#include "client_card.h"
#include "client_field.h"
#include "duelclient.h"
#include "data_manager.h"
#include "image_manager.h"
#include "sound_manager.h"
#include "bilelyugi_ui.h"
#include "CGUITTFont/CGUITTFont.h"

namespace ygo {

using Rect = irr::core::recti;
using Color = irr::video::SColor;
using irr::s32;

//---------------------------------------------------------------- pace of the messages (setting "Fast messages")
int Game::MessageFrames(int frames) const { return gGameConfig->fast_messages ? frames : frames * 5 / 2; }
void Game::WaitMessage(int frames, std::unique_lock<epro::mutex>& lock) {
	signalFrame = MessageFrames(frames) * 1000 / 60;
	frameSignal.Wait(lock);
}
//---------------------------------------------------------------- note box (the text that appears when the mouse rests on something)
//the box is wrapped and always entirely inside the window. box = the thing it explains (a player's info box): the note goes under it; otherwise next to the mouse
void Game::PlaceTip(const std::wstring& text, const Rect* box, irr::core::vector2di mouse) {
	const s32 win_w = static_cast<s32>(window_size.Width), win_h = static_cast<s32>(window_size.Height), pad = Scale(10);
	const auto lines = vexui::WrapText(textFont, Symbols(text), std::min<s32>(win_w * 38 / 100, Scale(460)));
	std::wstring all;
	s32 w = 0;
	for(const auto& l : lines) {
		if(!all.empty())
			all += L'\n';
		all += l;
		w = std::max(w, static_cast<s32>(textFont->getDimensionustring(l).Width));
	}
	const s32 h = static_cast<s32>(textFont->getDimensionustring(all).Height) + pad;
	w += pad * 2;
	s32 x, y;
	if(box) {
		x = (box->getCenter().X > (LeftPart() + win_w) / 2) ? box->LowerRightCorner.X - w : box->UpperLeftCorner.X;
		y = box->LowerRightCorner.Y + Scale(4);
	} else {
		x = mouse.X - w - pad;
		y = mouse.Y - h - pad;
		if(x < 0) x = mouse.X + pad * 2;
		if(y < 0) y = mouse.Y + pad * 2;
	}
	x = std::max<s32>(2, std::min(x, win_w - w - 2));
	y = std::max<s32>(2, std::min(y, win_h - h - 2));
	stTip->setRelativePosition(Rect(x, y, x + w, y + h));
	stTip->setBackgroundColor(0xf4141824); //readable over everything, with every skin
	stTip->setOverrideColor(0xfff6edd2);
	stTip->setText(all.data());
}
//text of an effect that affects a player or a card. Many official cards have no such text in the card database (the game wrote "???"):
//then the sentence is taken from the card's own text
std::wstring Game::HintText(uint64_t desc) const {
	const auto text = gDataManager->GetDesc(desc, dInfo.compat_mode);
	if(text != DataManager::unknown_string)
		return std::wstring{ text };
	const auto code = static_cast<uint32_t>(dInfo.compat_mode ? desc >> 4 : desc >> 20);
	const auto name = gDataManager->GetName(code);
	if(name == DataManager::unknown_string)
		return L"An effect applies to you";
	const std::wstring card{ gDataManager->GetText(code) };
	std::wstring found, clause;
	const auto keep = [&found](std::wstring s) {
		while(!s.empty() && (s.front() == L' ' || s.front() == L'\u25cf')) s.erase(0, 1);
		std::wstring low = s;
		for(auto& c : low) c = static_cast<wchar_t>(std::towlower(c));
		if(low.rfind(L"also ", 0) == 0) s.erase(0, 5);
		const bool limit = low.find(L"cannot") != std::wstring::npos || low.find(L"can only ") != std::wstring::npos || low.find(L"for the rest of this turn") != std::wstring::npos || low.find(L"until the end of") != std::wstring::npos;
		const bool own = low.find(L"you can only use") != std::wstring::npos || low.find(L"you can only activate") != std::wstring::npos || low.find(L"cannot be ") == 0 || low.find(L"this card cannot") != std::wstring::npos || low.find(L"this card's") != std::wstring::npos;
		if(limit && !own && (found.empty() || low.find(L"you cannot") != std::wstring::npos || low.find(L"for the rest of this turn") != std::wstring::npos))
			found = s;
	};
	for(size_t i = 0; i < card.size(); ++i) {
		const auto c = card[i];
		if(c == L'\n' || c == L'\r' || (c == L'.' && (i + 1 >= card.size() || std::iswspace(card[i + 1]))) || c == L';' || (c == L',' && card.compare(i, 7, L", also ") == 0)) {
			keep(clause);
			clause.clear();
		} else
			clause += c;
	}
	keep(clause);
	if(found.empty())
		return epro::format(L"\"{}\" affects you (read the card)", name);
	found[0] = static_cast<wchar_t>(std::towupper(found[0]));
	return epro::format(L"\"{}\": {}", name, found);
}
//the font has the four symbol sets: A at U+E900, B at U+E920, C at U+E940, D at U+E960
std::wstring Game::Symbols(std::wstring text) const {
	const int set = std::min(std::max(gGameConfig->symbol_set, 0), 3);
	for(auto& c : text)
		if(c >= 0xE900 && c < 0xE920) c = static_cast<wchar_t>(c + 0x20 * set);
	return text;
}
void Game::ShowSymbolSet() {
	static constexpr const wchar_t* NAMES[] = { L"Symbols: A - Classic", L"Symbols: B - Arcane", L"Symbols: C - Cards", L"Symbols: D - Simple" };
	btnSymbolSet->setText(NAMES[std::min(std::max(gGameConfig->symbol_set, 0), 3)]);
}
//---------------------------------------------------------------- big announcement
//ONE announcement for one action. It says WHERE we are (whose Vex window and why), WHAT happens, and it waits for a click. "Fast messages" = no click.
struct BannerLook { uint32_t dark, light; };
static BannerLook LookOf(wchar_t symbol) {
	switch(symbol) {
	case 0xE901: return { 0xff123a6b, 0xff79b6f5 }; //Vex Block
	case 0xE904: return { 0xff651421, 0xfff08a92 }; //Vex Attack
	case 0xE90B: case 0xE90C: return { 0xff0f433d, 0xff7fd6c6 }; //Pyramid
	case 0xE90E: return { 0xff5c1238, 0xfff08fbb }; //Summa
	default: return { 0xff3a1c86, 0xffbba0ff }; //Vex
	}
}
bool Game::BannerClick() {
	if(!banner.hold)
		return false;
	if(device->getTimer()->getTime() - banner.start > 350) { //a click that was already on its way does not close it
		banner.hold = false;
		banner.start = device->getTimer()->getTime() - (banner.length = 1000) + 200; //it fades out
		actionSignal.Set();
	}
	return true;
}
void Game::ShowBanner(const std::wstring& text, std::unique_lock<epro::mutex>& lock) {
	std::wstring s = text;
	banner.symbol = 0;
	if(!s.empty() && s[0] >= 0xE900 && s[0] < 0xE920) {
		banner.symbol = s[0];
		s.erase(0, 1);
	}
	const auto cut = s.find(L'|');
	banner.title = s.substr(0, cut);
	banner.line = (cut == std::wstring::npos) ? L"" : s.substr(cut + 1);
	banner.context.clear();
	const bool vex = banner.symbol && banner.symbol != 0xE90B && banner.symbol != 0xE90C && banner.symbol != 0xE90E;
	if(vex) {
		std::wstring kind, what;
		vexui::SplitTitle(vex_turn, kind, what);
		banner.context = L"OPPONENT'S VEX WINDOW" + (what.empty() ? L"" : L"   |   " + what);
	}
	AddLog(banner.title + (banner.line.empty() ? L"" : L" " + banner.line));
	const bool mine = banner.line.rfind(L"Your materials", 0) == 0; //my own Summa Summon: I know what I did, no click
	const bool wait = !gGameConfig->fast_messages && !dInfo.isReplay && !mine;
	banner.length = wait ? 0x3fffffff : MessageFrames(70) * 1000 / 60;
	banner.start = device->getTimer()->getTime();
	//an announcement is useless when the place is out of the view: show the whole board during it, then come back
	if(view_idx != 0 && view_back_at == 0) {
		view_back[0] = field_zoom_goal; view_back[1] = field_cx_goal; view_back[2] = field_cy_goal; view_back_idx = view_idx;
		SetFieldViewPreset(0);
	}
	if(view_idx == 0 && view_back[0] > 0.f)
		view_back_at = 0xffffffff;
	gSoundManager->PlaySoundEffect(banner.symbol == 0xE905 ? SoundManager::SFX::VEX_SET : banner.symbol == 0xE90E ? SoundManager::SFX::SUMMA : (banner.symbol == 0xE90B || banner.symbol == 0xE90C) ? SoundManager::SFX::PYRAMID : SoundManager::SFX::VEX_ABILITY);
	if(wait) {
		banner.hold = true;
		actionSignal.Wait(lock);
		banner.hold = false;
	} else {
		signalFrame = banner.length;
		frameSignal.Wait(lock);
	}
	if(view_back_at)
		view_back_at = device->getTimer()->getTime() + (gGameConfig->fast_messages ? 1500 : 4500);
}
void Game::DrawBanner() {
	const uint32_t now = device->getTimer()->getTime();
	if(!dInfo.isInDuel && banner.length) { //the duel ended or was left
		banner.length = 0;
		if(std::exchange(banner.hold, false))
			actionSignal.Set();
	}
	if(view_back_at && now > view_back_at) { //back to the view the player had, unless he moved it himself
		if(view_idx == 0 && dInfo.isInDuel) {
			view_idx = view_back_idx;
			SetFieldView(view_back[0], view_back[1], view_back[2]);
		}
		view_back_at = 0; view_back[0] = 0.f;
	}
	if(!banner.length || now < banner.start)
		return;
	const float t = static_cast<float>(now - banner.start), len = static_cast<float>(banner.length);
	if(t > len) {
		banner.length = 0;
		return;
	}
	const float in = std::min(1.f, t / 200.f), out = std::min(1.f, (len - t) / 200.f), a = std::min(in, out), ease = 1.f - (1.f - in) * (1.f - in) * (1.f - in);
	const auto look = LookOf(banner.symbol);
	const auto Alpha = [a](uint32_t c) { Color k(c); k.setAlpha(static_cast<uint32_t>(k.getAlpha() * a)); return k; };
	const auto field = FieldRect();
	driver->draw2DRectangle(Alpha(0x90000000), field); //the field gets darker: something important happens
	//a plaque: dark body, gold frame, the symbol in its own tile on the left
	const auto lines = vexui::WrapText(vexTitleFont, banner.line, std::min(field.getWidth() - Scale(260), Scale(380)));
	int text_w = static_cast<int>(bannerFont->getDimensionustring(banner.title).Width);
	for(const auto& l : lines) text_w = std::max(text_w, static_cast<int>(vexTitleFont->getDimensionustring(l).Width));
	const int lh = Scale(24), tile = Scale(92), strip = banner.context.empty() ? 0 : Scale(28);
	if(strip) text_w = std::max(text_w, static_cast<int>(textFont->getDimensionustring(banner.context).Width) - tile - Scale(20));
	const int w = std::min(field.getWidth() - Scale(20), tile + text_w + Scale(76)), h = strip + std::max(tile + Scale(32), Scale(58) + lh * static_cast<int>(lines.size()) + Scale(34));
	const auto mid = field.getCenter();
	const int grow = static_cast<int>((1.f - ease) * Scale(26));
	const Rect box(mid.X - w / 2 + grow, mid.Y - h / 2 + grow, mid.X + w / 2 - grow, mid.Y + h / 2 - grow);
	const auto Frame = [&](const Rect& r, Color c, int n) {
		for(int i = 0; i < n; ++i)
			driver->draw2DRectangleOutline(Rect(r.UpperLeftCorner.X + i, r.UpperLeftCorner.Y + i, r.LowerRightCorner.X - 1 - i, r.LowerRightCorner.Y - 1 - i), c);
	};
	for(int i = 1; i <= 7; ++i) driver->draw2DRectangleOutline(Rect(box.UpperLeftCorner.X - i, box.UpperLeftCorner.Y - i, box.LowerRightCorner.X - 1 + i, box.LowerRightCorner.Y - 1 + i), Alpha((look.light & 0xffffff) | ((0x60 / i) << 24)));
	Color top(look.dark), bottom(0xff0c0d14);
	driver->draw2DRectangle(box, Alpha(top.getInterpolated(bottom, 0.62f).color), Alpha(top.getInterpolated(bottom, 0.62f).color), Alpha(bottom.color), Alpha(bottom.color));
	int y = box.UpperLeftCorner.Y;
	if(strip) {
		const Rect r(box.UpperLeftCorner.X, y, box.LowerRightCorner.X, y + strip);
		driver->draw2DRectangle(Alpha(look.dark), r);
		textFont->drawustring(banner.context, r, Alpha(0xffffffff), true, true, &r);
		y += strip;
		driver->draw2DRectangle(Alpha(0xffe0b95f), Rect(box.UpperLeftCorner.X, y - 1, box.LowerRightCorner.X, y));
	}
	Frame(box, Alpha(0xff2a1f08), 1);
	Frame(Rect(box.UpperLeftCorner.X + 1, box.UpperLeftCorner.Y + 1, box.LowerRightCorner.X - 1, box.LowerRightCorner.Y - 1), Alpha(0xffe0b95f), 2);
	const int foot = Scale(26);
	const Rect sym(box.UpperLeftCorner.X + Scale(18), (y + box.LowerRightCorner.Y - foot / 2 - tile) / 2, box.UpperLeftCorner.X + Scale(18) + tile, (y + box.LowerRightCorner.Y - foot / 2 + tile) / 2);
	if(banner.symbol && in >= 1.f) {
		driver->draw2DRectangle(sym, Alpha(look.dark), Alpha(look.dark), Alpha(0xff14121f), Alpha(0xff14121f));
		Frame(sym, Alpha(look.light), 2);
		const int s = static_cast<int>(tile * (0.40f + 0.03f * std::sin(t / 330.f)));
		const auto c = sym.getCenter();
		vexui::ButtonFace::draw_icon(banner.symbol, Rect(c.X - s, c.Y - s, c.X + s, c.Y + s), field);
	}
	const int tx = sym.LowerRightCorner.X + Scale(20);
	const auto Text = [&](irr::gui::CGUITTFont* font, const std::wstring& str, const Rect& r, uint32_t c) {
		font->drawustring(str, r + irr::core::vector2di(1, 2), Alpha(0xff000000), false, true, &box);
		font->drawustring(str, r, Alpha(c), false, true, &box);
	};
	const int block = Scale(40) + lh * static_cast<int>(lines.size());
	int yy = sym.getCenter().Y - block / 2;
	Text(bannerFont, banner.title, Rect(tx, yy, box.LowerRightCorner.X, yy + Scale(38)), look.light);
	yy += Scale(42);
	for(const auto& l : lines) {
		Text(vexTitleFont, l, Rect(tx, yy, box.LowerRightCorner.X, yy + lh), 0xffffffff);
		yy += lh;
	}
	if(banner.hold) {
		const Rect r(box.UpperLeftCorner.X, box.LowerRightCorner.Y - foot, box.LowerRightCorner.X, box.LowerRightCorner.Y - Scale(4));
		Color k(0xffffe3a0);
		k.setAlpha(static_cast<uint32_t>(a * (150 + 100 * std::sin(t / 260.f))));
		textFont->drawustring(L"Click to continue", r, k, true, true, &box);
	}
}
//a small sign under the opponent's box while HE is asked in a Vex window (it says why the window is open, never what he can do)
void Game::DrawVexTurn() {
	if(!vex_turn_open || vex_turn.empty() || !dInfo.isInDuel || banner.length || device->getTimer()->getTime() - vex_turn_since < 400)
		return;
	std::wstring kind, what;
	vexui::SplitTitle(vex_turn, kind, what);
	const std::wstring a = L"Opponent's Vex window: he is choosing", b = what;
	const auto box = PlayerBoxRect(1);
	const int icon = Scale(26), w = icon + Scale(18) + static_cast<int>(std::max(textFont->getDimensionustring(a).Width, textFont->getDimensionustring(b).Width)), h = Scale(40);
	const Rect r(box.LowerRightCorner.X - w, box.LowerRightCorner.Y + Scale(6), box.LowerRightCorner.X, box.LowerRightCorner.Y + Scale(6) + h);
	const float pulse = 0.5f + 0.5f * std::sin(device->getTimer()->getTime() / 260.f);
	driver->draw2DRectangle(r, 0xf0581fa8, 0xf0581fa8, 0xf02a1056, 0xf02a1056);
	driver->draw2DRectangleOutline(r, Color(static_cast<uint32_t>(120 + 135 * pulse), 224, 185, 95));
	vexui::ButtonFace::draw_icon(0xE905, Rect(r.UpperLeftCorner.X + Scale(6), r.getCenter().Y - icon / 2, r.UpperLeftCorner.X + Scale(6) + icon, r.getCenter().Y + icon / 2), r);
	const int tx = r.UpperLeftCorner.X + icon + Scale(12);
	textFont->drawustring(a, Rect(tx, r.UpperLeftCorner.Y, r.LowerRightCorner.X, r.getCenter().Y + 1), 0xffffffff, false, true, &r);
	textFont->drawustring(b, Rect(tx, r.getCenter().Y - 1, r.LowerRightCorner.X, r.LowerRightCorner.Y), 0xffe6dcc0, false, true, &r);
}
//a card that belongs to the other player carries a small sign, in the hand and on the field
void Game::DrawOwnerNotes() {
	if(!dInfo.isInDuel)
		return;
	const auto Tag = [&](const ClientCard* c, int x, int y, const Rect& clip) {
		const std::wstring t = c->owner ? L"HIS card" : L"YOUR card";
		const int w = static_cast<int>(guiFont->getDimensionustring(t).Width) + Scale(8), h = Scale(16);
		const Rect r(x - w / 2, y - h / 2, x + w / 2, y + h / 2);
		driver->draw2DRectangle(c->owner ? 0xff17559c : 0xffb3541c, r, &clip); //blue = the opponent, orange = me, like the board
		driver->draw2DRectangleOutline(r, 0xffffffff);
		guiFont->drawustring(t, r, 0xffffffff, true, true, &clip);
	};
	const auto field = FieldRect();
	const Rect all(LeftPart(), 0, window_size.Width, window_size.Height);
	for(auto* c : dField.hand[0])
		if(c && c->IsBorrowed() && !c->is_moving) {
			const auto& h = c->hand_collision;
			Tag(c, h.getCenter().X, h.UpperLeftCorner.Y + (c->is_hovered ? -Scale(4) : Scale(8)), all);
		}
	for(auto* list : { dField.mzone, dField.szone })
		for(int p = 0; p < 2; ++p)
			for(auto* c : list[p])
				if(c && c->IsBorrowed() && !c->is_moving) {
					const auto s = BoardToScreen(c->curPos.X, c->curPos.Y);
					if(field.isPointInside({ static_cast<s32>(s.X), static_cast<s32>(s.Y) }))
						Tag(c, static_cast<int>(s.X), static_cast<int>(s.Y), field);
				}
}
//---------------------------------------------------------------- the Pyramid: which card is where
//data: bits 0-3 kind. 1 = one card: bit 4 player of the banished pile, bit 5 owner of the Pyramid, 8-15 layer, 16-23 slot, 32-47 place in the pile
//2 = the next cards go to the Pyramid of the player in bit 5.  3 = number of layers (bits 8-15) of the Pyramid of bit 5.  4 = locks of the player in bit 5: bit 8 Build, bit 9 Claim
void Game::PyramidHint(uint64_t data) {
	const int kind = data & 0xf, owner = LocalPlayer((data >> 5) & 1), n = (data >> 8) & 0xff;
	if(kind == 1) {
		auto* c = dField.GetCard(LocalPlayer((data >> 4) & 1), LOCATION_REMOVED, (data >> 32) & 0xffff);
		if(c) {
			c->py = true;
			c->py_owner = owner; c->py_layer = n; c->py_slot = (data >> 16) & 0xff;
		}
	} else if(kind == 2)
		py_dest = owner;
	else if(kind == 3)
		py_tier[owner] = n;
	else if(kind == 4)
		py_lock[owner] = n;
}
int Game::GetPyramidCount(int p) { //cards of the Pyramid of player p (a card may lie in the banished pile of the other player)
	int n = 0;
	for(auto& pile : dField.remove)
		for(auto* c : pile)
			n += c && c->IsPyramidHidden() && c->PyOwner() == p;
	return n;
}
int Game::GetPyramidPile(int p) { //Pyramid cards in the banished pile of player p, whoever owns the Pyramid
	int n = 0;
	for(auto* c : dField.remove[p])
		n += c && c->IsPyramidHidden();
	return n;
}
int Game::GetPyramidLayers(int p) {
	if(py_tier[p] > 0)
		return py_tier[p];
	int layers = 0;
	while(layers * (layers + 1) / 2 < GetPyramidCount(p))
		++layers;
	return layers;
}
//Bilel's rule: a look is only a look. The faces turn down again when the window is closed (or when the effect that showed them is over)
void Game::ForgetPyramidFaces() {
	for(auto& pile : dField.remove)
		for(auto* c : pile)
			if(c) c->py_known = 0;
}
void Game::PyramidPickButtons() {
	const auto n = dField.selected_cards.size();
	const bool ok = n && n >= dField.select_min, cancel = !n && dField.select_cancelable;
	btnPyClose->setText(ok ? L"OK" : cancel ? L"Cancel" : L"Choose");
	btnPyClose->setEnabled(ok || cancel);
}
//a click on a card of the triangle while the player chooses; true = the click was used
bool Game::PyramidClick() {
	auto* c = py_hover;
	if(!wPyramid->isVisible() || !c || !c->is_selectable)
		return false;
	auto& sel = dField.selected_cards;
	if(c->is_selected) {
		c->is_selected = false;
		sel.erase(std::find(sel.begin(), sel.end(), c));
	} else if(sel.size() < dField.select_max) {
		c->is_selected = true;
		sel.push_back(c);
	}
	if(sel.size() >= dField.select_max) {
		py_pick = false;
		wPyramid->setVisible(false);
		dField.SetResponseSelectedCards();
		DuelClient::SendResponse();
	} else
		PyramidPickButtons();
	return true;
}
void Game::OpenPyramidWindow(int p) {
	pyramidView = p;
	py_hover = nullptr;
	btnPyClose->setText(L"Close");
	btnPyClose->setEnabled(true);
	if(py_pick) {
		wPyramid->setText((L"Pyramid: " + py_pick_text).data());
		PyramidPickButtons();
	} else if(!py_seen.empty())
		wPyramid->setText(p == 0 ? L"Pyramid: look at your cards. Close when you are ready" : L"Pyramid: look at your opponent's cards. Close when you are ready");
	else
	wPyramid->setText(p == 0 ? L"Pyramid: your cards stay face-down until you Claim" : L"Pyramid: your opponent's cards");
	const auto field = FieldRect(); //over the field, never over the card information
	const auto size = wPyramid->getRelativePosition().getSize();
	wPyramid->setRelativePosition(irr::core::vector2di(std::max(LeftPart() + 4, field.getCenter().X - size.Width / 2), std::max(4, (static_cast<s32>(window_size.Height) - size.Height) / 2 - Scale(20))));
	wPyramid->setVisible(true);
	env->setFocus(wPyramid);
}
void Game::DrawPyramidWindow() {
	if(!dInfo.isInDuel || is_building || is_siding) {
		for(int p = 0; p < 2; ++p) {
			btnPyZone[p]->setVisible(false);
			py_tier[p] = py_lock[p] = 0;
		}
		wPyramid->setVisible(false);
		py_seen.clear();
		py_pick = false; vex_turn.clear();
		if(std::exchange(py_wait, false))
			actionSignal.Set();
		return;
	}
	if(!wPyramid->isVisible())
		return;
	const int p = pyramidView, layers = GetPyramidLayers(p);
	const auto win = wPyramid->getAbsolutePosition();
	const Rect area(win.UpperLeftCorner.X + Scale(16), win.UpperLeftCorner.Y + Scale(60), win.LowerRightCorner.X - Scale(16), win.LowerRightCorner.Y - Scale(64));
	const Color shadow(0xff000000), gold(0xffe0b95f);
	const auto Text = [&](const std::wstring& s, const Rect& r, Color c, bool hc) {
		textFont->drawustring(s, r + irr::core::vector2di(1, 1), shadow, hc, true, &win);
		textFont->drawustring(s, r, c, hc, true, &win);
	};
	if(layers == 0) {
		Text(L"This Pyramid is empty", area, 0xffd8dce4, true);
		return;
	}
	std::map<int, ClientCard*> at;
	for(auto& pile : dField.remove)
		for(auto* c : pile)
			if(c && c->IsPyramidHidden() && c->PyOwner() == p && c->py_layer)
				at[c->py_layer * 100 + c->py_slot] = c;
	const int shown = std::max(layers, 3), label = Scale(62);
	const Rect tri(area.UpperLeftCorner.X + label, area.UpperLeftCorner.Y, area.LowerRightCorner.X - label, area.LowerRightCorner.Y);
	const float ch = std::min({ static_cast<float>(tri.getHeight()) / shown, static_cast<float>(tri.getWidth()) / shown / 0.74f, static_cast<float>(Scale(118)) }), cw = ch * 0.74f;
	const float top = tri.UpperLeftCorner.Y + (tri.getHeight() - ch * layers) / 2.f, cx = static_cast<float>(tri.getCenter().X);
	const float pulse = 0.5f + 0.5f * std::sin(device->getTimer()->getTime() / 260.f);
	const auto mouse = vexui::ButtonFace::mouse;
	ClientCard* hover = nullptr;
	for(int k = 1; k <= layers; ++k) {
		const float y = top + (k - 1) * ch, x0 = cx - cw * k / 2.f;
		//the step of stone behind the layer
		const Rect step(static_cast<s32>(x0 - cw * 0.16f), static_cast<s32>(y), static_cast<s32>(x0 + cw * (k + 0.16f)), static_cast<s32>(y + ch));
		driver->draw2DRectangle(step, 0xff3c3322, 0xff3c3322, 0xff241d12, 0xff241d12);
		driver->draw2DRectangle(0xff8a7440, Rect(step.UpperLeftCorner.X, step.UpperLeftCorner.Y, step.LowerRightCorner.X, step.UpperLeftCorner.Y + 1));
		Text(epro::format(L"Layer {}", k), Rect(area.UpperLeftCorner.X, static_cast<s32>(y), area.UpperLeftCorner.X + label, static_cast<s32>(y + ch)), 0xffc9b98c, false);
		for(int j = 1; j <= k; ++j) {
			const float x = x0 + (j - 1) * cw, m = ch * 0.04f;
			const Rect r(static_cast<s32>(x + m), static_cast<s32>(y + m), static_cast<s32>(x + cw - m), static_cast<s32>(y + ch - m));
			const auto it = at.find(k * 100 + j);
			if(it == at.end()) { //a hole
				driver->draw2DRectangle(0xb0000000, r);
				driver->draw2DRectangleOutline(r, Color(static_cast<uint32_t>(120 + 120 * pulse), 224, 90, 70));
				if(ch > Scale(40)) Text(L"hole", r, 0xffe59a86, true);
				continue;
			}
			auto* c = it->second;
			auto* pic = c->py_known ? imageManager.GetTextureCard(c->py_known, imgType::ART) : imageManager.tCover[c->controler];
			if(pic)
				imageManager.draw2DImageFilterScaled(pic, r, Rect(irr::core::vector2di(0, 0), irr::core::dimension2di(pic->getOriginalSize())), &win, nullptr, true);
			const bool in = r.isPointInside(mouse);
			if(in) hover = c;
			if(c->controler != p) //a card of the other player lies in this Pyramid
				driver->draw2DRectangleOutline(Rect(r.UpperLeftCorner.X - 1, r.UpperLeftCorner.Y - 1, r.LowerRightCorner.X + 1, r.LowerRightCorner.Y + 1), 0xffc46cff);
			if(in || c->py_known)
				driver->draw2DRectangleOutline(r, in ? Color(0xffffffff) : gold);
			if(py_pick && !c->is_selectable)
				driver->draw2DRectangle(0x90000000, r);
			if(py_seen.count(c) || (py_pick && c->is_selectable)) { //shown right now, or a card the player can choose
				const Color glow = c->is_selected ? Color(0xff6dff8a) : in && py_pick ? Color(0xffffffff) : Color(static_cast<uint32_t>(90 + 165 * pulse), 255, 230, 140);
				for(int i = 1; i <= 3; ++i)
					driver->draw2DRectangleOutline(Rect(r.UpperLeftCorner.X - i, r.UpperLeftCorner.Y - i, r.LowerRightCorner.X + i, r.LowerRightCorner.Y + i), glow);
			}
		}
	}
	if(hover != py_hover) {
		py_hover = hover;
		if(hover && hover->py_known)
			ShowCardInfo(hover->py_known);
		else if(hover)
			ClearCardInfo(hover->controler);
	}
	const int cards = GetPyramidCount(p), holes = std::max(0, layers * (layers + 1) / 2 - cards);
	std::wstring info = epro::format(L"{} card{}", cards, cards == 1 ? L"" : L"s");
	if(holes) info += epro::format(L"   |   {} hole{}: no Claim", holes, holes == 1 ? L"" : L"s");
	if(py_lock[p] & 1) info += L"   |   Build is locked";
	if(py_lock[p] & 2) info += L"   |   Claim is locked";
	Text(info, Rect(area.UpperLeftCorner.X, win.LowerRightCorner.Y - Scale(62), area.LowerRightCorner.X, win.LowerRightCorner.Y - Scale(44)), 0xffffe3a0, true);
}

}

//---------------------------------------------------------------- phase buttons
namespace vexui {

using Rect = irr::core::recti;
using irr::video::SColor;
using irr::s32;

irr::gui::IGUIElement* PhaseFace::current = nullptr;
bool PhaseFace::can_click = false;
PhaseFace::PhaseFace(irr::gui::IGUIEnvironment* env, irr::gui::IGUIButton* button, irr::gui::IGUIFont* f, const wchar_t* _full, uint32_t _color) :
	IGUIElement(irr::gui::EGUIET_ELEMENT, env, button, -1, Rect(0, 0, 1, 1)), font(f), full(_full), color(_color) {
	for(const wchar_t* c = button->getText(); c && *c; ++c)
		brief += (*c >= 0xff01 && *c <= 0xff5e) ? static_cast<wchar_t>(*c - 0xfee0) : *c;
	setNotClipped(true);
	drop();
}
void PhaseFace::draw() {
	if(!IsVisible || !Parent)
		return;
	auto* driver = Environment->getVideoDriver();
	const Rect r = Parent->getAbsolutePosition(), clip = Parent->getAbsoluteClippingRect();
	//THREE states, clearly different: the CURRENT phase (gold), a phase the player can go to with a click (coloured), the others (dark)
	const bool now = Parent == current, on = !now && can_click && Parent->isEnabled(), hover = on && r.isPointInside(ButtonFace::mouse);
	const SColor base(now ? 0xffe0a92e : on ? color : 0xff1b1e27);
	const auto Tone = [&](uint32_t with, float d) { return base.getInterpolated(SColor(with), 1.f - d); };
	const SColor t = Tone(0xffffffff, hover ? 0.30f : now ? 0.35f : on ? 0.12f : 0.05f), b = Tone(0xff000000, hover ? 0.05f : now ? 0.15f : 0.35f);
	driver->draw2DRectangle(r, t, t, b, b, &clip);
	const SColor edge(hover ? 0xffffffff : now ? 0xfffff3c4 : on ? Tone(0xffffffff, 0.45f) : 0xff454b5a);
	const auto& p = r.UpperLeftCorner; const auto& q = r.LowerRightCorner;
	driver->draw2DRectangle(edge, Rect(p.X, p.Y, q.X, p.Y + 1), &clip); driver->draw2DRectangle(edge, Rect(p.X, q.Y - 1, q.X, q.Y), &clip);
	driver->draw2DRectangle(edge, Rect(p.X, p.Y, p.X + 1, q.Y), &clip); driver->draw2DRectangle(edge, Rect(q.X - 1, p.Y, q.X, q.Y), &clip);
	const auto& text = (static_cast<s32>(font->getDimension(full.data()).Width) + 8 <= r.getWidth()) ? full : brief;
	if(!now) font->draw(text.data(), r + irr::core::vector2di(1, 1), SColor(0xc0000000), true, true, &clip);
	font->draw(text.data(), r, SColor(now ? 0xff1c1300 : on ? 0xffffffff : 0xff8a90a0), true, true, &clip);
}

}
