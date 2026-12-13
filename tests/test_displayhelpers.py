import pandas as pd

from DisplayHelpers import DisplayHelpers
from gameObjects.campaign import Campaign
from gameObjects.faction import Faction
from gameObjects.gameObjectRepository import GameObjectRepository
from gameObjects.planet import Planet


def test_calculate_faction_income_includes_planet_counts() -> None:
    repository = GameObjectRepository()
    helper = DisplayHelpers(repository, [Campaign("GC")])

    empire = Faction("Empire")
    neutral = Faction("Neutral")

    p1 = Planet("Alderaan")
    p1.income = 100
    p2 = Planet("Kuat")
    p2.income = 200
    p3 = Planet("Byss")
    p3.income = 50

    totals = helper.calculateFactionIncome(
        planets=[p1, p2, p3],
        planet_owners=[empire, empire, neutral],
    )

    assert totals["Empire"]["income"] == 300
    assert totals["Empire"]["planets"] == 2
    assert totals["Neutral"]["income"] == 50
    assert totals["Neutral"]["planets"] == 1


def test_calculate_faction_income_empty_returns_empty_dict() -> None:
    repository = GameObjectRepository()
    helper = DisplayHelpers(repository, [Campaign("GC")])

    totals = helper.calculateFactionIncome(planets=[], planet_owners=[])

    assert totals == {}


def test_get_planet_owner_uses_generate_force_from_spreadsheet() -> None:
    repository = GameObjectRepository()
    empire = Faction("Empire")
    repository.addFaction(empire)
    repository.addFaction(Faction("Neutral"))

    campaign = Campaign("GC")
    campaign.eraStart = "1"
    campaign.startingForces = pd.DataFrame(
        [["Kessel", 1, empire.name, "Generate_Force", 1]],
        columns=["Planet", "Era", "Owner", "ObjectType", "Amount"],
    )
    helper = DisplayHelpers(repository, [campaign])

    assert helper.getPlanetOwners(0, {Planet("Kessel")}) == [empire]


def test_get_planet_owner_uses_ground_force_for_mixed_forces() -> None:
    repository = GameObjectRepository()
    empire = Faction("Empire")
    trade_federation = Faction("Trade Federation")
    neutral = Faction("Neutral")
    repository.addFaction(empire)
    repository.addFaction(trade_federation)
    repository.addFaction(neutral)
    repository.addGroundForceType("GroundCompany")

    campaign = Campaign("GC")
    campaign.eraStart = "1"
    campaign.startingForces = pd.DataFrame(
        [
            ["Nar Shaddaa", 1, trade_federation.name, "SpaceUnit", 1],
            ["Nar Shaddaa", 1, empire.name, "GroundCompany", 1],
        ],
        columns=["Planet", "Era", "Owner", "ObjectType", "Amount"],
    )
    helper = DisplayHelpers(repository, [campaign])

    owner = helper.getPlanetOwners(0, {Planet("Nar Shaddaa")})

    assert owner == [empire]


def test_get_planet_owner_matches_campaign_era_start() -> None:
    repository = GameObjectRepository()
    empire = Faction("Empire")
    rebel = Faction("Rebel")
    for faction in (empire, rebel, Faction("Neutral")):
        repository.addFaction(faction)

    campaign = Campaign("GC")
    campaign.eraStart = "0"
    campaign.startingForces = pd.DataFrame(
        [
            ["Kessel", 0, empire.name, "Generate_Force", 1],
            ["Kessel", 1, rebel.name, "Generate_Force", 1],
        ],
        columns=["Planet", "Era", "Owner", "ObjectType", "Amount"],
    )
    helper = DisplayHelpers(repository, [campaign])

    assert helper.getPlanetOwners(0, {Planet("Kessel")}) == [empire]
