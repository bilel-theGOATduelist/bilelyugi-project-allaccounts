#ifndef BILELYUGI_UI_H
#define BILELYUGI_UI_H
//BILEL&&YUGI (CLAUDE-LEAD, chat 5_Lead): coloured duel windows. Two decorations that never take the mouse:
// WindowPanel = first child of a window: coloured title bar (line 1: the KIND of window, lines 2-3: what just happened), body and border
// ButtonFace  = child of a button: colour and symbol by its meaning (when the first character of its text is one of our symbols U+E900..)
#include <cstdint>
#include <functional>
#include <string>
#include <vector>
#include <IGUIElement.h>
#include <IGUIButton.h>
#include <IGUIEnvironment.h>
#include <IGUIFont.h>
#include <IVideoDriver.h>
#include <SColor.h>
#include <rect.h>

namespace vexui {

enum Theme : int { THEME_PLAIN = 0, THEME_CARD, THEME_EFFECT, THEME_VEX, THEME_LASTCALL, THEME_VEXSTEP, THEME_PYRAMID };

struct Fonts {
	irr::gui::IGUIFont* small_font{ nullptr };
	irr::gui::IGUIFont* big_font{ nullptr };
};

//splits a text in lines that fit in a width
std::vector<std::wstring> WrapText(irr::gui::IGUIFont* font, const std::wstring& text, irr::s32 width);
//"Vex window: opponent drew" -> theme, "VEX WINDOW", "Opponent drew"
int ThemeOfTitle(const std::wstring& title);
void SplitTitle(const std::wstring& title, std::wstring& kind, std::wstring& what);

//"" for one card, " (2)" for exactly 2, " (1 to 3)"
std::wstring HowMany(irr::s64 min, irr::s64 max);

class WindowPanel final : public irr::gui::IGUIElement {
public:
	//tall = the window reserved a high title bar (lines 2-3) and the body is painted too; otherwise only the usual title bar and the border
	WindowPanel(irr::gui::IGUIEnvironment* env, irr::gui::IGUIElement* window, const Fonts& fonts, irr::s32 title_height, bool tall);
	void Set(int theme, const std::wstring& kind, const std::wstring& what); //manual title, until Reset
	void SetDefault(const std::wstring& title) { default_title = title; } //title outside of the duel questions
	void Reset() { manual = false; }
	int Lines(const std::wstring& text) const; //number of title lines a text needs
	bool isPointInside(const irr::core::vector2d<irr::s32>&) const override { return false; }
	void draw() override;
private:
	Fonts fonts;
	irr::s32 title_height;
	bool tall;
	bool manual{ false };
	int theme{ THEME_PLAIN };
	std::wstring kind, what, default_title;
};

//button of a phase: full name when it fits, gold border = you can click, gold text = the current phase
class PhaseFace final : public irr::gui::IGUIElement {
public:
	PhaseFace(irr::gui::IGUIEnvironment* env, irr::gui::IGUIButton* button, irr::gui::IGUIFont* font, const wchar_t* full, uint32_t color);
	bool isPointInside(const irr::core::vector2d<irr::s32>&) const override { return false; }
	void draw() override;
	static irr::gui::IGUIElement* current; //the button of the current phase
	static bool can_click; //the player is choosing his next action
private:
	irr::gui::IGUIFont* font;
	std::wstring full, brief;
	uint32_t color;
};

class ButtonFace final : public irr::gui::IGUIElement {
public:
	ButtonFace(irr::gui::IGUIEnvironment* env, irr::gui::IGUIButton* button, const Fonts& fonts, wchar_t icon = 0); //icon = symbol of a button whose text has none
	bool isPointInside(const irr::core::vector2d<irr::s32>&) const override { return false; }
	void draw() override;
	static std::function<bool(wchar_t, const irr::core::rect<irr::s32>&, const irr::core::rect<irr::s32>&)> draw_icon; //symbol, place, clip; false = no picture
	static irr::core::vector2d<irr::s32> mouse; //updated by the game at every mouse move
private:
	Fonts fonts;
	wchar_t default_icon;
};

}

#endif
