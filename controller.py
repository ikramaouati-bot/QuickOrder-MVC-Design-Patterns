from model import Dish, DishCreator, OrderModel
from observers import ClientNotifier
from payment import DzdCashRegister, DzdPaymentTarget


# ==============================================================================
# COUCHE CONTRÔLEUR (MVC)
# ==============================================================================

class OrderController:
    def __init__(self, model: OrderModel, cash_register: DzdCashRegister) -> None:
        self._model: OrderModel = model
        self._cashRegister: DzdCashRegister = cash_register

    def handleOrder(self, creator: DishCreator, payment: DzdPaymentTarget) -> bool:
        dish = creator.prepareOrder()
        print(f"\n  [Cuisine] Préparation de '{dish.getName()}' :")
        for idx, step in enumerate(dish.prepare(), start=1):
            print(f"    {idx}. {step}")

        self._cashRegister.setExpectedDzd(dish.getPriceDZD())
        if self._cashRegister.acceptPayment(payment):
            self._model.recordOrder(dish)
            print(f"  [OK] Commande validée : {dish.getName()} ({dish.getPriceDZD():.2f} DZD)")
            return True
        print(f"  [ECHEC] Commande annulée : {dish.getName()}")
        return False

    def handleAddDishToMenu(self, dish: Dish) -> None:
        menu = self._model.getMenu()
        print(f"\n[Menu] Ajout de '{dish.getName()}' ({dish.getPriceDZD():.2f} DZD) -> Notification des observateurs :")
        menu.addDish(dish)

    def handleSubscribeClient(self, name: str, contact: str) -> ClientNotifier:
        notifier = ClientNotifier(name, contact)
        menu = self._model.getMenu()
        menu.attach(notifier)
        print(f"  [OK] Client '{name}' abonné avec succès ({contact}).")
        return notifier

    def handleUnsubscribeClient(self, name: str) -> bool:
        menu = self._model.getMenu()
        for obs in menu.getObservers():
            if isinstance(obs, ClientNotifier) and obs.getClientName().lower() == name.lower():
                menu.detach(obs)
                print(f"  [OK] Client '{obs.getClientName()}' désabonné.")
                return True
        print(f"  [Erreur] Aucun client abonné trouvé sous le nom '{name}'.")
        return False
