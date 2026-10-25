from pathlib import Path

import lxml.etree as et
import pandas as pd

from RepositoryCreator import RepositoryCreator
from gameObjects.campaign import Campaign
from gameObjects.planet import CORE_ART_MODEL_NAME, Planet


FIXTURE_DIR = Path(__file__).parent / "fixtures" / "starting_forces"
SPREADSHEET_URL = "spreadsheet/edit?usp=sharing"


def test_add_trade_routes_skips_malformed_entries() -> None:
    creator = RepositoryCreator()
    creator.repository.addPlanet(Planet("Alderaan"))
    creator.repository.addPlanet(Planet("Kuat"))

    trade_route_root = et.fromstring(
        """<?xml version='1.0'?>
<TradeRoutes>
    <TradeRoute Name='CorellianRun'>
        <Point_A>Alderaan</Point_A>
        <Point_B>Kuat</Point_B>
    </TradeRoute>
    <TradeRoute Name='BrokenRoute'>
        <Point_A>Alderaan</Point_A>
        <Point_B>UnknownPlanet</Point_B>
    </TradeRoute>
</TradeRoutes>
"""
    )

    creator.addTradeRoutesFromXML([trade_route_root])

    route_names = {route.name for route in creator.repository.tradeRoutes}
    assert route_names == {"CorellianRun"}

    loaded_route = next(iter(creator.repository.tradeRoutes))
    assert loaded_route.start.name == "Alderaan"
    assert loaded_route.end.name == "Kuat"


def test_planet_loading_reports_tqdm_style_progress() -> None:
    creator = RepositoryCreator()
    updates = []
    creator.setProgressCallback(lambda description, current, total: updates.append(
        (description, current, total)
    ))
    planet_root = et.fromstring(
        """<GameObjects>
            <Planet Name='Alderaan'>
                <Galactic_Position>1, 2, 0</Galactic_Position>
            </Planet>
        </GameObjects>"""
    )

    creator.addPlanetsFromXML([planet_root])

    assert updates == [("Loading planets", 0, 1), ("Loading planets", 1, 1)]


def test_campaign_loading_reports_tqdm_style_progress() -> None:
    creator = RepositoryCreator()
    updates = []
    creator.setProgressCallback(lambda description, current, total: updates.append(
        (description, current, total)
    ))
    campaign_root = et.fromstring(
        """<Campaign Name='TestCampaign'>
            <Campaign_Set>TestSet</Campaign_Set>
            <Starting_Active_Player> </Starting_Active_Player>
            <Locations> </Locations>
            <Sort_Order>0</Sort_Order>
            <Text_ID>TEST</Text_ID>
            <Description_Text>Test</Description_Text>
            <Era_Start>1</Era_Start>
            <Use_Default_Forces>False</Use_Default_Forces>
            <Rebel_Story_Name> </Rebel_Story_Name>
            <Empire_Story_Name> </Empire_Story_Name>
            <Underworld_Story_Name> </Underworld_Story_Name>
            <Story_Name> </Story_Name>
            <Is_Listed>True</Is_Listed>
            <Trade_Routes> </Trade_Routes>
        </Campaign>"""
    )

    creator.addCampaignsFromXML([("Campaign.xml", "TestCampaign", campaign_root)])

    assert updates == [
        ("Loading Galactic Conquests", 0, 1),
        ("Loading Galactic Conquests", 1, 1),
    ]


def test_dummy_planets_are_loaded_but_hidden_from_map(tmp_path) -> None:
    creator = RepositoryCreator()
    root = et.fromstring(
        """<GameObjects>
            <Planet Name='Visible'><Galactic_Position>1, 2, 0</Galactic_Position></Planet>
        </GameObjects>"""
    )
    dummy_root = et.fromstring(
        """<GameObjects>
            <Planet Name='Dummy'><Galactic_Position>3, 4, 0</Galactic_Position></Planet>
        </GameObjects>"""
    )

    creator.addPlanetsFromXML([root])
    creator.addPlanetsFromXML([dummy_root], mapVisible=False)

    planets = {planet.name: planet for planet in creator.repository.planets}
    assert planets["Visible"].mapVisible is True
    assert planets["Dummy"].mapVisible is False


def test_core_art_model_is_hidden_from_map() -> None:
    creator = RepositoryCreator()
    root = et.fromstring(
        f"""<GameObjects>
            <Planet Name='{CORE_ART_MODEL_NAME}'>
                <Galactic_Position>3, 4, 0</Galactic_Position>
            </Planet>
        </GameObjects>"""
    )

    creator.addPlanetsFromXML([root])

    planet = next(iter(creator.repository.planets))
    assert planet.name == CORE_ART_MODEL_NAME
    assert planet.mapVisible is False


def test_missing_dummy_planet_file_logs_warning(tmp_path, caplog) -> None:
    creator = RepositoryCreator()

    with caplog.at_level("WARNING"):
        creator._RepositoryCreator__xml.findPlanetFileByName(
            "Planets_Dummy.xml", [str(tmp_path)]
        )

    assert "Planets_Dummy.xml not found" in caplog.text


def _use_sheet_fixture(monkeypatch, name: str) -> list[str]:
    read_csv = pd.read_csv
    requested_urls = []

    def read_sheet(url, **kwargs):
        requested_urls.append(url)
        return read_csv(FIXTURE_DIR / name, **kwargs)

    monkeypatch.setattr("RepositoryCreator.pd.read_csv", read_sheet)
    return requested_urls


def test_get_starting_forces_library_returns_none_without_main_mod() -> None:
    creator = RepositoryCreator()

    result = creator.getStartingForcesLibrary(
        ["C:/Mods/Base/Data"], SPREADSHEET_URL
    )

    assert result is None


def test_get_starting_forces_library_returns_none_when_download_fails(
    monkeypatch,
) -> None:
    creator = RepositoryCreator()
    monkeypatch.setattr(
        "RepositoryCreator.pd.read_csv",
        lambda *args, **kwargs: (_ for _ in ()).throw(OSError("offline")),
    )

    result = creator.getStartingForcesLibrary(["C:/Mods/TR/Data"], SPREADSHEET_URL)

    assert result is None


def test_get_starting_forces_library_returns_none_when_sheet_malformed(
    monkeypatch,
) -> None:
    creator = RepositoryCreator()
    _use_sheet_fixture(monkeypatch, "malformed.csv")

    result = creator.getStartingForcesLibrary(["C:/Mods/TR/Data"], SPREADSHEET_URL)

    assert result is None


def test_icw_starting_forces_maps_owners_and_keeps_first_duplicate(
    monkeypatch, caplog
) -> None:
    creator = RepositoryCreator()
    requested_urls = _use_sheet_fixture(monkeypatch, "ICW_Eras.csv")

    with caplog.at_level("WARNING"):
        result = creator.getStartingForcesLibrary(
            ["C:/Mods/Base/Data", "C:/Mods/TR/Data", "C:/Mods/Addon/Data"],
            SPREADSHEET_URL,
        )

    assert requested_urls[0] == (
        "spreadsheet/gviz/tq?tqx=out:csv&sheet=ICW_Eras"
    )
    assert list(result[result.Planet == "Coruscant"].Owner) == [
        "Empire",
        "Empire",
        "Rebel",
        "Rebel",
        "Rebel",
        "Rebel",
        "Rebel",
    ]
    assert set(result[result.Planet == "Smarck"].Owner) == {"Hutt_Cartels"}
    assert "Duplicate planet 'Smarck'" in caplog.text
    assert "keeping the earlier row" in caplog.text


def test_fotr_starting_forces_uses_zero_based_eras(monkeypatch) -> None:
    creator = RepositoryCreator()
    requested_urls = _use_sheet_fixture(monkeypatch, "FOTR_Eras.csv")

    result = creator.getStartingForcesLibrary(
        ["C:/Mods/FotR/Data"], SPREADSHEET_URL
    )

    assert "sheet=FOTR_Eras" in requested_urls[0]
    kirima = result[result.Planet == "Kirima"]
    assert list(kirima.Era) == [0, 1, 2, 3, 4, 5]
    assert list(kirima.Owner) == [
        "Sector_Forces",
        "Commerce_Guild",
        "Rebel",
        "Empire",
        "Empire",
        "Empire",
    ]


def test_rr_starting_forces_warns_and_skips_unknown_owner(
    monkeypatch, caplog
) -> None:
    creator = RepositoryCreator()
    _use_sheet_fixture(monkeypatch, "RR_Eras.csv")

    with caplog.at_level("WARNING"):
        result = creator.getStartingForcesLibrary(
            ["C:/Mods/Rev/Data"], SPREADSHEET_URL
        )

    first_owner_by_planet = result.groupby("Planet").Owner.first().to_dict()
    assert first_owner_by_planet == {
        "Bosthirda": "Rebel",
        "Cadinth": "Tion_Hegemony",
        "Gargon": "Underworld",
        "Halpat": "Empire",
        "Kharmorts_Miasma": "Rakata_Empire",
    }
    assert "Unknown faction shorthand(s) in RR_Eras skipped: Mystery" in caplog.text


def test_construct_repository_keeps_campaigns_without_recognized_main_mod(
    monkeypatch,
) -> None:
    creator = RepositoryCreator()
    campaign = Campaign("TestCampaign")

    def fake_exists(path):
        return path.endswith("CampaignFiles.XML")

    def fake_find_meta_with_paths(_campaign_file, _folders):
        return []

    def fake_add_campaigns(_entries):
        creator.repository.addCampaign(campaign)

    monkeypatch.setattr("RepositoryCreator.os.path.exists", fake_exists)
    monkeypatch.setattr(
        creator._RepositoryCreator__xml,
        "findMetaFileRefsWithPaths",
        fake_find_meta_with_paths,
    )
    monkeypatch.setattr(creator, "addCampaignsFromXML", fake_add_campaigns)

    repository = creator.constructRepository(["C:/fake/Data"], SPREADSHEET_URL)

    assert campaign in repository.campaigns
    assert repository.startingForcesLibrary is None
