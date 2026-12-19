from abc import ABC, abstractmethod
from typing import Dict


# ==============================================================================
# PATRON STRUCTUREL : ADAPTER (Paiements multi-devises vers Caisse DZD)
# ==============================================================================

class DzdPaymentTarget(ABC):
    @abstractmethod
    def getOriginalCurrency(self) -> str:
        pass

    @abstractmethod
    def payInDzd(self) -> float:
        pass


class DzdPayment(DzdPaymentTarget):
    def __init__(self, amount_dzd: float) -> None:
        self._amountDzd: float = float(amount_dzd)

    def getOriginalCurrency(self) -> str:
        return "DZD"

    def payInDzd(self) -> float:
        return self._amountDzd

    def getAmountDZD(self) -> float:
        return self._amountDzd


class ForeignCurrencyService:
    def __init__(self) -> None:
        self._ratesToDzd: Dict[str, float] = {
            "EUR": 245.0,
            "USD": 225.0,
            "GBP": 285.0
        }

    def getRates(self) -> Dict[str, float]:
        return dict(self._ratesToDzd)

    def convertToDzd(self, amount: float, currency: str) -> float:
        code = currency.upper()
        if code not in self._ratesToDzd:
            raise ValueError(f"Devise non supportée : {currency}. Devises acceptées : DZD, EUR, USD, GBP.")
        return round(amount * self._ratesToDzd[code], 2)


class ForeignCurrencyAdapter(DzdPaymentTarget):
    def __init__(self, service: ForeignCurrencyService, amount: float, currency: str) -> None:
        self._service: ForeignCurrencyService = service
        self._amount: float = float(amount)
        self._currency: str = currency.upper()

    def getOriginalCurrency(self) -> str:
        return self._currency

    def payInDzd(self) -> float:
        return self._service.convertToDzd(self._amount, self._currency)

    def getAmountDZD(self) -> float:
        return self.payInDzd()


class DzdCashRegister:
    def __init__(self, expected_dzd: float = 0.0) -> None:
        self._expectedDzd: float = float(expected_dzd)
        self._catalogPrices: Dict[str, float] = {}
        self._lastChange: float = 0.0
        self._lastPaidDzd: float = 0.0

    def setExpectedDzd(self, expected_dzd: float) -> None:
        self._expectedDzd = float(expected_dzd)

    def getExpectedDZD(self) -> float:
        return self._expectedDzd

    def registerDishPrice(self, dish_name: str, price_dzd: float) -> None:
        self._catalogPrices[dish_name] = float(price_dzd)

    def getCatalogPrices(self) -> Dict[str, float]:
        return dict(self._catalogPrices)

    def getLastChange(self) -> float:
        return self._lastChange

    def acceptPayment(self, payment: DzdPaymentTarget) -> bool:
        paid_dzd = payment.payInDzd()
        self._lastPaidDzd = paid_dzd
        if paid_dzd >= self._expectedDzd and paid_dzd > 0:
            self._lastChange = round(paid_dzd - self._expectedDzd, 2)
            print(
                f"  [Caisse DZD] Paiement ACCEPTÉ : {paid_dzd:.2f} DZD "
                f"(Devise d'origine : {payment.getOriginalCurrency()}) | "
                f"Monnaie à rendre : {self._lastChange:.2f} DZD"
            )
            return True
        self._lastChange = 0.0
        print(
            f"  [Caisse DZD] Paiement REFUSÉ : {paid_dzd:.2f} DZD insuffisant "
            f"(Total requis : {self._expectedDzd:.2f} DZD)"
        )
        return False
