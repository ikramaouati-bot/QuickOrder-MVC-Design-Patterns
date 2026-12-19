"""
view.py — Couche VUE (Architecture MVC) + Observateurs Concrets (Observer)
Contient l'interface console du restaurant (RestaurantView) ainsi que les
clients abonnés (ClientSubscriber) qui reçoivent les alertes de nouveaux plats.
"""

from model import MenuObserver, Dish


# ==============================================================================
# OBSERVATEUR CONCRET (PATRON OBSERVER)
# Objectif : Représenter un client abonné qui reçoit automatiquement une
# notification (SMS, Email...) dès qu'un nouveau plat est ajouté au menu.
# ==============================================================================

class ClientSubscriber(MenuObserver):
    """Client abonné aux nouveautés du menu du restaurant."""
    def __init__(self, name: str, channel: str = "SMS"):
        self.name = name
        self.channel = channel

    def update(self, dish_name: str, price_dzd: float):
        """Méthode appelée automatiquement par OrderModel (Sujet)."""
        print(
            f"  [NOTIFICATION {self.channel} -> {self.name}] "
            f"Nouveau plat disponible : {dish_name} ({price_dzd:.0f} DZD) !"
        )


# ==============================================================================
# VUE PRINCIPALE (ARCHITECTURE MVC)
# Objectif : Gérer uniquement l'affichage console (menu, écran cuisine,
# messages). Ne contient aucune logique métier ni accès direct aux données.
# ==============================================================================

class RestaurantView:
    """Vue console de l'application QuickOrder."""
    def show_menu_options(self):
        print("\n=== QUICKORDER - MENU PRINCIPAL ===")
        print("1. Passer une commande")
        print("2. Abonner un client aux nouveautés (Observer)")
        print("3. Désabonner un client")
        print("4. Ajouter un nouveau plat au menu (Déclenche Observer)")
        print("5. Afficher l'écran cuisine & caisse")
        print("0. Quitter")

    def show_kitchen_screen(self, orders: list[Dish], total_dzd: float):
        """Affiche la liste des commandes en cuisine et le total encaissé."""
        print("\n--- ÉCRAN CUISINE & CAISSE ---")
        if not orders:
            print("Aucune commande en cours.")
        else:
            for idx, dish in enumerate(orders, start=1):
                print(f"  #{idx} - {dish.name} ({dish.price_dzd:.0f} DZD)")
        print(f"Total encaissé : {total_dzd:.2f} DZD")

    def show_message(self, message: str):
        """Affiche un message d'information ou d'erreur à l'utilisateur."""
        print(f"> {message}")
