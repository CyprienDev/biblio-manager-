# Lancer la médiathèque

Depuis la racine, créer un environnement Python 3.10 ou supérieur et l’activer.
Le code et les tests unittest utilisent uniquement la bibliothèque standard.

```sh
python -m venv .venv
source .venv/bin/activate
PYTHONPATH=src python -m unittest discover -s tests -v
```

Sous PowerShell : activer `.venv/Scripts/Activate.ps1`, définir
`$env:PYTHONPATH="src"`, puis lancer `python -m unittest discover -s tests -v`.

## Exemple reproductible

Depuis la racine, lancer `PYTHONPATH=src python`, puis :

```python
from datetime import date
from biblio.models.book import Book
from biblio.models.member import Member
from biblio.models.subscription import Subscription
from biblio.copy_inventory import CopyInventory
from biblio.subscription_manager import SubscriptionManager
from biblio.borrowing_policy import BorrowingPolicy
from biblio.business_calendar import BusinessCalendar
from biblio.loan_manager import LoanManager
from biblio.return_service import ReturnService

jour = date(2026, 11, 30)
livre = Book(1, "Dune", "Herbert", "9780441172719", 1, 1)
adherent = Member(1, "Camille", "camille@example.com", jour)
stock = CopyInventory()
stock.register_book(livre)
abonnements = SubscriptionManager()
abonnements.register(Subscription(1, jour, date(2027, 11, 30)))
emprunts = LoanManager(stock, BorrowingPolicy(abonnements), BusinessCalendar())
pret = emprunts.create_loan(livre, adherent, jour)
assert livre.exemplaires_dispo == 0
assert ReturnService(emprunts).return_loan(pret.id, jour)
assert livre.exemplaires_dispo == 1
assert adherent.emprunts_en_cours == 0
```

Les données restent en mémoire. Les notifications sont simulées.
Il n’y a ni serveur web ni base de données à démarrer.
