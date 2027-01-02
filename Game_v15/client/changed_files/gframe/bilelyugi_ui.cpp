//BILEL&&YUGI (CLAUDE-LEAD, chat 5_Lead): coloured duel windows, see bilelyugi_ui.h
#include "bilelyugi_ui.h"
#include <cwctype>
#include <iterator>
#include <cmath>
#include <IGUISkin.h>

namespace vexui {

using irr::s32;
using irr::u32;
using irr::video::SColor;
using Rect = irr::core::rect<s32>;
irr::core::vector2d<s32> ButtonFace::mouse{ -1, -1 };
std::function<bool(wchar_t, const Rect&, const Rect&)> ButtonFace::draw_icon;

namespace {
//COLOUR RULES (keep them). The TITLE BAR tells the MOMENT: blue = cards and effects, VIOLET = VEX (no button is violet), bronze = last call, red = attack (Vex step), green-blue = Pyramid.
//The BUTTONS tell the ACTION: red = attack, blue = block, gold = manifest / Leader, orange = change position, teal = swap, green = Vex-set / yes, sand = Pyramid, grey = pass / back, dark red = no / off.
struct Palette { u32 bar1, bar2, border, body1, body2; }; //the BODY has the colour too: the kind of window is clear at the first look
constexpr Palette PALETTES[] = {
	{ 0xff2b313d, 0xff3a4252, 0xff6b7688, 0xf81b1f28, 0xf8111319 }, //plain
	{ 0xff0f5f96, 0xff2f9bdc, 0xff8fd0ff, 0xf8142c40, 0xf80c1825 }, //card window: light blue
	{ 0xff0f5f96, 0xff2f9bdc, 0xff8fd0ff, 0xf8142c40, 0xf80c1825 }, //card effect question
	{ 0xff6a0f86, 0xffb02fc4, 0xfff0b0ff, 0xf83a0f52, 0xf81a0628 }, //Vex window: strong purple, with the Vex symbol
	{ 0xff7a4a08, 0xffc78a24, 0xffffd077, 0xf83a0f52, 0xf81a0628 }, //last call of the Vex window: gold title on the purple body
	{ 0xff6b1626, 0xffb52f46, 0xffff9aa8, 0xf83d1020, 0xf81c070f }, //Vex step
	{ 0xff114a44, 0xff23877a, 0xff7fd6c6, 0xf8102f2d, 0xf8091817 }, //Pyramid Phase
};
//by symbol, U+E900 first
constexpr u32 ACTIONS[] = { 0xffa87a12, 0xff2563a8, 0xffb4601c, 0xff14807a, 0xffab2f33, 0xff2f8444, 0xffa87a12, 0xff4a5568, 0xff4a5568, 0xff2f8444, 0xff6e2f2c, 0xff9a7434, 0xff2f8444, 0xff4a5568, 0xffa23a6a };
constexpr u32 FACE1 = 0xff343a47, FACE2 = 0xff242933, EDGE = 0xff4d5667, GOLD = 0xffe0b95f;
SColor Mix(SColor c, u32 with, float d) { return c.getInterpolated(SColor(with), 1.0f - d); }
//our own symbols are the characters U+E900 to U+E91F (font fonts/bilelyugi-symbols.ttf, pictures textures/bilelyugi/icon_*.png)
bool IsSymbol(wchar_t c) { return c >= 0xE900 && c < 0xE920; }
void Fill(irr::video::IVideoDriver* driver, const Rect& r, SColor left, SColor right, const Rect& clip) {
	driver->draw2DRectangle(r, left, right, left, right, &clip);
}
void FillV(irr::video::IVideoDriver* driver, const Rect& r, SColor top, SColor bottom, const Rect& clip) {
	driver->draw2DRectangle(r, top, top, bottom, bottom, &clip);
}
void Frame(irr::video::IVideoDriver* driver, const Rect& r, SColor c, s32 w, const Rect& clip) {
	const auto& a = r.UpperLeftCorner;
	const auto& b = r.LowerRightCorner;
	driver->draw2DRectangle(c, Rect(a.X, a.Y, b.X, a.Y + w), &clip);
	driver->draw2DRectangle(c, Rect(a.X, b.Y - w, b.X, b.Y), &clip);
	driver->draw2DRectangle(c, Rect(a.X, a.Y, a.X + w, b.Y), &clip);
	driver->draw2DRectangle(c, Rect(b.X - w, a.Y, b.X, b.Y), &clip);
}
void ShadowText(irr::gui::IGUIFont* font, const std::wstring& text, const Rect& r, SColor c, bool hc, bool vc, const Rect& clip) {
	font->draw(text.data(), r + irr::core::vector2d<s32>(1, 1), SColor(0xb0000000), hc, vc, &clip);
	font->draw(text.data(), r, c, hc, vc, &clip);
}
bool StartsWith(const std::wstring& s, const wchar_t* p) { return s.rfind(p, 0) == 0; }
}

std::vector<std::wstring> WrapText(irr::gui::IGUIFont* font, const std::wstring& text, s32 width) {
	std::vector<std::wstring> lines;
	std::wstring line, word;
	auto push_word = [&]() {
		if(word.empty())
			return;
		auto with = line.empty() ? word : line + L" " + word;
		if(!line.empty() && static_cast<s32>(font->getDimension(with.data()).Width) > width) {
			lines.push_back(line);
			line = word;
		} else
			line = with;
		word.clear();
	};
	for(const auto c : text) {
		if(c == L' ')
			push_word();
		else if(c == L'\n' || c == L'\r') {
			push_word();
			if(!line.empty())
				lines.push_back(line);
			line.clear();
		} else
			word += c;
	}
	push_word();
	if(!line.empty())
		lines.push_back(line);
	return lines;
}
int ThemeOfTitle(const std::wstring& t) {
	if(StartsWith(t, L"Last call"))
		return THEME_LASTCALL;
	if(StartsWith(t, L"Pyramid"))
		return THEME_PYRAMID;
	if(StartsWith(t, L"Vex step"))
		return THEME_VEXSTEP;
	if(StartsWith(t, L"Vex") || StartsWith(t, L"Your opponent plays a Vex-Play") || StartsWith(t, L"Manifest") || StartsWith(t, L"Change Position") || StartsWith(t, L"Swap Zones"))
		return THEME_VEX;
	return THEME_PLAIN;
}
std::wstring HowMany(irr::s64 min, irr::s64 max) {
	if(min == max)
		return max == 1 ? std::wstring{} : L" (" + std::to_wstring(max) + L")";
	return L" (" + std::to_wstring(min) + L" to " + std::to_wstring(max) + L")";
}
void SplitTitle(const std::wstring& title, std::wstring& kind, std::wstring& what) {
	const auto pos = title.find(L": ");
	kind = title.substr(0, pos);
	what = (pos == std::wstring::npos) ? L"" : title.substr(pos + 2);
	for(auto& c : kind)
		c = static_cast<wchar_t>(std::towupper(c));
	if(!what.empty())
		what[0] = static_cast<wchar_t>(std::towupper(what[0]));
}

WindowPanel::WindowPanel(irr::gui::IGUIEnvironment* env, irr::gui::IGUIElement* window, const Fonts& f, s32 height, bool _tall) :
	IGUIElement(irr::gui::EGUIET_ELEMENT, env, window, -1, Rect(0, 0, 1, 1)), fonts(f), title_height(height), tall(_tall) {
	setNotClipped(true);
	window->sendToBack(this);
	drop();
}
void WindowPanel::Set(int _theme, const std::wstring& _kind, const std::wstring& _what) {
	theme = _theme;
	kind = _kind;
	what = _what;
	manual = true;
}
int WindowPanel::Lines(const std::wstring& text) const {
	return static_cast<int>(WrapText(fonts.small_font, text, Parent->getAbsolutePosition().getWidth() - 20).size());
}
void WindowPanel::draw() {
	if(!IsVisible || !Parent)
		return;
	if(!manual) {
		const std::wstring title = default_title.empty() ? std::wstring(Parent->getText()) : default_title;
		theme = ThemeOfTitle(title);
		if(theme == THEME_PLAIN && !tall)
			theme = THEME_CARD;
		SplitTitle(title, kind, what);
		if(!tall)
			kind = title;
	}
	auto* driver = Environment->getVideoDriver();
	const auto& p = PALETTES[theme];
	const Rect win = Parent->getAbsolutePosition();
	const Rect clip = win;
	Rect bar = win;
	bar.LowerRightCorner.Y = std::min(win.LowerRightCorner.Y, win.UpperLeftCorner.Y + title_height);
	if(tall)
		FillV(driver, Rect(win.UpperLeftCorner.X, bar.LowerRightCorner.Y, win.LowerRightCorner.X, win.LowerRightCorner.Y), SColor(p.body1), SColor(p.body2), clip);
	Fill(driver, bar, SColor(p.bar1), SColor(p.bar2), clip);
	Rect shine = bar;
	shine.LowerRightCorner.Y = bar.UpperLeftCorner.Y + bar.getHeight() / 2;
	FillV(driver, shine, SColor(0x18ffffff), SColor(0x04ffffff), clip);
	const bool vex = theme == THEME_VEX || theme == THEME_LASTCALL || theme == THEME_VEXSTEP;
	Frame(driver, win, SColor(p.border), vex ? 3 : 2, clip);
	driver->draw2DRectangle(SColor(p.border), Rect(bar.UpperLeftCorner.X, bar.LowerRightCorner.Y - 1, bar.LowerRightCorner.X, bar.LowerRightCorner.Y), &clip);
	if(win.getHeight() < title_height) //the window is still opening
		return;
	if(vex && tall && ButtonFace::draw_icon) { //both corners of the title carry the Vex symbol: it is not a card window
		const s32 size = std::min(bar.getHeight() - 14, 34), y0 = bar.getCenter().Y - size / 2;
		ButtonFace::draw_icon(0xE905, Rect(bar.UpperLeftCorner.X + 9, y0, bar.UpperLeftCorner.X + 9 + size, y0 + size), clip);
		ButtonFace::draw_icon(0xE905, Rect(bar.LowerRightCorner.X - 9 - size, y0, bar.LowerRightCorner.X - 9, y0 + size), clip);
	}
	const s32 pad = 10;
	Rect text = bar;
	text.UpperLeftCorner.X += pad;
	text.LowerRightCorner.X -= pad;
	if(!tall || what.empty()) {
		ShadowText(tall ? fonts.big_font : fonts.small_font, kind, text, SColor(0xffffffff), tall, true, clip);
		return;
	}
	const auto lines = WrapText(fonts.small_font, what, text.getWidth());
	const s32 big = static_cast<s32>(fonts.big_font->getDimension(L"Ag").Height);
	const s32 small = static_cast<s32>(fonts.small_font->getDimension(L"Ag").Height);
	s32 y = bar.UpperLeftCorner.Y + (bar.getHeight() - big - small * static_cast<s32>(lines.size())) / 2;
	ShadowText(fonts.big_font, kind, Rect(text.UpperLeftCorner.X, y, text.LowerRightCorner.X, y + big), SColor(0xffffffff), true, true, clip);
	y += big;
	for(const auto& l : lines) {
		ShadowText(fonts.small_font, l, Rect(text.UpperLeftCorner.X, y, text.LowerRightCorner.X, y + small), SColor(0xffe6dcc0), true, true, clip);
		y += small;
	}
}

ButtonFace::ButtonFace(irr::gui::IGUIEnvironment* env, irr::gui::IGUIButton* button, const Fonts& f, wchar_t icon) :
	IGUIElement(irr::gui::EGUIET_ELEMENT, env, button, -1, Rect(0, 0, 1, 1)), fonts(f), default_icon(icon) {
	setNotClipped(true);
	drop();
}
void ButtonFace::draw() {
	if(!IsVisible || !Parent)
		return;
	std::wstring label = Parent->getText();
	wchar_t icon = default_icon;
	if(!label.empty() && IsSymbol(label[0])) {
		icon = label[0];
		label.erase(0, 1);
		while(!label.empty() && label[0] == L' ')
			label.erase(0, 1);
	}
	auto* driver = Environment->getVideoDriver();
	const Rect r = Parent->getAbsolutePosition();
	const Rect clip = Parent->getAbsoluteClippingRect();
	const bool hover = r.isPointInside(mouse) && Parent->isEnabled();
	const bool pressed = static_cast<irr::gui::IGUIButton*>(Parent)->isPressed();
	const float d = (hover ? 0.12f : 0.f) - (pressed ? 0.2f : 0.f);
	const u32 to = d < 0 ? 0xff000000 : 0xffffffff;
	const size_t action = static_cast<size_t>(icon - 0xE900);
	const bool coloured = icon && action < std::size(ACTIONS);
	const SColor top = coloured ? Mix(SColor(ACTIONS[action]), 0xffffffff, 0.06f) : SColor(FACE1), bottom = coloured ? Mix(SColor(ACTIONS[action]), 0xff000000, 0.38f) : SColor(FACE2);
	FillV(driver, r, Mix(top, to, std::abs(d)), Mix(bottom, to, std::abs(d)), clip);
	Frame(driver, r, hover ? SColor(0xffffe7a3) : coloured ? Mix(SColor(ACTIONS[action]), 0xffffffff, 0.3f) : SColor(EDGE), hover ? 2 : 1, clip);
	Rect text = r;
	if(icon) {
		Rect chip = r;
		chip.LowerRightCorner.X = chip.UpperLeftCorner.X + r.getHeight() * 5 / 4;
		driver->draw2DRectangle(SColor(0x48000000), chip, &clip);
		const s32 size = r.getHeight() - 6;
		const auto c = chip.getCenter();
		const Rect dest(c.X - size / 2, c.Y - size / 2, c.X - size / 2 + size, c.Y - size / 2 + size);
		if(!draw_icon || !draw_icon(icon, dest, clip))
			ShadowText(fonts.big_font, std::wstring(1, icon), chip, SColor(GOLD), true, true, clip);
		text.UpperLeftCorner.X = chip.LowerRightCorner.X + 8;
	}
	ShadowText(fonts.small_font, label, text, SColor(hover ? 0xffffffff : 0xffe4e7ec), !icon || r.getWidth() < 160, true, clip);
}

}
