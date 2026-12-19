from model import Menu, MenuObserver
from payment import DzdCashRegister


# ==============================================================================
# OBSERVATEURS CONCRETS (Modèle Pull : chacun extrait uniquement ce qu'il veut)
# ==============================================================================

class ClientNotifier(MenuObserver):
    def __init__(self, client_name: str, contact: str) -> None:
        self._clientName: str = client_name
        self._contact: str = contact

    def getClientName(self) -> str:
        return self._clientName

    def getContact(self) -> str:
        return self._contact

    def update(self, menu: Menu) -> None:
        dish = menu.getLatestDish()
        if dish is not None:
            print(
                f"  [Client -> {self._clientName} ({self._contact})] "
                f"Nouveauté au menu : {dish.getName()} à {dish.getPriceDZD():.2f} DZD !"
            )


class KitchenDisplay(MenuObserver):
    def __init__(self, station_name: str = "Cuisine Centrale") -> None:
        self._stationName: str = station_name

    def update(self, menu: Menu) -> None:
        dish = menu.getLatestDish()
        if dish is not None:
            steps = " -> ".join(dish.prepare())
            print(
                f"  [Écran Cuisine - {self._stationName}] "
                f"Fiche technique '{dish.getName()}' : {steps}"
            )


class CashRegisterObserver(MenuObserver):
    def __init__(self, register: DzdCashRegister) -> None:
        self._register: DzdCashRegister = register

    def update(self, menu: Menu) -> None:
        dish = menu.getLatestDish()
        if dish is not None:
            self._register.registerDishPrice(dish.getName(), dish.getPriceDZD())
            print(
                f"  [Observateur Caisse] Tarif mis à jour : "
                f"{dish.getName()} = {dish.getPriceDZD():.2f} DZD"
            )
