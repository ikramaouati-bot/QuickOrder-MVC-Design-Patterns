from abc import ABC, abstractmethod
from typing import List, Optional


# ==============================================================================
# 1. PATRON CRÉATIONNEL : FACTORY METHOD (Plats & Créateurs)
# ==============================================================================

class Dish(ABC):
    """Interface produit : définit la structure commune d'un plat."""
    def __init__(self, name: str, price_dzd: float) -> None:
        self._name: str = name
        self._priceDzd: float = float(price_dzd)

    def getName(self) -> str:
        return self._name

    def getPriceDZD(self) -> float:
        return self._priceDzd

    @abstractmethod
    def prepare(self) -> List[str]:
        pass


class Pizza(Dish):
    def __init__(self, name: str = "Pizza Margherita", price_dzd: float = 850.0) -> None:
        super().__init__(name, price_dzd)

    def prepare(self) -> List[str]:
        return [
            "Étaler la pâte à pizza artisanale",
            "Napper de sauce tomate et mozzarella fondante",
            "Cuire au four à bois pendant 12 minutes"
        ]


class Burger(Dish):
    def __init__(self, name: str = "Burger Classic", price_dzd: float = 650.0) -> None:
        super().__init__(name, price_dzd)

    def prepare(self) -> List[str]:
        return [
            "Toaster le pain brioché",
            "Griller le steak haché et faire fondre le cheddar",
            "Assembler avec salade fraîche, tomate et sauce maison"
        ]


class Tacos(Dish):
    def __init__(self, name: str = "Tacos Poulet", price_dzd: float = 700.0) -> None:
        super().__init__(name, price_dzd)

    def prepare(self) -> List[str]:
        return [
            "Garnir la galette de blé avec poulet mariné et frites",
            "Ajouter la sauce fromagère",
            "Plier et passer au grill 4 minutes"
        ]


class CustomDish(Dish):
    def __init__(self, name: str, price_dzd: float, steps: List[str]) -> None:
        super().__init__(name, price_dzd)
        self._steps: List[str] = list(steps)

    def prepare(self) -> List[str]:
        return list(self._steps)


class DishCreator(ABC):
    """Créateur abstrait (Factory Method)."""
    @abstractmethod
    def createDish(self) -> Dish:
        pass

    def prepareOrder(self) -> Dish:
        dish = self.createDish()
        dish.prepare()
        return dish


class PizzaCreator(DishCreator):
    def createDish(self) -> Dish:
        return Pizza()


class BurgerCreator(DishCreator):
    def createDish(self) -> Dish:
        return Burger()


class TacosCreator(DishCreator):
    def createDish(self) -> Dish:
        return Tacos()


class CustomDishCreator(DishCreator):
    """Permet de commander n'importe quel plat ajouté dynamiquement au menu."""
    def __init__(self, dish: Dish) -> None:
        self._dish = dish

    def createDish(self) -> Dish:
        return CustomDish(self._dish.getName(), self._dish.getPriceDZD(), self._dish.prepare())


# ==============================================================================
# 2. PATRON COMPORTEMENTAL : OBSERVER (Menu isolé comme Sujet - SRP)
# ==============================================================================

class MenuObserver(ABC):
    @abstractmethod
    def update(self, menu: "Menu") -> None:
        pass


class Menu:
    """Sujet observable isolé : gère uniquement les plats du menu et ses observateurs."""
    def __init__(self) -> None:
        self._dishes: List[Dish] = []
        self._observers: List[MenuObserver] = []
        self._latestDish: Optional[Dish] = None

    def attach(self, o: MenuObserver) -> None:
        if o not in self._observers:
            self._observers.append(o)

    def detach(self, o: MenuObserver) -> None:
        if o in self._observers:
            self._observers.remove(o)

    def notify(self) -> None:
        for observer in self._observers:
            # Modèle Pull : le sujet passe sa propre référence
            observer.update(self)

    def addDish(self, dish: Dish, silent: bool = False) -> None:
        self._dishes.append(dish)
        self._latestDish = dish
        if not silent:
            self.notify()

    def getLatestDish(self) -> Optional[Dish]:
        return self._latestDish

    def getDishes(self) -> List[Dish]:
        return list(self._dishes)

    def getObservers(self) -> List[MenuObserver]:
        return list(self._observers)


# ==============================================================================
# 3. MODÈLE MÉTIER PRINCIPAL (Commandes & Chiffre d'affaires)
# ==============================================================================

class OrderModel:
    def __init__(self) -> None:
        self._menu: Menu = Menu()
        self._orders: List[Dish] = []
        self._totalRevenueDzd: float = 0.0

    def getMenu(self) -> Menu:
        return self._menu

    def recordOrder(self, dish: Dish) -> None:
        self._orders.append(dish)
        self._totalRevenueDzd += dish.getPriceDZD()

    def getOrders(self) -> List[Dish]:
        return list(self._orders)

    def getTotalRevenueDzd(self) -> float:
        return self._totalRevenueDzd
