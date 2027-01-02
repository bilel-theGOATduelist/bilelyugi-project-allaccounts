//BILEL&&YUGI (CLAUDE-LEAD, chat 5_Lead): THE BOARD VIEW. One place for everything that depends on the camera.
//
//THE SCREEN IS CUT IN FIXED PARTS (see Tray and FieldRect), like a window looking at the board:
//  +--------+--------------------------------------+
//  | card   | opponent's hand (tray 1) + info boxes |
//  | panel  +--------------------------------------+
//  | (left) |            FIELD (zoom, move)         |
//  |        +--------------------------------------+
//  |        | my hand (tray 0)                      |
//  +--------+--------------------------------------+
//The board is drawn first; the trays and the left part are painted over it, then the hands. So a hand can NEVER cover a zone, at any zoom.
//Everything that lies on the board (turn counter, phase buttons, pyramid icons) gets its place from BoardToScreen, so it follows zoom and moves.
#include <cmath>
#include <algorithm>
#include "game_config.h"
#include <irrlicht.h>
#include "game.h"
#include "materials.h"
#include "image_manager.h"
#include "client_card.h"
#include "data_manager.h"

namespace ygo {

using V3 = irr::core::vector3df;
using Rect = irr::core::recti;
using Color = irr::video::SColor;

constexpr float BOARD_CX = 3.95f;      //middle of the 5 columns (FIELD_X = 4.2 is only the camera axis of the original game)
constexpr float BOARD_HALF = 5.6f;     //the board goes from y -5.6 (opponent) to 5.6 (me)
constexpr float VIEW_MIN = 0.42f;      //closest zoom = this part of the "All" zoom
constexpr float HAND_DEPTH = 7.6f;     //distance camera - hand cards

//---------------------------------------------------------------- camera maths
static V3 CameraOffset(float zoom) {
	return gGameConfig->topdown_view ? V3(0.f, 0.f, FIELD_Z * 1.4f * zoom) : V3(0.f, FIELD_Y * zoom, FIELD_Z * zoom);
}
struct CameraAxes { V3 fwd, right, up; float width, height, shift; };
static CameraAxes Axes(const irr::core::dimension2du& win) {
	CameraAxes a;
	a.fwd = CameraOffset(-1.f); a.fwd.normalize();
	a.right = getUpVector().crossProduct(a.fwd); a.right.normalize();
	a.up = a.fwd.crossProduct(a.right); a.up.normalize();
	a.height = CAMERA_TOP - CAMERA_BOTTOM;
	//same width as the real projection matrix (BuildProjectionMatrix)
	a.width = gGameConfig->keep_aspect_ratio ? a.height * (static_cast<float>(win.Width) / std::max(1u, win.Height)) : (CAMERA_RIGHT - CAMERA_LEFT);
	a.shift = (CAMERA_LEFT + CAMERA_RIGHT) / (CAMERA_LEFT - CAMERA_RIGHT);
	return a;
}
//point of the board -> pixel; (dx, dy) = distance from the point the camera looks at
static irr::core::vector2df Project(float dx, float dy, float zoom, const irr::core::dimension2du& win) {
	const auto a = Axes(win);
	const V3 d = V3(dx, dy, 0.f) - CameraOffset(zoom);
	const float z = std::max(0.05f, d.dotProduct(a.fwd));
	const float xn = 2.f / a.width * d.dotProduct(a.right) / z + a.shift;
	const float yn = 2.f / a.height * d.dotProduct(a.up) / z;
	return { (xn + 1.f) / 2.f * win.Width, (1.f - yn) / 2.f * win.Height };
}
static V3 PixelRay(float px, float py, const irr::core::dimension2du& win) { //length 1 along the view axis
	const auto a = Axes(win);
	const float x = (2.f * px / win.Width - 1.f - a.shift) * a.width / 2.f;
	const float y = (1.f - 2.f * py / win.Height) * a.height / 2.f;
	return a.fwd + a.right * x + a.up * y;
}
//pixel -> board, as a distance from the point the camera looks at
static irr::core::vector2df Unproject(float px, float py, float zoom, const irr::core::dimension2du& win) {
	const V3 pos = CameraOffset(zoom), dir = PixelRay(px, py, win);
	const float t = pos.Z / std::max(0.05f, -dir.Z);
	return { pos.X + dir.X * t, pos.Y + dir.Y * t };
}
V3 getTarget() {
	return { FIELD_X + (mainGame ? mainGame->field_cx : 0.f), mainGame ? mainGame->field_cy : 0.f, 0.f };
}
V3 getPosition() {
	return getTarget() + CameraOffset(mainGame ? mainGame->field_zoom : 1.f);
}
irr::core::vector2df Game::BoardToScreen(float bx, float by) const {
	return Project(bx - FIELD_X - field_cx, by - field_cy, field_zoom, window_size);
}
//---------------------------------------------------------------- parts of the screen
int Game::LeftPart() const { return static_cast<int>(300 * window_size.Width / 1024.f); }
//height of the chat line at the bottom of the window (duels against a player or the computer), 0 without it
int Game::ChatLine() const { return wChat->isVisible() ? ResizeY(27) : 0; }
Rect Game::Tray(int player) const {
	const int w = window_size.Width, h = window_size.Height;
	return player == 0 ? Rect(LeftPart(), h - static_cast<int>(h * 0.168f) - ChatLine() * 2 / 3, w, h) : Rect(LeftPart(), 0, w, static_cast<int>(h * 0.118f));
}
Rect Game::FieldRect() const {
	return { LeftPart(), Tray(1).LowerRightCorner.Y, static_cast<irr::s32>(window_size.Width), Tray(0).UpperLeftCorner.Y };
}
//part of the field where the board is placed: without the column of phase buttons, when that setting is on
static Rect ViewRect() {
	auto r = mainGame->FieldRect();
	if(gGameConfig->alternative_phase_layout)
		r.LowerRightCorner.X -= mainGame->ResizeX(56);
	return r;
}
//---------------------------------------------------------------- the views
static float SolveCy(float zoom, float by, float py, float px, const irr::core::dimension2du& win) { //camera y so that the row "by" is at the pixel row "py"
	return by - Unproject(px, py, zoom, win).Y;
}
void Game::UpdateViewPresets() {
	const auto win = window_size;
	if(win.Width < 100 || win.Height < 100)
		return;
	const uint32_t key = win.Width * 7919u + win.Height * 31u + (gGameConfig->topdown_view ? 3u : 0u) + (gGameConfig->keep_aspect_ratio ? 1u : 0u) + (ChatLine() ? 1000003u : 0u) + (gGameConfig->alternative_phase_layout ? 2000003u : 0u);
	if(key == view_key)
		return;
	view_key = key;
	const auto r = ViewRect();
	const float px = r.getCenter().X, top = r.UpperLeftCorner.Y + 5.f, bottom = r.LowerRightCorner.Y - 5.f;
	const float left = r.UpperLeftCorner.X + 6.f, right = r.LowerRightCorner.X - 6.f;
	const auto CenterX = [&](float zoom) { return BOARD_CX - FIELD_X - Unproject(px, (top + bottom) / 2.f, zoom, win).X; };
	//"All": the smallest distance that shows the whole board, side piles and pyramid icons included
	float lo = 0.3f, hi = 5.f;
	for(int i = 0; i < 40; ++i) {
		const float mid = (lo + hi) * 0.5f, cy = SolveCy(mid, -BOARD_HALF, top, px, win), cx = CenterX(mid);
		bool fits = Project(0.f, BOARD_HALF - cy, mid, win).Y <= bottom;
		for(const auto& row : { V3(-0.9f, 8.8f, 1.3f), V3(0.1f, 8.8f, 3.2f), V3(0.1f, 7.8f, 3.9f) }) { //left end, right end, row
			const float x1 = Project(row.X - FIELD_X - cx, row.Z - cy, mid, win).X, x2 = Project(row.Y - FIELD_X - cx, row.Z - cy, mid, win).X;
			fits = fits && std::min(x1, x2) >= left && std::max(x1, x2) <= right;
		}
		(fits ? hi : lo) = mid;
	}
	view_zoom[0] = hi;
	{ //centred when the width decides the zoom
		const float a = SolveCy(hi, -BOARD_HALF, top, px, win), b = SolveCy(hi, BOARD_HALF, bottom, px, win);
		view_cy[0] = (a + b) / 2.f;
	}
	view_zoom[1] = view_zoom[2] = hi * 0.64f;
	view_cy[1] = SolveCy(view_zoom[1], BOARD_HALF, bottom, px, win);
	view_cy[2] = SolveCy(view_zoom[2], -BOARD_HALF, top, px, win);
	for(int i = 0; i < 3; ++i)
		view_cx[i] = CenterX(view_zoom[i]);
	SetFieldViewPreset(view_idx < 0 ? 0 : view_idx, true);
}
void Game::SetFieldView(float zoom, float cx, float cy) {
	const auto win = window_size;
	const float all = view_zoom[0];
	zoom = std::min(std::max(zoom, all * VIEW_MIN), all);
	//the board cannot leave the screen: the further in, the more it can move
	const auto r = ViewRect();
	const auto EdgeY = [&](float by, float py) { return SolveCy(zoom, by, py, r.getCenter().X, win); };
	const float cy1 = EdgeY(-BOARD_HALF, r.UpperLeftCorner.Y + 5.f), cy2 = EdgeY(BOARD_HALF, r.LowerRightCorner.Y - 5.f);
	const float mid = BOARD_CX - FIELD_X - Unproject(r.getCenter().X, r.getCenter().Y, zoom, win).X;
	const float reach = 4.9f * std::min(1.f, std::max(0.f, (all - zoom) / (all * (1.f - VIEW_MIN)))) ;
	field_zoom_goal = zoom;
	field_cy_goal = std::min(std::max(cy, std::min(cy1, cy2)), std::max(cy1, cy2));
	field_cx_goal = std::min(std::max(cx, mid - reach), mid + reach);
}
void Game::SetFieldViewPreset(int which, bool snap) {
	which = std::min(std::max(which, 0), 2);
	field_zoom_goal = view_zoom[which]; field_cx_goal = view_cx[which]; field_cy_goal = view_cy[which];
	view_idx = which;
	if(snap) {
		field_zoom = field_zoom_goal; field_cx = field_cx_goal; field_cy = field_cy_goal;
	}
}
void Game::ZoomFieldView(float factor, const irr::core::vector2d<irr::s32>* mouse) {
	const auto c = mouse ? *mouse : FieldRect().getCenter();
	const float zoom = std::min(std::max(field_zoom_goal * factor, view_zoom[0] * VIEW_MIN), view_zoom[0]);
	//the point of the board under the mouse stays under the mouse
	const auto before = Unproject(static_cast<float>(c.X), static_cast<float>(c.Y), field_zoom_goal, window_size);
	const auto after = Unproject(static_cast<float>(c.X), static_cast<float>(c.Y), zoom, window_size);
	SetFieldView(zoom, field_cx_goal + before.X - after.X, field_cy_goal + before.Y - after.Y);
	view_idx = (zoom >= view_zoom[0] * 0.999f) ? 0 : -1;
	if(view_idx == 0)
		SetFieldViewPreset(0);
}
void Game::MoveFieldView(const irr::core::vector2d<irr::s32>& from, const irr::core::vector2d<irr::s32>& to) {
	const auto a = Unproject(static_cast<float>(from.X), static_cast<float>(from.Y), field_zoom_goal, window_size);
	const auto b = Unproject(static_cast<float>(to.X), static_cast<float>(to.Y), field_zoom_goal, window_size);
	SetFieldView(field_zoom_goal, field_cx_goal + a.X - b.X, field_cy_goal + a.Y - b.Y);
	field_cx = field_cx_goal; field_cy = field_cy_goal; //follows the hand at once
	view_moved = true;
	if(view_idx > 0)
		view_idx = -1;
}
//once per frame, before anything is drawn; true = the camera moved
bool Game::StepFieldView(uint32_t ms) {
	const bool moving = view_moved || field_zoom != field_zoom_goal || field_cx != field_cx_goal || field_cy != field_cy_goal;
	view_moved = false;
	if(!moving)
		return false;
	const float a = 1.0f - std::exp(-static_cast<float>(std::min<uint32_t>(ms, 100)) / 60.0f);
	const auto step = [a](float& v, float goal) {
		v += (goal - v) * a;
		if(std::abs(goal - v) < 0.002f)
			v = goal;
	};
	step(field_zoom, field_zoom_goal); step(field_cx, field_cx_goal); step(field_cy, field_cy_goal);
	return true;
}
//---------------------------------------------------------------- hands
//place (pixels) and height of a hand card on the screen
void Game::HandSlot(int player, size_t index, size_t count, bool hovered, float& px, float& py, float& height) const {
	auto tray = Tray(player);
	if(player == 0)
		tray.LowerRightCorner.Y -= ChatLine();
	const float th = static_cast<float>(tray.getHeight());
	height = th * (player == 0 ? 0.92f : 0.86f);
	float x1 = tray.UpperLeftCorner.X + th * 0.15f, x2 = tray.LowerRightCorner.X - th * 0.15f;
	if(player == 1) { //between the two info boxes
		x1 = static_cast<float>(ResizeX(456 + 8)); x2 = static_cast<float>(ResizeX(866 - 8));
	}
	const float w = height * 0.7f, gap = w + th * 0.05f;
	const float n = static_cast<float>(count);
	const float step = (count < 2) ? 0.f : std::min(gap, (x2 - x1 - w) / (n - 1.f));
	const float mid = (x1 + x2) / 2.f, i = static_cast<float>(index);
	px = mid + (player == 0 ? 1.f : -1.f) * (i - (n - 1.f) / 2.f) * step;
	py = (tray.UpperLeftCorner.Y + tray.LowerRightCorner.Y) / 2.f;
	if(hovered) { //bigger, growing toward the field
		const float big = height * (player == 0 ? 1.45f : 1.7f);
		py += (player == 0 ? -1.f : 1.f) * (big - height) / 2.f;
		height = big;
	}
}
V3 Game::ScreenToHandPlane(float px, float py) const {
	const V3 pos = getPosition(), dir = PixelRay(px, py, window_size);
	return pos + dir * std::min(HAND_DEPTH, (pos.Z - 0.6f) / std::max(0.05f, -dir.Z));
}
//size of a hand card: exact number of pixels, at any place of its flight
void Game::ScaleHandCard(irr::core::matrix4& m, float height_px) const {
	const auto a = Axes(window_size);
	const float depth = std::max(0.2f, (m.getTranslation() - getPosition()).dotProduct(a.fwd));
	const float s = height_px * a.height * depth / window_size.Height;
	const float sx = s * (window_size.Height / a.height) / (window_size.Width / a.width); //true card proportions
	for(const int i : { 0, 1, 2 }) m[i] *= sx;
	for(const int i : { 4, 5, 6, 8, 9, 10 }) m[i] *= s;
}
//---------------------------------------------------------------- drawing on the board
static irr::video::SMaterial BoardMaterial(irr::video::ITexture* texture, float alpha = 1.f) {
	irr::video::SMaterial m = matManager.mSelField; //never use mSelField itself: its colour changes with the mouse
	m.setTexture(0, texture);
	m.MaterialTypeParam = irr::video::pack_textureBlendFunc(irr::video::EBF_SRC_ALPHA, irr::video::EBF_ONE_MINUS_SRC_ALPHA, irr::video::EMFN_MODULATE_1X, irr::video::EAS_VERTEX_COLOR | irr::video::EAS_TEXTURE);
	m.AmbientColor = 0xffffffff;
	m.DiffuseColor = static_cast<uint32_t>(alpha * 255.f) << 24;
	m.TextureLayer[0].BilinearFilter = false;
	m.TextureLayer[0].TrilinearFilter = true;
	m.TextureLayer[0].AnisotropicFilter = 8;
	m.setFlag(irr::video::EMF_ZWRITE_ENABLE, false); //pictures of the board never hide a card
	return m;
}
static void BoardQuad(irr::video::IVideoDriver* driver, float x1, float y1, float x2, float y2, float z, float u1 = 0.f, float u2 = 1.f) {
	const Color white(0xffffffff);
	const irr::video::S3DVertex q[4] = { { x1, y1, z, 0, 0, 1, white, u1, 0 }, { x2, y1, z, 0, 0, 1, white, u2, 0 }, { x1, y2, z, 0, 0, 1, white, u1, 1 }, { x2, y2, z, 0, 0, 1, white, u2, 1 } };
	driver->drawVertexPrimitiveList(q, 4, matManager.iRectangle, 2);
}
irr::video::ITexture* Game::BoardTexture(BoardPic pic) {
	static const epro::path_char* const NAMES[] = { EPRO_TEXT("zone_monster"), EPRO_TEXT("zone_spell"), EPRO_TEXT("zone_lit"), EPRO_TEXT("turn_medal"), EPRO_TEXT("turn_digits"), EPRO_TEXT("py_zone"),
		EPRO_TEXT("board"), EPRO_TEXT("zone_main0"), EPRO_TEXT("zone_main1"), EPRO_TEXT("zone_st0"), EPRO_TEXT("zone_st1"), EPRO_TEXT("zone_extra"), EPRO_TEXT("zone_deck"), EPRO_TEXT("zone_grave"), EPRO_TEXT("zone_banished"), EPRO_TEXT("zone_field"), EPRO_TEXT("zone_new"), EPRO_TEXT("turn_shine"), EPRO_TEXT("zone_side"), EPRO_TEXT("zone_phase"), EPRO_TEXT("zone_neutral") };
	auto& t = board_pics[pic];
	if(!t.second) {
		t.second = true;
		const bool mips = driver->getTextureCreationFlag(irr::video::ETCF_CREATE_MIP_MAPS);
		driver->setTextureCreationFlag(irr::video::ETCF_CREATE_MIP_MAPS, true);
		t.first = driver->getTexture(epro::format(EPRO_TEXT("./textures/bilelyugi/{}.png"), NAMES[pic]).data());
		driver->setTextureCreationFlag(irr::video::ETCF_CREATE_MIP_MAPS, mips);
	}
	return t.first;
}
void Game::DrawBoardPicture(BoardPic pic, float x1, float y1, float x2, float y2, float alpha) {
	driver->setTransform(irr::video::ETS_WORLD, irr::core::IdentityMatrix);
	driver->setMaterial(BoardMaterial(BoardTexture(pic), alpha));
	BoardQuad(driver, x1, y1, x2, y2, 0.003f);
}
static void ZoneQuad(irr::video::IVideoDriver* driver, const irr::video::S3DVertex* v, float z, float grow = 0.f) {
	const auto& a = v[0].Pos; const auto& b = v[3].Pos;
	BoardQuad(driver, std::min(a.X, b.X) - grow, std::min(a.Y, b.Y) - grow, std::max(a.X, b.X) + grow, std::max(a.Y, b.Y) + grow, z);
}
//THE BOARD: one mat (textures/bilelyugi/board.png) and one family of zone pictures, so that the normal zones, the Vex zones and the piles are one unit.
//Every zone is placed by the vertices of the game, so all the field types work. To change the look, change the pictures.
void Game::DrawBoardMat() {
	driver->setTransform(irr::video::ETS_WORLD, irr::core::IdentityMatrix);
	driver->setMaterial(BoardMaterial(BoardTexture(BP_BOARD)));
	BoardQuad(driver, -1.05f, -5.68f, 8.95f, 5.68f, -0.004f);
}
void Game::DrawBoardZones() {
	driver->setTransform(irr::video::ETS_WORLD, irr::core::IdentityMatrix);
	const auto Use = [&](BoardPic pic) { driver->setMaterial(BoardMaterial(BoardTexture(pic))); };
	const bool three = dInfo.HasFieldFlag(DUEL_3_COLUMNS_FIELD);
	const int c1 = three ? 1 : 0, c2 = three ? 4 : 5;
	for(int p = 0; p < 2; ++p) {
		Use(p ? BP_MAIN1 : BP_MAIN0);
		for(int i = c1; i < c2; ++i) ZoneQuad(driver, matManager.vFieldMzone[p][i], 0.001f);
		Use(p ? BP_ST1 : BP_ST0);
		for(int i = c1; i < c2; ++i) ZoneQuad(driver, matManager.getSzone()[p][i], 0.001f);
		Use(BP_DECK);
		ZoneQuad(driver, matManager.getDeck()[p], 0.001f); ZoneQuad(driver, matManager.getExtra()[p], 0.001f);
		if(dInfo.HasFieldFlag(DUEL_SEPARATE_PZONE)) { ZoneQuad(driver, matManager.getSzone()[p][6], 0.001f); ZoneQuad(driver, matManager.getSzone()[p][7], 0.001f); }
		Use(BP_GRAVE); ZoneQuad(driver, matManager.getGrave()[p], 0.001f);
		Use(BP_BANISHED); ZoneQuad(driver, matManager.getRemove()[p], 0.001f);
		Use(BP_FIELD); ZoneQuad(driver, matManager.getSzone()[p][5], 0.001f);
	}
	if(dInfo.HasFieldFlag(DUEL_EMZONE)) {
		Use(BP_EXTRA_M);
		ZoneQuad(driver, matManager.vFieldMzone[0][5], 0.001f); ZoneQuad(driver, matManager.vFieldMzone[0][6], 0.001f);
	}
}
void Game::VexArrival(int player, int location, int sequence) {
	const int i = location == LOCATION_MZONE ? sequence - 7 : sequence - 8 + 5;
	if(player >= 0 && player < 2 && i >= 0 && i < 10)
		vex_arrival[player][i] = device->getTimer()->getTime();
}
void Game::DrawVexZones() {
	driver->setTransform(irr::video::ETS_WORLD, irr::core::IdentityMatrix);
	const uint32_t now = device->getTimer()->getTime();
	const float pulse = 0.5f + 0.5f * std::sin(now / 250.0f);
	const auto Zone = [&](const irr::video::S3DVertex* v, float z) { ZoneQuad(driver, v, z); };
	const auto VexZone = [](int p, int i) { return i < 5 ? matManager.vFieldMzone[p][7 + i] : matManager.getSzone()[p][8 + i - 5]; };
	for(int kind = 0; kind < 2; ++kind) {
		driver->setMaterial(BoardMaterial(BoardTexture(kind ? BP_ZONE_SPELL : BP_ZONE_MONSTER), field_art ? 0.72f : 1.f));
		for(int p = 0; p < 2; ++p)
			for(int i = 0; i < 5; ++i)
				Zone(VexZone(p, kind * 5 + i), 0.002f);
	}
	//a card that was just Vex-set: a wave of light when it lands, then its zone keeps shining for a while (longer for the opponent's cards)
	for(int p = 0; p < 2; ++p) {
		for(int i = 0; i < 10; ++i) {
			if(!vex_arrival[p][i]) continue;
			const uint32_t age = now - vex_arrival[p][i], life = p ? 14000 : 3000;
			const auto* card = i < 5 ? dField.mzone[p][7 + i] : dField.szone[p][8 + i - 5];
			if(age > life || !card || !dInfo.isInDuel) { vex_arrival[p][i] = 0; continue; }
			if(age < 700) {
				const float k = age / 700.f;
				driver->setMaterial(BoardMaterial(BoardTexture(BP_ZONE_NEW), 1.f - k));
				ZoneQuad(driver, VexZone(p, i), 0.030f, 0.9f * k);
			}
			driver->setMaterial(BoardMaterial(BoardTexture(BP_ZONE_NEW), std::min(1.f, (life - age) / 2000.f) * (0.45f + 0.55f * pulse)));
			ZoneQuad(driver, VexZone(p, i), 0.004f, 0.05f);
		}
	}
	if(dField.vex_pick) { //the free zones the player can click
		driver->setMaterial(BoardMaterial(BoardTexture(BP_ZONE_LIT), 0.55f + 0.45f * pulse));
		for(const auto& o : dField.vex_pick_opts)
			Zone(std::get<1>(o) == LOCATION_MZONE ? matManager.vFieldMzone[0][std::get<2>(o)] : matManager.getSzone()[0][std::get<2>(o)], 0.004f);
	}
	if((dInfo.curMsg == MSG_SELECT_PLACE || dInfo.curMsg == MSG_SELECT_DISFIELD) && dField.selectable_field) { //the normal zones shine the same way
		driver->setMaterial(BoardMaterial(BoardTexture(BP_ZONE_LIT), 0.45f + 0.35f * pulse));
		for(int p = 0; p < 2; ++p) {
			const uint32_t f = (dField.selectable_field & ~dField.selected_field) >> (p * 16);
			for(int i = 0; i < 7; ++i) if(f & (1u << i)) Zone(matManager.vFieldMzone[p][i], 0.004f);
			for(int i = 0; i < 8; ++i) if(f & (0x100u << i)) Zone(matManager.getSzone()[p][i], 0.004f);
		}
	}
	//turn counter: a gold medal lying on the board, between the two Extra Monster Zones (it zooms and moves with the board).
	//A glint of light runs slowly around the ring; when a new turn starts the medal grows for a moment and shines
	if(dInfo.turn > 0) {
		if(turn_shown != dInfo.turn) { turn_shown = dInfo.turn; turn_since = now; }
		const float age = (now - turn_since) / 1000.f, pop = age < 1.2f ? std::sin(age / 1.2f * irr::core::PI) : 0.f;
		const float cy = -0.27f, r = 0.44f * (1.f + 0.35f * pop);
		driver->setMaterial(BoardMaterial(BoardTexture(BP_TURN_MEDAL)));
		BoardQuad(driver, BOARD_CX - r, cy - r, BOARD_CX + r, cy + r, 0.004f);
		const auto digits = std::to_wstring(dInfo.turn);
		const float h = r * 1.02f, w = std::min(h * 0.62f, r * 1.45f / digits.size()), x0 = BOARD_CX - w * digits.size() / 2.f, dy = cy + r * 0.24f;
		driver->setMaterial(BoardMaterial(BoardTexture(BP_TURN_DIGITS)));
		for(size_t i = 0; i < digits.size(); ++i) {
			const float u = (digits[i] - L'0') / 10.f;
			BoardQuad(driver, x0 + w * i, dy - h / 2.f, x0 + w * (i + 1), dy + h / 2.f, 0.006f, u + 0.002f, u + 0.098f);
		}
		const float turn = now / 1000.f * (pop > 0.f ? 3.f : 0.7f), c = std::cos(turn), n = std::sin(turn);
		const auto Corner = [&](float x, float y, float u, float v) { return irr::video::S3DVertex(BOARD_CX + (x * c - y * n) * r, cy + (x * n + y * c) * r, 0.008f, 0, 0, 1, Color(0xffffffff), u, v); };
		const irr::video::S3DVertex q[4] = { Corner(-1, -1, 0, 0), Corner(1, -1, 1, 0), Corner(-1, 1, 0, 1), Corner(1, 1, 1, 1) };
		driver->setMaterial(BoardMaterial(BoardTexture(BP_TURN_SHINE), 0.75f + 0.25f * pulse));
		driver->drawVertexPrimitiveList(q, 4, matManager.iRectangle, 2);
	}
}
//---------------------------------------------------------------- phase buttons: on the middle row of the board
void Game::ResizePhaseButtons() {
	if(gGameConfig->alternative_phase_layout) {
		wPhase->setRelativePosition(Resize(970, 84, 1020, 344));
		return;
	}
	//always the same comfortable size (they grew with the zoom before). On the middle row of the board while it is in view; when the player zooms or moves
	//elsewhere they form one compact bar at the edge of the field, on the side where the middle row went
	const auto field = FieldRect();
	const auto at = [&](float x, float y) { return BoardToScreen(x, y); };
	const bool emz = dInfo.HasFieldFlag(DUEL_3_COLUMNS_FIELD) || dInfo.HasFieldFlag(DUEL_EMZONE);
	const float unit = std::abs(at(BOARD_CX + 0.5f, 0.f).X - at(BOARD_CX - 0.5f, 0.f).X), row = std::abs(at(BOARD_CX, 0.5f).Y - at(BOARD_CX, -0.5f).Y);
	const int w = std::min(std::max(static_cast<int>(unit * (emz ? 1.06f : 0.80f)), ResizeX(40)), ResizeX(78)), h = std::min(std::max(static_cast<int>(row * 0.38f), ResizeY(18)), ResizeY(24));
	wPhase->setRelativePosition(field); //the parent covers the field part (it is invisible and lets the mouse through)
	const auto put = [&](irr::gui::IGUIButton* b, int cx, int cy) {
		const irr::core::vector2di o(cx - w / 2 - field.UpperLeftCorner.X, cy - h / 2 - field.UpperLeftCorner.Y);
		b->setRelativePosition(Rect(o.X, o.Y, o.X + w, o.Y + h));
	};
	struct Slot { std::initializer_list<irr::gui::IGUIButton*> buttons; float x, y; };
	const float mid = 0.42f;
	const Slot three[] = { { { btnDP, btnPP, btnSP, btnShuffle }, 1.72f, 0.f }, { { btnM1, btnBP, btnM2, btnRP }, BOARD_CX, mid }, { { btnEP }, 6.18f, 0.f } };
	const Slot six[] = { { { btnDP, btnShuffle }, 1.55f, mid }, { { btnPP, btnSP }, 2.45f, mid }, { { btnM1 }, 3.35f, mid }, { { btnBP }, 4.25f, mid }, { { btnM2, btnRP }, 5.15f, mid }, { { btnEP }, 6.25f, mid } };
	const Slot* slots = emz ? three : six;
	const int count = emz ? 3 : 6;
	bool in_view = true;
	for(int i = 0; i < count; ++i) {
		const auto c = at(slots[i].x, slots[i].y);
		in_view = in_view && c.X - w / 2 > field.UpperLeftCorner.X + 4 && c.X + w / 2 < field.LowerRightCorner.X - 4 && c.Y - h / 2 > field.UpperLeftCorner.Y + 4 && c.Y + h / 2 < field.LowerRightCorner.Y - 4;
	}
	const int gap = ResizeX(6), bar = w * count + gap * (count - 1);
	const bool top = at(BOARD_CX, 0.f).Y < field.getCenter().Y;
	const int bar_y = top ? field.UpperLeftCorner.Y + h / 2 + ResizeY(6) : field.LowerRightCorner.Y - h / 2 - ResizeY(6);
	for(int i = 0; i < count; ++i) {
		const auto c = at(slots[i].x, slots[i].y);
		for(auto* b : slots[i].buttons)
			in_view ? put(b, static_cast<int>(c.X), static_cast<int>(c.Y)) : put(b, field.getCenter().X - bar / 2 + w / 2 + i * (w + gap), bar_y);
	}
}
//---------------------------------------------------------------- the frame around the field, and the hands
void Game::DrawTrays() {
	const int w = window_size.Width, h = window_size.Height;
	auto* bg = gGameConfig->topdown_view ? imageManager.tBackGround_duel_topdown : imageManager.tBackGround;
	const Rect left(0, 0, LeftPart(), h);
	for(const auto& part : { left, Tray(0), Tray(1) }) { //nothing of the board stays visible under them
		DrawBackImage(bg, false, &part);
	}
	driver->draw2DRectangle(Color(0x50000000), left);
	for(int p = 0; p < 2; ++p) {
		const auto t = Tray(p);
		const Color a(0xe0100d1a), b(0xb01c1730);
		if(p == 0) driver->draw2DRectangle(t, b, b, a, a);
		else driver->draw2DRectangle(t, a, a, b, b);
		const int y = (p == 0) ? t.UpperLeftCorner.Y : t.LowerRightCorner.Y - 2;
		const int cx = t.getCenter().X;
		const Color gold(0xffd9b25a), none(0x00d9b25a);
		driver->draw2DRectangle(Rect(t.UpperLeftCorner.X, y, cx, y + 2), none, gold, none, gold);
		driver->draw2DRectangle(Rect(cx, y, w, y + 2), gold, none, gold, none);
	}
}
void Game::DrawHands() {
	driver->clearBuffers(irr::video::ECBF_DEPTH); //the hands are in front of everything
	for(int p = 1; p >= 0; --p) {
		ClientCard* top = nullptr;
		for(auto* c : dField.hand[p]) {
			if(c->is_hovered) top = c; else DrawCard(c);
		}
		if(top) {
			driver->clearBuffers(irr::video::ECBF_DEPTH);
			DrawCard(top);
		}
	}
}

}
