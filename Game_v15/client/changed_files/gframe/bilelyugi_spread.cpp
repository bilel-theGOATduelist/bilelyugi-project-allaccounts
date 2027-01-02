//BILEL&&YUGI (CLAUDE-LEAD, chat 5_Lead, v15): THE SPREAD DECK. The player who picks hidden cards in the opponent's deck (Vex-set) sees the deck spread like a fan between two hands:
//the place under the mouse opens, the rest is squeezed (mouse wheel = how much). Click = pick. Every pick has a number and a place in the tray: click the number or the tray to give it back.
//Nothing is sent before the button OK (except when only 1 card is asked). Cards that the script does not offer (refused before) are dark with a cross.
#include <algorithm>
#include <cmath>
#include "game_config.h"
#include <irrlicht.h>
#include "game.h"
#include "image_manager.h"
#include "client_card.h"
#include "client_field.h"
#include "duelclient.h"
#include "bilelyugi_ui.h"
#include "CGUIImageButton/CGUIImageButton.h"
#include "CGUITTFont/CGUITTFont.h"

namespace ygo {

using Rect = irr::core::recti;
using Color = irr::video::SColor;
using Pos = irr::core::vector2di;

static constexpr float HALF = 0.42f; //half opening of the fan (radians)
//the lens: t and c are places between 0 and 1. The place c does not move, what is near c opens, what is far is squeezed, the two ends never move
static float Lens(float t, float c, float zoom) {
	const auto f = [zoom](float x) { return (zoom + 1.f) * x / (zoom * x + 1.f); };
	if(t >= c)
		return c >= 1.f ? 1.f : c + (1.f - c) * f((t - c) / (1.f - c));
	return c <= 0.f ? 0.f : c - c * f((c - t) / c);
}
bool Game::OpenSpread(const std::wstring& text) {
	const auto& sel = dField.selectable_cards;
	if(sel.empty() || dField.select_cancelable || dField.select_min != dField.select_max || !dField.select_min)
		return false;
	const int p = sel[0]->controler;
	for(const auto* c : sel)
		if(c->location != LOCATION_DECK || c->controler != p || p != 1 || c->ShownCode())
			return false;
	spread = {};
	spread.text = text;
	spread.cards = dField.deck[p];
	std::reverse(spread.cards.begin(), spread.cards.end()); //the top card of the deck is on the left
	spread.lift.assign(spread.cards.size(), 0.f);
	spread.last = device->getTimer()->getTime();
	dField.hovered_card = nullptr; dField.hovered_location = 0; //no lit zone under the fan
	spread.on = true;
	return true;
}
//the measures of the picture, from the free part of the window
Game::SpreadView Game::GetSpreadView() const {
	SpreadView v;
	v.field = FieldRect();
	const float w = static_cast<float>(v.field.getWidth()), h = static_cast<float>(v.field.getHeight());
	v.s = std::min(w / 760.f, h / 470.f);
	v.cx = static_cast<float>(v.field.getCenter().X);
	v.cy = v.field.UpperLeftCorner.Y + h * 0.43f;
	v.radius = std::min(1000.f * v.s, w * 0.93f);
	const int n = static_cast<int>(dField.select_max), sw = static_cast<int>(44 * v.s), sh = static_cast<int>(64 * v.s), gap = static_cast<int>(10 * v.s), ok = static_cast<int>(150 * v.s);
	const int all = n > 1 ? n * sw + (n - 1) * gap + 2 * gap + ok : 0;
	int x = static_cast<int>(v.cx) - all / 2;
	const int y = v.field.LowerRightCorner.Y - sh - static_cast<int>(14 * v.s);
	if(n > 1) {
		for(int i = 0; i < n; ++i, x += sw + gap)
			v.slots.emplace_back(x, y, x + sw, y + sh);
		v.ok = Rect(x + gap, y + sh / 2 - static_cast<int>(21 * v.s), x + gap + ok, y + sh / 2 + static_cast<int>(21 * v.s));
	}
	v.fan_bottom = y - static_cast<int>(6 * v.s);
	return v;
}
int Game::SpreadFocus() const { return static_cast<int>(std::lround(spread.u * (static_cast<float>(spread.cards.size()) - 1.f))); }
//centre, angle and size of card i
Game::SpreadCard Game::GetSpreadCard(const SpreadView& v, int i) const {
	const float n = std::max(1.f, static_cast<float>(spread.cards.size()) - 1.f), t = i / n, d = (t - spread.uu) * n;
	SpreadCard c;
	c.angle = (Lens(t, spread.uu, spread.zz) - 0.5f) * 2.f * HALF * spread.open;
	c.scale = v.s * (1.f + 0.22f * std::exp(-d * d / 5.f) * spread.open);
	const float r = v.radius + spread.lift[i] * 46.f * v.s;
	c.x = v.cx + std::sin(c.angle) * r;
	c.y = v.cy + v.radius - std::cos(c.angle) * r;
	c.badge = Pos(static_cast<int>(c.x + std::sin(c.angle) * 64.f * c.scale), static_cast<int>(c.y - std::cos(c.angle) * 64.f * c.scale));
	return c;
}
void Game::SpreadToggle(ClientCard* card) {
	auto& sel = dField.selected_cards;
	const auto it = std::find(sel.begin(), sel.end(), card);
	if(it != sel.end()) {
		card->is_selected = false;
		sel.erase(it);
	} else if(card->is_selectable && sel.size() < dField.select_max) {
		card->is_selected = true;
		sel.push_back(card);
		if(dField.select_max == 1)
			SpreadSend();
	}
}
void Game::SpreadSend() {
	if(dField.selected_cards.size() != dField.select_max)
		return;
	spread.on = false;
	dField.SetResponseSelectedCards();
	DuelClient::SendResponse();
}
//true = the event belongs to the spread deck
bool Game::SpreadEvent(const irr::SEvent& event) {
	if(!spread.on)
		return false;
	if(event.EventType == irr::EET_KEY_INPUT_EVENT && event.KeyInput.PressedDown && event.KeyInput.Key == irr::KEY_RETURN && dField.selected_cards.size() == dField.select_max) {
		SpreadSend();
		return true;
	}
	if(event.EventType != irr::EET_MOUSE_INPUT_EVENT)
		return false;
	const auto& m = event.MouseInput;
	const Pos at(m.X, m.Y);
	const auto v = GetSpreadView();
	if(at.X < LeftPart()) { //the card information, the log and the settings still work
		spread.inside = false;
		return false;
	}
	const auto above = [&]() { return std::hypot(at.X - v.cx, at.Y - (v.cy + v.radius)) > v.radius + 70.f * v.s; };
	const auto On = [&](int i) { //is the mouse on card i?
		const auto c = GetSpreadCard(v, i);
		const float dx = at.X - c.x, dy = at.Y - c.y;
		return std::abs(dx * std::cos(c.angle) + dy * std::sin(c.angle)) <= 48.f * c.scale && std::abs(dy * std::cos(c.angle) - dx * std::sin(c.angle)) <= 75.f * c.scale;
	};
	switch(m.Event) {
	case irr::EMIE_MOUSE_MOVED:
		spread.mouse = at;
		spread.inside = at.Y < v.fan_bottom;
		if(above()) //over the fan, where the picked cards stick out: the fan waits, so that they can be clicked
			spread.inside = false;
		if(spread.inside) {
			const float a = std::asin(std::max(-1.f, std::min(1.f, (at.X - v.cx) / v.radius)));
			spread.u = std::max(0.f, std::min(1.f, (a / HALF + 1.f) / 2.f));
		}
		return true;
	case irr::EMIE_MOUSE_WHEEL:
		spread.zoom = std::max(2.f, std::min(16.f, spread.zoom + (m.Wheel > 0 ? 1.f : -1.f)));
		return true;
	case irr::EMIE_LMOUSE_PRESSED_DOWN: {
		if(spread.open < 0.6f)
			return true;
		for(size_t i = 0; i < v.slots.size() && i < dField.selected_cards.size(); ++i) {
			if(v.slots[i].isPointInside(at)) {
				SpreadToggle(dField.selected_cards[i]);
				return true;
			}
		}
		if(dField.select_max > 1 && v.ok.isPointInside(at)) {
			SpreadSend();
			return true;
		}
		if(at.Y >= v.fan_bottom)
			return true;
		if(above()) { //a picked card that sticks out of the fan: give it back. The nearest number wins
			ClientCard* best = nullptr;
			double closest = 1e9;
			for(size_t i = 0; i < spread.cards.size(); ++i) {
				if(!spread.cards[i]->is_selected || !On(static_cast<int>(i)))
					continue;
				const double d = at.getDistanceFrom(GetSpreadCard(v, static_cast<int>(i)).badge);
				if(d < closest) {
					closest = d;
					best = spread.cards[i];
				}
			}
			if(best) {
				SpreadToggle(best);
				return true;
			}
		}
		if(On(SpreadFocus())) //the card in front, under the mouse
			SpreadToggle(spread.cards[SpreadFocus()]);
		return true;
	}
	default:
		return true;
	}
}
void Game::DrawSpread() {
	if(!spread.on)
		return;
	if(!dInfo.isInDuel || dInfo.curMsg != MSG_SELECT_CARD || spread.cards.empty()) { //the duel ended, or the time is over
		spread.on = false;
		return;
	}
	const auto now = device->getTimer()->getTime();
	const float dt = std::min(60u, now - spread.last) / 16.7f;
	spread.last = now;
	const auto To = [dt](float& a, float b, float speed) { a += (b - a) * (1.f - std::pow(1.f - speed, dt)); if(std::abs(a - b) < 0.0005f) a = b; };
	To(spread.uu, spread.u, 0.22f); To(spread.zz, spread.zoom, 0.2f); To(spread.open, 1.f, 0.085f);
	const auto v = GetSpreadView();
	const int focus = SpreadFocus(), n = static_cast<int>(spread.cards.size());
	for(int i = 0; i < n; ++i)
		To(spread.lift[i], spread.cards[i]->is_selected ? 1.f : (i == focus && spread.inside) ? 0.55f : 0.f, 0.28f);
	driver->draw2DRectangle(Color(0xb8080612), v.field);
	auto* cover = imageManager.tCover[1];
	const Rect src(Pos(0, 0), irr::core::dimension2di(cover->getOriginalSize()));
	const auto Line = [&](Pos* q, uint32_t color, int width) {
		static const int order[5] = { 0, 1, 3, 2, 0 };
		for(int k = 0; k < width; ++k)
			for(const auto& o : { Pos(k, 0), Pos(0, k), Pos(-k, 0), Pos(0, -k) }) {
				for(int i = 0; i < 4; ++i)
					driver->draw2DLine(q[order[i]] + o, q[order[i + 1]] + o, Color(color));
				if(!k)
					break;
			}
	};
	const auto Card = [&](int i) {
		const auto c = GetSpreadCard(v, i);
		const float w = 46.f * c.scale, h = 67.f * c.scale, co = std::cos(c.angle), si = std::sin(c.angle);
		const auto At = [&](float x, float y) { return Pos(static_cast<int>(std::lround(c.x + x * co - y * si)), static_cast<int>(std::lround(c.y + x * si + y * co))); };
		Pos q[4] = { At(-w, -h), At(w, -h), At(-w, h), At(w, h) };
		const auto* card = spread.cards[i];
		const bool bad = !card->is_selectable && !card->is_selected, hover = i == focus && spread.inside;
		irr::gui::Draw2DImageQuad(driver, cover, src, q, true, Color(bad ? 0xff3c3c44 : hover || card->is_selected ? 0xffffffff : 0xffd4d4d4));
		Line(q, card->is_selected ? 0xffffcf5a : hover ? (bad ? 0xffff8a7a : 0xffffffff) : 0xff120a1c, card->is_selected || hover ? 3 : 1);
		if(bad)
			for(int k = -2; k <= 2; ++k) {
				driver->draw2DLine(At(-w * 0.5f + k, -h * 0.34f), At(w * 0.5f + k, h * 0.34f), Color(0xffe0705f));
				driver->draw2DLine(At(w * 0.5f + k, -h * 0.34f), At(-w * 0.5f + k, h * 0.34f), Color(0xffe0705f));
			}
	};
	for(int i = 0; i < focus; ++i) Card(i);
	for(int i = n - 1; i > focus; --i) Card(i);
	Card(focus);
	const auto Text = [&](irr::gui::CGUITTFont* font, const std::wstring& str, const Rect& r, uint32_t c) {
		font->drawustring(str, r + Pos(1, 2), Color(0xff000000), true, true, &v.field);
		font->drawustring(str, r, Color(c), true, true, &v.field);
	};
	const auto Plate = [&](const Rect& r, uint32_t top, uint32_t bottom, uint32_t edge) {
		driver->draw2DRectangle(r, Color(top), Color(top), Color(bottom), Color(bottom));
		for(int i = 0; i < 2; ++i)
			driver->draw2DRectangleOutline(Rect(r.UpperLeftCorner.X + i, r.UpperLeftCorner.Y + i, r.LowerRightCorner.X - 1 - i, r.LowerRightCorner.Y - 1 - i), Color(edge));
	};
	const auto Number = [&](Pos p, size_t k) {
		const int r = static_cast<int>(13 * v.s);
		const Rect b(p.X - r, p.Y - r, p.X + r, p.Y + r);
		Plate(b, 0xffffdf85, 0xffe0a92e, 0xff3a2506);
		textFont->drawustring(std::to_wstring(k), b, Color(0xff2a1804), true, true, &v.field);
	};
	const auto& sel = dField.selected_cards;
	for(size_t k = 0; k < sel.size(); ++k) {
		const auto it = std::find(spread.cards.begin(), spread.cards.end(), sel[k]);
		if(it != spread.cards.end())
			Number(GetSpreadCard(v, static_cast<int>(it - spread.cards.begin())).badge, k + 1);
	}
	//what to do
	std::wstring kind, what;
	vexui::SplitTitle(spread.text, kind, what);
	const int tw = std::min(v.field.getWidth() - 20, std::max(static_cast<int>(vexTitleFont->getDimensionustring(what).Width), Scale(330)) + Scale(50)), ty = v.field.UpperLeftCorner.Y + Scale(10);
	const Rect bar(static_cast<int>(v.cx) - tw / 2, ty, static_cast<int>(v.cx) + tw / 2, ty + Scale(58));
	Plate(bar, 0xff3a1a70, 0xff160c2c, 0xffe0b95f);
	Text(vexTitleFont, what, Rect(bar.UpperLeftCorner.X, ty + Scale(5), bar.LowerRightCorner.X, ty + Scale(31)), 0xffffffff);
	const bool bad = spread.inside && !spread.cards[focus]->is_selectable && !spread.cards[focus]->is_selected;
	Text(textFont, bad ? L"This card was refused before. It is blocked until the deck is shuffled" : epro::format(L"Picked {} of {}     Deck: {} cards     Mouse wheel: zoom", sel.size(), dField.select_max, n),
		Rect(bar.UpperLeftCorner.X, ty + Scale(31), bar.LowerRightCorner.X, ty + Scale(54)), bad ? 0xffffa08f : 0xffd9c8ff);
	//the tray: my picks in order
	for(size_t i = 0; i < v.slots.size(); ++i) {
		const auto& r = v.slots[i];
		if(i < sel.size()) {
			const bool over = r.isPointInside(spread.mouse);
			const Color tint[4] = { Color(over ? 0xff9a9a9a : 0xffffffff), Color(over ? 0xff9a9a9a : 0xffffffff), Color(over ? 0xff9a9a9a : 0xffffffff), Color(over ? 0xff9a9a9a : 0xffffffff) };
			driver->draw2DImage(cover, r, src, nullptr, tint, true);
			driver->draw2DRectangleOutline(Rect(r.UpperLeftCorner.X - 1, r.UpperLeftCorner.Y - 1, r.LowerRightCorner.X, r.LowerRightCorner.Y), Color(0xffffcf5a));
			if(over)
				Text(textFont, L"Undo", r, 0xffffffff);
			else
				Number(r.getCenter(), i + 1);
		} else {
			driver->draw2DRectangle(Color(0x60201436), r);
			driver->draw2DRectangleOutline(Rect(r.UpperLeftCorner.X, r.UpperLeftCorner.Y, r.LowerRightCorner.X - 1, r.LowerRightCorner.Y - 1), Color(0xff8c78cf));
		}
	}
	if(!v.slots.empty()) {
		const bool ready = sel.size() == dField.select_max, over = v.ok.isPointInside(spread.mouse);
		Plate(v.ok, ready ? (over ? 0xff49b367 : 0xff2f8a4c) : 0xff2c2838, ready ? 0xff1b5a30 : 0xff1c1926, ready ? 0xff9af0b0 : 0xff5a5470);
		Text(textFont, ready ? std::wstring(L"OK") : epro::format(L"Pick {} more", dField.select_max - sel.size()), v.ok, ready ? 0xffffffff : 0xffa39cb8);
	}
}
//the titles of the Vex windows name the card: after your "X" resolved
std::wstring Game::NameCard(std::wstring title) const {
	static constexpr epro::wstringview KEY = L"card resolved";
	const auto pos = title.find(KEY);
	if(pos == std::wstring::npos || chain_name.empty())
		return title;
	auto name = chain_name;
	if(name.size() > 34)
		name = name.substr(0, 32) + L"...";
	return title.replace(pos, 4, L"\"" + name + L"\"");
}

}
