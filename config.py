import os
import lxml.etree as et


class Config:
    """Reads external configuration file"""

    def __init__(self):
        self.__configFile = "config.xml"
        self.__configTree = et.parse(self.__configFile)
        self.__configRoot = self.__configTree.getroot()
        self.__loadValuesFromConfig()

    def save(
        self,
        modPath: str,
        submods: list,
        autoPlanetConnectionDistance: int,
        startingForcesLibraryURL: str,
        darkMap: bool = False,
    ) -> None:
        """Persist config values to config.xml and refresh in-memory values."""
        self.__setElementText("ModPath", modPath)
        self.__setElementText(
            "MaximumFleetMovementDistance", str(autoPlanetConnectionDistance)
        )
        self.__setElementText("StartingForcesLibraryURL", startingForcesLibraryURL)
        self.__setElementText("DarkMap", str(darkMap))

        submodElements = self.__configRoot.findall("Submod")
        insertIndex = (
            self.__configRoot.index(submodElements[0])
            if submodElements
            else len(self.__configRoot)
        )

        for el in submodElements:
            self.__configRoot.remove(el)

        for submod in submods:
            submodName = str(submod).strip()
            if submodName:
                submodElement = et.Element("Submod")
                submodElement.text = submodName
                self.__configRoot.insert(insertIndex, submodElement)
                insertIndex += 1

        self.__configRoot.text = "\n    "
        children = list(self.__configRoot)
        for index, child in enumerate(children):
            child.tail = "\n    " if index < len(children) - 1 else "\n"

        self.__configTree.write(
            self.__configFile,
            encoding="utf-8",
            pretty_print=True,
            xml_declaration=True,
        )

        self.__configTree = et.parse(self.__configFile)
        self.__configRoot = self.__configTree.getroot()
        self.__loadValuesFromConfig()

    def __loadValuesFromConfig(self) -> None:
        self.autoPlanetConnectionDistance = int(
            self.__configRoot.find("MaximumFleetMovementDistance").text
        )
        starting_forces_el = self.__configRoot.find("StartingForcesLibraryURL")
        self.startingForcesLibraryURL = (
            starting_forces_el.text.strip()
            if starting_forces_el is not None and starting_forces_el.text
            else ""
        )
        dark_map_el = self.__configRoot.find("DarkMap")
        self.darkMap = (
            dark_map_el is not None
            and dark_map_el.text is not None
            and dark_map_el.text.strip().lower() in ("true", "yes", "1")
        )

        mod_path_el = self.__configRoot.find("ModPath")

        if mod_path_el is not None and mod_path_el.text is not None:
            self.modPath = mod_path_el.text.strip()
        else:
            self.modPath = os.getcwd()

        # Submod names in ascending priority order (last = highest priority)
        self.submods = []
        for submodElement in self.__configRoot.findall("Submod"):
            if submodElement.text is not None:
                submodName = submodElement.text.strip()
                if submodName:
                    self.submods.append(submodName)

        self.dataFolders = [os.path.join(self.modPath, "Data")]
        for submod in self.submods:
            submodPath = submod if os.path.isabs(submod) else os.path.join(self.modPath, submod)
            self.dataFolders.append(os.path.join(submodPath, "Data"))

        # dataPath remains the base Data folder for backward compatibility
        self.dataPath = self.dataFolders[0]

    def __setElementText(self, tag: str, value: str) -> None:
        element = self.__configRoot.find(tag)
        if element is None:
            element = et.Element(tag)
            self.__configRoot.append(element)
        element.text = value
