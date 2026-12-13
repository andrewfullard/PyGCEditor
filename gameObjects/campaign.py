import json
import os
from typing import List, Set
import pandas as pd

from gameObjects.planet import Planet
from gameObjects.faction import Faction
from gameObjects.traderoute import TradeRoute

"""Campaign class definition"""


class Campaign:
    """Campaigns have a name, set name, planets and traderoutes"""

    def __init__(self, name: str = ""):
        self.__name: str = name
        self.__fileName: str = name
        self.__setName: str = "Empty"
        self.__sortOrder: str = "0"
        self.__textID: str = "MISSING"
        self.__descriptionText: str = "MISSING"
        self.__rebelStoryName: str = ""
        self.__empireStoryName: str = ""
        self.__underworldStoryName: str = ""
        self.__storyName: str = ""
        self.__eraStart: str = "0"
        self.__isListed: str = "True"
        self.__useDefaultForces: bool = False
        self.__alternateSets: List[dict] = []
        self.__differentLayoutPerFaction: bool = False

        self.__planets: Set[Planet] = set()
        self.__playableFactions: Set[Faction] = set()
        self.__tradeRoutes: Set[TradeRoute] = set()
        self.startingForces = pd.DataFrame()

    @property
    def name(self) -> str:
        return self.__name

    @name.setter
    def name(self, value: str) -> None:
        if value:
            self.__name = value

    @property
    def fileName(self) -> str:
        return self.__fileName

    @fileName.setter
    def fileName(self, value: str) -> None:
        if value:
            self.__fileName = value

    @property
    def setName(self) -> str:
        return self.__setName

    @setName.setter
    def setName(self, value: str) -> None:
        if value:
            self.__setName = value

    @property
    def sortOrder(self) -> str:
        return self.__sortOrder

    @sortOrder.setter
    def sortOrder(self, value: str) -> None:
        if value:
            self.__sortOrder = value

    @property
    def textID(self) -> str:
        return self.__textID

    @textID.setter
    def textID(self, value: str) -> None:
        if value:
            self.__textID = value

    @property
    def descriptionText(self) -> str:
        return self.__descriptionText

    @descriptionText.setter
    def descriptionText(self, value: str) -> None:
        if value:
            self.__descriptionText = value

    @property
    def rebelStoryName(self) -> str:
        return self.__rebelStoryName

    @rebelStoryName.setter
    def rebelStoryName(self, value: str) -> None:
        if value:
            self.__rebelStoryName = value

    @property
    def empireStoryName(self) -> str:
        return self.__empireStoryName

    @empireStoryName.setter
    def empireStoryName(self, value: str) -> None:
        if value:
            self.__empireStoryName = value

    @property
    def underworldStoryName(self) -> str:
        return self.__underworldStoryName

    @underworldStoryName.setter
    def underworldStoryName(self, value: str) -> None:
        if value:
            self.__underworldStoryName = value

    @property
    def storyName(self) -> str:
        return self.__storyName

    @storyName.setter
    def storyName(self, value: str) -> None:
        if value is not None:
            self.__storyName = value

    @property
    def eraStart(self) -> str:
        return self.__eraStart

    @eraStart.setter
    def eraStart(self, value: str) -> None:
        if value:
            self.__eraStart = value

    @property
    def useDefaultForces(self) -> bool:
        return self.__useDefaultForces

    @useDefaultForces.setter
    def useDefaultForces(self, value: bool) -> None:
        if value:
            self.__useDefaultForces = value

    @property
    def planets(self) -> Set[Planet]:
        return self.__planets

    @planets.setter
    def planets(self, value: Set[Planet]) -> None:
        if value:
            self.__planets = value

    @property
    def playableFactions(self) -> Set[Faction]:
        return self.__playableFactions

    @playableFactions.setter
    def playableFactions(self, value: Set[Faction]) -> None:
        if value:
            self.__playableFactions = value

    @property
    def tradeRoutes(self) -> Set[TradeRoute]:
        return self.__tradeRoutes

    @tradeRoutes.setter
    def tradeRoutes(self, value: Set[TradeRoute]) -> None:
        if value:
            self.__tradeRoutes = value

    @property
    def era(self) -> int:
        """The starting era as an int, derived from Era_Start."""
        try:
            return int(self.__eraStart)
        except (TypeError, ValueError):
            return 0

    @property
    def isListed(self) -> str:
        return self.__isListed

    @isListed.setter
    def isListed(self, value: str) -> None:
        if value:
            self.__isListed = value

    @property
    def alternateSets(self) -> List[dict]:
        return [self.__cleanAlternateSet(entry) for entry in self.__alternateSets]

    @alternateSets.setter
    def alternateSets(self, value: List[dict]) -> None:
        self.__alternateSets = [self.__cleanAlternateSet(entry) for entry in value or []]

    def loadAlternateSets(self, campaignFileName: str = "") -> None:
        path = self.__alternateSetsPath(campaignFileName or self.fileName)
        if not os.path.isfile(path):
            self.alternateSets = []
            return

        try:
            with open(path, encoding="utf-8") as alternateFile:
                data = json.load(alternateFile)
        except (OSError, json.JSONDecodeError) as err:
            print(f"Failed to load alternate sets '{path}': {err}")
            data = {}
        self.alternateSets = data.get("alternates", [])

    def saveAlternateSets(self, campaignFileName: str = "") -> None:
        path = self.__alternateSetsPath(campaignFileName or self.fileName)
        if not path:
            return
        if not self.alternateSets and not os.path.isfile(path):
            return

        with open(path, "w", encoding="utf-8") as alternateFile:
            json.dump({"alternates": self.alternateSets}, alternateFile, indent=2)
            alternateFile.write("\n")

    @staticmethod
    def alternateSetsPath(campaignFileName: str) -> str:
        return Campaign.__alternateSetsPath(campaignFileName)

    @staticmethod
    def __alternateSetsPath(campaignFileName: str) -> str:
        return campaignFileName + ".alternates.json" if campaignFileName else ""

    @staticmethod
    def __cleanAlternateSet(entry: dict) -> dict:
        if not isinstance(entry, dict):
            entry = {}
        overrides = entry.get("planet_affiliations", {})
        if not isinstance(overrides, dict):
            overrides = {}

        return {
            "enabled": bool(entry.get("enabled", True)),
            "suffix": str(entry.get("suffix", "")).strip(),
            "faction": str(entry.get("faction", "")).strip(),
            "dummy_planet": str(entry.get("dummy_planet", "")).strip(),
            "planet_affiliations": {
                str(planet).strip(): str(faction).strip()
                for planet, faction in overrides.items()
                if str(planet).strip() and str(faction).strip()
            },
        }

    @property
    def differentLayoutPerFaction(self) -> bool:
        return self.__differentLayoutPerFaction

    @differentLayoutPerFaction.setter
    def differentLayoutPerFaction(self, value: bool) -> None:
        self.__differentLayoutPerFaction = bool(value)
