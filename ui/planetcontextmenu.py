from PyQt6.QtWidgets import QMenu

from ui.dialogs import DialogResult
from ui.mainwindow_presenter import MainWindowPresenter
from ui.planetpositionchanger import PlanetPositionChanger


class PlanetContextMenu:
    """A context menu that appears on right clicking a planet in the list"""

    def __init__(self, presenter: MainWindowPresenter):
        self.__menu: QMenu = QMenu()
        self.__previewAction = self.__menu.addAction("Preview on map")
        self.__changePositionAction = self.__menu.addAction("Change position")
        self.__presenter = presenter

        self.__dialog: PlanetPositionChanger

    def show(self, item, position) -> None:
        if item is None:
            return

        choice = self.__menu.exec(position)

        if choice is self.__previewAction:
            self.__presenter.previewPlanetAt(item.row())
        elif choice is self.__changePositionAction:
            name = self.__presenter.getNameOfPlanetAt(item.row())
            old_x, old_y = self.__presenter.getPositionOfPlanetAt(item.row())
            self.__dialog: PlanetPositionChanger = PlanetPositionChanger(
                self.__presenter, name, old_x, old_y
            )
            result: DialogResult = self.__dialog.show()
            if result is DialogResult.Ok:
                x, y = self.__dialog.getNewCoordinates()
                self.__presenter.onPlanetPositionChanged(name, x, y)
