//BILEL&&YUGI (CLAUDE-LEAD, chat 5_Lead, v14-16): the SIDE DECK in the duel, the places of the Phase card and of the Neutral card, and the search line of the card list.
//Scripts talk to this file with Duel.Hint:
//  HINT_SIDE (234, 0, data)       to everybody: bits 0-3 = 1, bit 4 = player, bits 8-23 = number of cards in his Side Deck. Never a card number.
//  HINT_SIDE_CARD (235, p, data)  to player p only: his own cards. 0 = empty the list, otherwise one card number.
#include <algorithm>
#include <cwctype>
#include "game_config.h"
#include <irrlicht.h>
#include "game.h"
#include "materials.h"
#include "image_manager.h"
#include "client_card.h"
#include "client_field.h"
#include "data_manager.h"
#include "CGUITTFont/CGUITTFont.h"

namespace ygo {

using Rect = irr::core::recti;
using Color = irr::video::SColor;

static void DrawShadowText(irr::gui::CGUITTFont* font, const irr::core::ustring& text, const Rect& r, const Rect& pad, Color color, Color shadow, bool h, bool v) {
	font->drawustring(text, r, shadow, h, v);
	font->drawustring(text, Rect(r.UpperLeftCorner - pad.UpperLeftCorner, r.LowerRightCorner - pad.LowerRightCorner), color, h, v);
}
void Game::SideHint(uint64_t data) {
	if((data & 0xf) == 1)
		side_count[LocalPlayer((data >> 4) & 1)] = (data >> 8) & 0xffff;
}
void Game::SideCardHint(uint64_t data) {
	if(data)
		side_codes.push_back(static_cast<uint32_t>(data));
	else
		side_codes.clear();
}
void Game::ClearSide() {
	side_count[0] = side_count[1] = 0;
	side_codes.clear();
	side_seen = false;
}
//place of the pile: the free place of the margin, under the Field Zone side of each player
Rect Game::SideRect(int p) const {
	const auto* v = matManager.vSideDeck[p];
	const auto a = BoardToScreen(v[0].Pos.X, v[0].Pos.Y), b = BoardToScreen(v[3].Pos.X, v[3].Pos.Y);
	return { static_cast<int>(std::min(a.X, b.X)), static_cast<int>(std::min(a.Y, b.Y)), static_cast<int>(std::max(a.X, b.X)), static_cast<int>(std::max(a.Y, b.Y)) };
}
bool Game::HasMargin() const { return !dInfo.HasFieldFlag(DUEL_SEPARATE_PZONE) && !dInfo.HasFieldFlag(DUEL_3_COLUMNS_FIELD); }
//the pile on the board (3D part)
void Game::DrawSideDecks() {
	if(!dInfo.isInDuel || !HasMargin())
		return;
	for(int p = 0; p < 2; ++p) {
		const auto* v = matManager.vSideDeck[p];
		const float x1 = std::min(v[0].Pos.X, v[3].Pos.X), x2 = std::max(v[0].Pos.X, v[3].Pos.X), y1 = std::min(v[0].Pos.Y, v[3].Pos.Y), y2 = std::max(v[0].Pos.Y, v[3].Pos.Y);
		if(!side_count[p] && !side_seen)
			continue; //a duel without Side Decks shows nothing new
		side_seen = true;
		DrawBoardPicture(BP_SIDE, x1, y1, x2, y2);
		if(side_count[p]) {
			const int layers = std::min(side_count[p], 40);
			auto material = matManager.mCard;
			material.setTexture(0, imageManager.tCover[p]);
			driver->setMaterial(material);
			const float cx = (x1 + x2) / 2.f, cy = (y1 + y2) / 2.f;
			const Color white(0xffffffff);
			for(int i = 0; i < layers; i += 2) {
				const float z = 0.01f + 0.01f * i, w = 0.34f, h = 0.5f, f = p ? -1.f : 1.f;
				const irr::video::S3DVertex q[4] = { { cx - w * f, cy - h * f, z, 0, 0, 1, white, 0, 0 }, { cx + w * f, cy - h * f, z, 0, 0, 1, white, 1, 0 }, { cx - w * f, cy + h * f, z, 0, 0, 1, white, 0, 1 }, { cx + w * f, cy + h * f, z, 0, 0, 1, white, 1, 1 } };
				driver->drawVertexPrimitiveList(q, 4, matManager.iRectangle, 2);
			}
		}
	}
	//the Phase card of each player and the Neutral card: a place appears only when a card is there
	for(int p = 0; p < 2; ++p) {
		for(int seq = 6; seq < 8; ++seq) {
			if(!dField.szone[p][seq])
				continue;
			const auto* v = matManager.getSzone()[p][seq];
			const float g = 0.06f;
			DrawBoardPicture(seq == 6 ? BP_PHASE_CARD : BP_NEUTRAL, std::min(v[0].Pos.X, v[3].Pos.X) - g, std::min(v[0].Pos.Y, v[3].Pos.Y) - g, std::max(v[0].Pos.X, v[3].Pos.X) + g, std::max(v[0].Pos.Y, v[3].Pos.Y) + g);
		}
	}
}
//the numbers and the click zones (2D part)
void Game::DrawSideNumbers() {
	const auto field = FieldRect();
	for(int p = 0; p < 2; ++p) {
		if(!dInfo.isInDuel || is_building || is_siding || !HasMargin() || !side_seen) {
			btnSideZone[p]->setVisible(false);
			continue;
		}
		auto rect = SideRect(p);
		const auto number = rect;
		rect.clipAgainst(field);
		btnSideZone[p]->setRelativePosition(rect);
		btnSideZone[p]->setVisible(rect.getWidth() > 6 && rect.getHeight() > 6);
		if(!btnSideZone[p]->isVisible())
			continue;
		const auto text = std::to_wstring(side_count[p]);
		const irr::core::ustring utext{ epro::wstringview(text) };
		const int y = number.LowerRightCorner.Y - 6;
		DrawShadowText(numFont, utext, Rect(number.UpperLeftCorner.X, y - 12, number.LowerRightCorner.X, y + 12), Resize(0, 1, 0, 1), 0xffffff00, 0xff000000, true, true);
		const irr::core::ustring label{ epro::wstringview(L"SIDE") };
		const int cy = number.getCenter().Y - number.getHeight() / 8;
		DrawShadowText(textFont, label, Rect(number.UpperLeftCorner.X - 10, cy - 10, number.LowerRightCorner.X + 10, cy + 10), Resize(1, 1, 1, 1), 0xffffffff, 0xff000000, true, true);
	}
	//a word under the Phase card and the Neutral card
	if(dInfo.isInDuel && HasMargin()) {
		for(int p = 0; p < 2; ++p) {
			for(int seq = 6; seq < 8; ++seq) {
				if(!dField.szone[p][seq])
					continue;
				const auto* v = matManager.getSzone()[p][seq];
				const auto a = BoardToScreen(v[0].Pos.X, v[0].Pos.Y), b = BoardToScreen(v[3].Pos.X, v[3].Pos.Y);
				const int x = static_cast<int>((a.X + b.X) / 2.f), y = static_cast<int>(std::max(a.Y, b.Y)) - 4;
				if(!field.isPointInside({ x, y }))
					continue;
				const irr::core::ustring label{ epro::wstringview(seq == 7 ? L"NEUTRAL" : L"PHASE") };
				DrawShadowText(textFont, label, Rect(x - 60, y - 10, x + 60, y + 10), Resize(1, 1, 1, 1), 0xffffffff, 0xff000000, true, true);
			}
		}
	}
}
//a click on my pile: the list of my cards. The pile of the opponent shows only its number
void Game::OpenSideList(int p) {
	if(p != 0 || side_codes.empty() || wCardDisplay->isVisible())
		return;
	dField.display_cards.clear();
	side_view.clear();
	for(const auto code : side_codes) {
		side_view.push_back(std::make_shared<ClientCard>());
		auto* c = side_view.back().get();
		c->SetCode(code);
		c->controler = 0;
		c->location = 0;
		c->position = POS_FACEUP;
		dField.display_cards.push_back(c);
	}
	wCardDisplay->setText(epro::format(L"My Side Deck ({})", side_codes.size()).data());
	dField.ShowLocationCard();
}
//---------------------------------------------------------------- the search line of the card list
//more than 7 cards to choose from, all of them known: type a part of the name or of the text, or press Monster / Spell / Trap: the cards that fit come first
bool Game::CanFilterList() const {
	const auto& cards = dField.selectable_cards;
	if(cards.size() < 8 || !wCardSelect->isVisible())
		return false;
	if(dInfo.curMsg != MSG_SELECT_CARD && dInfo.curMsg != MSG_SELECT_UNSELECT_CARD && dInfo.curMsg != MSG_SELECT_IDLECMD && dInfo.curMsg != MSG_SELECT_BATTLECMD && dInfo.curMsg != MSG_WAITING)
		return false;
	return std::all_of(cards.begin(), cards.end(), [](const ClientCard* c) { return c && c->ShownCode(); }); //never on a blind choice
}
void Game::ShowListFilter() {
	const bool show = CanFilterList();
	if(show == ebListSearch->isVisible())
		return;
	ebListSearch->setVisible(show);
	stListSearch->setVisible(show);
	for(auto* b : btnListKind)
		b->setVisible(show);
	if(show) {
		ebListSearch->setText(L"");
		list_kind = 0;
	}
}
void Game::SortList() {
	const auto Lower = [](std::wstring s) { for(auto& c : s) c = static_cast<wchar_t>(std::towlower(c)); return s; };
	const auto word = Lower(ebListSearch->getText());
	auto& cards = dField.selectable_cards;
	const auto Rank = [&](const ClientCard* c) {
		const auto code = c->ShownCode();
		const auto* data = gDataManager->GetCardData(code);
		if(list_kind && (!data || !(data->type & list_kind)))
			return 3;
		if(word.empty())
			return 0;
		if(Lower(std::wstring{ gDataManager->GetName(code) }).find(word) != std::wstring::npos)
			return 0;
		return Lower(std::wstring{ gDataManager->GetText(code) }).find(word) != std::wstring::npos ? 1 : 2;
	};
	std::stable_sort(cards.begin(), cards.end(), [&](const ClientCard* a, const ClientCard* b) { return Rank(a) < Rank(b); });
	for(int i = 0; i < 3; ++i)
		btnListKind[i]->setPressed(list_kind == (1u << i));
	scrCardList->setPos(0);
	irr::SEvent e{}; //the list draws itself again, as if the bar had moved
	e.EventType = irr::EET_GUI_EVENT;
	e.GUIEvent.EventType = irr::gui::EGET_SCROLL_BAR_CHANGED;
	e.GUIEvent.Caller = scrCardList;
	e.GUIEvent.Element = nullptr;
	dField.OnEvent(e);
}
bool Game::SideButtonClick(irr::gui::IGUIElement* caller) {
	for(int p = 0; p < 2; ++p) {
		if(caller == btnSideZone[p]) {
			OpenSideList(p);
			return true;
		}
	}
	for(int i = 0; i < 3; ++i) {
		if(caller == btnListKind[i]) {
			list_kind = (list_kind == (1u << i)) ? 0 : (1u << i);
			SortList();
			return true;
		}
	}
	return false;
}

}
