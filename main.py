from datetime import datetime
from typing import List
from controller import OrderController
from model import (
    BurgerCreator,
    CustomDish,
    CustomDishCreator,
    OrderModel,
    PizzaCreator,
    TacosCreator,
)
from observers import CashRegisterObserver, ClientNotifier, KitchenDisplay
from payment import (
    DzdCashRegister,
    DzdPayment,
    ForeignCurrencyAdapter,
    ForeignCurrencyService,
)


def print_banner() -> None:
    print("=" * 66)
    print("              QUICKORDER - SYSTÈME DE RESTAURANT RAPIDE")
    print("         MVC | Factory Method | Adapter | Observer (Pull)")
    print("=" * 66)


def print_receipt(dish_name: str, price_dzd: float, currency: str, paid_orig: float, paid_dzd: float, change_dzd: float) -> None:
    now = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    print("\n" + "-" * 44)
    print("           TICKET DE CAISSE QUICKORDER")
    print("-" * 44)
    print(f" Date     : {now}")
    print(f" Article  : {dish_name}")
    print(f" Total    : {price_dzd:.2f} DZD")
    print(f" Payé     : {paid_orig:.2f} {currency} ({paid_dzd:.2f} DZD)")
    print(f" Monnaie  : {change_dzd:.2f} DZD")
    print("-" * 44)
    print("         Merci pour votre visite !")
    print("-" * 44)


def main() -> None:
    print_banner()

    # 1. Initialisation MVC
    model = OrderModel()
    cash_register = DzdCashRegister()
    controller = OrderController(model, cash_register)
    fx_service = ForeignCurrencyService()

    # 2. Enregistrement des observateurs internes sur le Menu
    menu = model.getMenu()
    menu.attach(KitchenDisplay("Cuisine Centrale"))
    menu.attach(CashRegisterObserver(cash_register))

    # 3. Chargement silencieux du menu de base pour un affichage propre
    for base_dish in (PizzaCreator().createDish(), BurgerCreator().createDish(), TacosCreator().createDish()):
        menu.addDish(base_dish, silent=True)
        cash_register.registerDishPrice(base_dish.getName(), base_dish.getPriceDZD())

    # 4. Boucle interactive principale
    while True:
        print("\n" + "=" * 66)
        print("                         MENU PRINCIPAL")
        print("=" * 66)
        print("  1. Afficher le menu actuel")
        print("  2. Passer une commande (Factory Method + Adapter)")
        print("  3. Abonner un client aux notifications (Observer)")
        print("  4. Désabonner un client")
        print("  5. Ajouter un nouveau plat au menu (Notifie tous les observateurs)")
        print("  6. Voir le bilan (commandes & chiffre d'affaires)")
        print("  0. Quitter")
        print("=" * 66)

        choice = input("Votre choix : ").strip()

        if choice == "1":
            dishes = menu.getDishes()
            print("\n--- PLATS DISPONIBLES AU MENU ---")
            if not dishes:
                print("  (Le menu est vide)")
            for i, d in enumerate(dishes, start=1):
                print(f"  {i}. {d.getName():<22} {d.getPriceDZD():>8.2f} DZD")

        elif choice == "2":
            dishes = menu.getDishes()
            if not dishes:
                print("  [Erreur] Aucun plat disponible au menu.")
                continue

            print("\n--- CHOISIR UN PLAT ---")
            for i, d in enumerate(dishes, start=1):
                print(f"  {i}. {d.getName():<22} {d.getPriceDZD():>8.2f} DZD")

            raw_idx = input("Numéro du plat : ").strip()
            if not raw_idx.isdigit() or not (1 <= int(raw_idx) <= len(dishes)):
                print("  [Erreur] Numéro de plat invalide.")
                continue

            selected = dishes[int(raw_idx) - 1]
            # Factory Method adaptée au plat choisi
            if selected.getName() == "Pizza Margherita":
                creator = PizzaCreator()
            elif selected.getName() == "Burger Classic":
                creator = BurgerCreator()
            elif selected.getName() == "Tacos Poulet":
                creator = TacosCreator()
            else:
                creator = CustomDishCreator(selected)

            print(f"  -> Plat sélectionné : {selected.getName()} ({selected.getPriceDZD():.2f} DZD)")
            print("  Devises acceptées : DZD | EUR (245) | USD (225) | GBP (285)")
            currency = input("  Devise de paiement : ").strip().upper()

            try:
                amount = float(input(f"  Montant versé ({currency}) : ").strip())
            except ValueError:
                print("  [Erreur] Veuillez saisir un montant numérique valide.")
                continue

            if currency == "DZD":
                payment = DzdPayment(amount)
            else:
                payment = ForeignCurrencyAdapter(fx_service, amount=amount, currency=currency)
                try:
                    _ = payment.payInDzd()
                except ValueError as err:
                    print(f"  [Erreur] {err}")
                    continue

            paid_dzd = payment.payInDzd()
            if controller.handleOrder(creator, payment):
                print_receipt(
                    selected.getName(),
                    selected.getPriceDZD(),
                    currency,
                    amount,
                    paid_dzd,
                    cash_register.getLastChange(),
                )

        elif choice == "3":
            print("\n--- ABONNER UN CLIENT ---")
            name = input("  Nom du client : ").strip()
            contact = input("  Contact (téléphone ou email) : ").strip()
            if name and contact:
                controller.handleSubscribeClient(name, contact)
            else:
                print("  [Erreur] Le nom et le contact sont obligatoires.")

        elif choice == "4":
            print("\n--- DÉSABONNER UN CLIENT ---")
            clients: List[ClientNotifier] = [
                o for o in menu.getObservers() if isinstance(o, ClientNotifier)
            ]
            if not clients:
                print("  Aucun client abonné actuellement.")
                continue
            for c in clients:
                print(f"  - {c.getClientName()} ({c.getContact()})")
            name = input("  Nom du client à désabonner : ").strip()
            controller.handleUnsubscribeClient(name)

        elif choice == "5":
            print("\n--- AJOUTER UN NOUVEAU PLAT AU MENU ---")
            name = input("  Nom du plat : ").strip()
            if not name:
                print("  [Erreur] Le nom du plat est obligatoire.")
                continue
            try:
                price = float(input("  Prix en DZD : ").strip())
                if price <= 0:
                    raise ValueError()
            except ValueError:
                print("  [Erreur] Prix invalide (doit être un nombre positif).")
                continue
            steps_raw = input("  Étapes de préparation (séparées par des virgules) : ").strip()
            steps = [s.strip() for s in steps_raw.split(",") if s.strip()]
            if not steps:
                steps = ["Préparation selon la recette du chef"]
            controller.handleAddDishToMenu(CustomDish(name, price, steps))

        elif choice == "6":
            orders = model.getOrders()
            clients = [o for o in menu.getObservers() if isinstance(o, ClientNotifier)]
            print("\n--- BILAN DE LA SESSION ---")
            print(f"  Plats au menu            : {len(menu.getDishes())}")
            print(f"  Clients abonnés          : {len(clients)}")
            print(f"  Commandes validées       : {len(orders)}")
            if orders:
                print("  Détail des commandes :")
                for i, d in enumerate(orders, start=1):
                    print(f"    {i}. {d.getName():<22} {d.getPriceDZD():>8.2f} DZD")
            print(f"  Chiffre d'affaires total : {model.getTotalRevenueDzd():.2f} DZD")

        elif choice == "0":
            print("\nMerci d'avoir utilisé QuickOrder. À bientôt !")
            break

        else:
            print("  [Erreur] Choix invalide, veuillez entrer un chiffre entre 0 et 6.")


if __name__ == "__main__":
    main()
