#include "windbot_panel.h"
#include <string>
#include <string_view>
#include <IGUIComboBox.h>
#include <IGUIStaticText.h>
#include <IGUICheckBox.h>
#include "config.h"
#include "data_manager.h"
#include "fmt.h"

namespace ygo {

std::wstring WindBotPanel::absolute_deck_path{};

int WindBotPanel::CurrentIndex() {
	int selected = cbBotDeck->getSelected();
	return selected >= 0 ? cbBotDeck->getItemData(selected) : selected;
}

int WindBotPanel::CurrentEngine() {
	int selected = cbBotEngine->getSelected();
	return selected >= 0 ? cbBotEngine->getItemData(selected) : selected;
}

void WindBotPanel::Refresh(int filterMasterRule, int lastIndex) {
	int oldIndex = CurrentIndex();
	int lastBot = oldIndex >= 0 ? oldIndex : lastIndex;
	cbBotDeck->clear();
	cbBotEngine->clear();
	genericEngineIdx = -1;
	int i = 0;
	for (const auto& bot : bots) {
		if(genericEngine == &bot)
			continue;
		if (filterMasterRule == 0 || bot.masterRules.find(filterMasterRule) != bot.masterRules.end()) {
			int newIndex = cbBotDeck->addItem(bot.name.data(), i);
			cbBotEngine->addItem(bot.name.data(), i);
			if(i == lastBot) {
				cbBotDeck->setSelected(newIndex);
				cbBotEngine->setSelected(newIndex);
			}
		}
		++i;
	}
	if(genericEngine) {
		genericEngineIdx = cbBotEngine->addItem(genericEngine->name.data(), i);
	}
	for(auto& file : Utils::FindFiles(EPRO_TEXT("./deck/"), { EPRO_TEXT("ydk") })) {
		file.erase(file.size() - 4);
		const auto name = Utils::ToUnicodeIfNeeded(file);
		const auto item = cbBotDeck->addItem(name.data(), i);
		//Bilel&&Yugi: the training partner (a deck of ours, played by the engine that can play any deck) is proposed first
		if(oldIndex < 0 && genericEngineIdx != -1 && name.find(L"AI-Partner") != std::wstring::npos) {
			cbBotDeck->setSelected(item);
			cbBotEngine->setSelected(genericEngineIdx);
		}
		i++;
	}
	UpdateDescription();
}

void WindBotPanel::UpdateDescription() {
	int index = CurrentIndex();
	if (index < 0) {
		deckProperties->setText(L"");
		return;
	}
	if (index >= (int)(bots.size() - (genericEngine != nullptr)) || index != CurrentEngine()) {
		const auto* item = cbBotDeck->getItem(cbBotDeck->getSelected());
		deckProperties->setText(item && std::wstring_view{ item }.find(L"AI-Partner") != std::wstring_view::npos ? L"Calm training partner: it plays our cards with all our rules" : L"???");
		return;
	}
	auto& bot = bots[index];
	std::wstring params = [&bot] {
		if(bot.difficulty != 0)
			return epro::format(gDataManager->GetSysString(2055), bot.difficulty);
		return std::wstring{ gDataManager->GetSysString(2056) };
	}();
	params.push_back(L'\n');
	if (bot.masterRules.size()) {
		std::wstring mr;
		for (auto rule : bot.masterRules) {
			if (mr.size())
				mr.push_back(L',');
			mr.append(epro::to_wstring(rule));
		}
		params.append(epro::format(gDataManager->GetSysString(2057), mr)).push_back(L'\n');
	}
	deckProperties->setText(params.data());
}

void WindBotPanel::UpdateEngine() {
	int index = CurrentIndex();
	if(index >= (int)bots.size()) {
		if(genericEngineIdx != -1)
			cbBotEngine->setSelected(genericEngineIdx);
		else
			cbBotEngine->setSelected(0);
	} else {
		cbBotEngine->setSelected(cbBotDeck->getSelected());
	}
	UpdateDescription();
}

bool WindBotPanel::LaunchSelected(int port, epro::wstringview pass) {
	int index = CurrentIndex();
	int engine = CurrentEngine();
	if (index < 0 || engine < 0) return false;
	const wchar_t* overridedeck = nullptr;
	std::wstring tmpdeck{};
	const auto maxsize = (int)(bots.size() - (genericEngine != nullptr));
	if(engine != index || index >= maxsize) {
		if(index >= maxsize) {
			tmpdeck = epro::format(L"{}/{}.ydk", absolute_deck_path, cbBotDeck->getItem(cbBotDeck->getSelected()));
			overridedeck = tmpdeck.data();
		} else {
			overridedeck = bots[index].deckfile.data();
		}
	}
	// 1 = scissors, 2 = rock, 3 = paper
	auto res = bots[engine].Launch(port, pass, !chkMute->isChecked(), chkThrowRock->isChecked() * 2, overridedeck);
#if EDOPRO_LINUX || EDOPRO_MACOS
	if(res > 0)
		windbotsPids.push_back(res);
#endif
	return res;
}

std::wstring WindBotPanel::GetParameters(int port, epro::wstringview pass) {
	int index = CurrentIndex();
	int engine = CurrentEngine();
	if(index < 0 || engine < 0) return {};
	const wchar_t* overridedeck = nullptr;
	std::wstring tmpdeck{};
	const auto maxsize = (int)(bots.size() - (genericEngine != nullptr));
	if(engine != index || index >= maxsize) {
		if(index >= maxsize) {
			tmpdeck = epro::format(L"{}/{}.ydk", absolute_deck_path, cbBotDeck->getItem(cbBotDeck->getSelected()));
			overridedeck = tmpdeck.data();
		} else {
			overridedeck = bots[index].deckfile.data();
		}
	}
	// 1 = scissors, 2 = rock, 3 = paper
	return bots[engine].GetLaunchParameters(port, pass, !chkMute->isChecked(), chkThrowRock->isChecked() * 2, overridedeck);
}

}
