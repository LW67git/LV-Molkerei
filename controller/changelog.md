# Controller Changelog

## 10.12.2026

- Added the first controller code.
- Added the main controller logic.
- Connected controller actions to the model.
- Added basic actions for products and stock.

## 14.12.2026

- Created ansicht.py.
- Added the Ansicht protocol for basic view actions.
- Added the LagerAnsicht protocol for warehouse actions.
- Defined methods for showing errors and messages.
- Added view methods for products, suppliers, search results, and the cart.
- Connected the view methods to the controller code.

## 15.12.2026

- Schnittstellen werent working properly so controller.py is being split in login and lager.
- Split login actions into login_controller.py.
- Kept warehouse actions in lager_controller.py.
- Connected both controllers to the model and view code.
- Found errors caused by the connections between the different files.
- Fixed the first connection and import errors.
- Added LoginController methods for account setup and login.

## 16.12.2026

- Added product search and product editing.
- Added supplier creation, editing, and removal.
- Added stock entry and stock exit.
- Added shopping cart actions.
- Added sale completion.
- Added automatic view updates after model changes.

## 17.12.2026

- Added and ran controller tests in test_controller.py.
- Tested login, products, stock, suppliers, and sales.
- Fixed errors found during testing.
- Checked that model changes update the view.
- Prepared and pushed the latest changes to Git.

## 18.12.2026

- Additional Bugfixes
- Added addiational not available strategy