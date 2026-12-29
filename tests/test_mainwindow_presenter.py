from unittest.mock import MagicMock

from gameObjects.campaign import Campaign
from gameObjects.faction import Faction
from gameObjects.gameObjectRepository import GameObjectRepository
from gameObjects.planet import Planet
from ui.mainwindow_presenter import MainWindowPresenter


def _repository(campaign_names) -> GameObjectRepository:
    repository = GameObjectRepository()
    repository.addFaction(Faction("Neutral"))
    planet = Planet("Kessel")
    repository.addPlanet(planet)
    for name in campaign_names:
        campaign = Campaign(name)
        campaign.setName = name
        campaign.planets = {planet}
        repository.addCampaign(campaign)
    return repository


def _presenter(repository) -> MainWindowPresenter:
    window = MagicMock()
    window.getSelectedPlanetName.return_value = ""
    config = MagicMock()
    config.submods = []
    config.dataFolders = ["Old/Data"]
    config.autoPlanetConnectionDistance = 0
    return MainWindowPresenter(window, repository, config)


def test_switching_to_mod_with_fewer_campaigns_resets_selection() -> None:
    presenter = _presenter(_repository(["A", "B", "C"]))
    presenter.onCampaignSelected(2)

    creator = MagicMock()
    creator.constructRepository.return_value = _repository(["Only"])
    presenter._MainWindowPresenter__repositoryCreator = creator

    presenter.onDataFolderChanged("NewMod")

    assert presenter.getSelectedCampaign().setName == "Only"


def test_preview_planet_does_not_add_planet_to_campaign():
    repository = _repository(["A"])
    presenter = _presenter(repository)
    campaign = presenter.getSelectedCampaign()
    selected_before = set(campaign.planets)

    presenter._MainWindowPresenter__plot.previewPlanet.return_value = True
    assert presenter.previewPlanetAt(0) is True

    presenter._MainWindowPresenter__plot.previewPlanet.assert_called_once_with("Kessel")
    assert campaign.planets == selected_before
