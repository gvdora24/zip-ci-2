"""
Shopping Cart module for Zip CI Assignment.

Provides a ShoppingCart class with item management,
total calculation, and discount code support.
"""

from typing import Optional


class Item:
    """Represents a product that can be added to the cart."""

    def __init__(self, name: str, price: float, quantity: int = 1) -> None:
        if not name or not name.strip():
            raise ValueError("Item name cannot be empty.")
        if price < 0:
            raise ValueError("Item price cannot be negative.")
        if quantity <= 0:
            raise ValueError("Item quantity must be at least 1.")

        self.name = name.strip()
        self.price = price
        self.quantity = quantity

    def subtotal(self) -> float:
        """Return price * quantity for this item."""
        return round(self.price * self.quantity, 2)

    def __repr__(self) -> str:
        return f"Item(name={self.name!r}, price={self.price}, quantity={self.quantity})"


# Supported discount codes: code -> percentage off (0-100)
DISCOUNT_CODES: dict[str, float] = {
    "SAVE10": 10.0,
    "SAVE20": 20.0,
    "HALFOFF": 50.0,
}


class ShoppingCart:
    """
    A shopping cart that supports:
    - Adding and removing items by name
    - Calculating the total price
    - Applying a single discount code
    """

    def __init__(self) -> None:
        self._items: dict[str, Item] = {}
        self._discount_code: Optional[str] = None

    # ------------------------------------------------------------------
    # Item management
    # ------------------------------------------------------------------

    def add_item(self, item: Item) -> None:
        """
        Add an item to the cart.

        If an item with the same name already exists, its quantity
        is incremented by the new item's quantity.
        """
        if not isinstance(item, Item):
            raise TypeError("Only Item instances can be added to the cart.")

        if item.name in self._items:
            self._items[item.name].quantity += item.quantity
        else:
            self._items[item.name] = item

    def remove_item(self, name: str, quantity: int = 1) -> None:
        """
        Remove a quantity of an item from the cart.

        If the resulting quantity reaches zero the item is deleted.
        Raises KeyError if the item is not in the cart.
        Raises ValueError if quantity is invalid or exceeds stock.
        """
        name = name.strip()
        if name not in self._items:
            raise KeyError(f"Item '{name}' not found in cart.")
        if quantity <= 0:
            raise ValueError("Quantity to remove must be at least 1.")
        if quantity > self._items[name].quantity:
            raise ValueError(
                f"Cannot remove {quantity} of '{name}'; only "
                f"{self._items[name].quantity} in cart."
            )

        self._items[name].quantity -= quantity
        if self._items[name].quantity == 0:
            del self._items[name]

    def clear(self) -> None:
        """Remove all items and reset any applied discount."""
        self._items.clear()
        self._discount_code = None

    # ------------------------------------------------------------------
    # Pricing
    # ------------------------------------------------------------------

    def get_subtotal(self) -> float:
        """Return the total before any discount is applied."""
        return round(sum(item.subtotal() for item in self._items.values()), 2)

    def apply_discount(self, code: str) -> float:
        """
        Validate and store a discount code.

        Returns the discount percentage (e.g. 10.0 for 10 % off).
        Raises ValueError for unknown or invalid codes.
        """
        code = code.strip().upper()
        if code not in DISCOUNT_CODES:
            raise ValueError(f"Invalid discount code: '{code}'.")
        self._discount_code = code
        return DISCOUNT_CODES[code]

    def get_total(self) -> float:
        """
        Return the final total after applying any stored discount code.

        Total is never negative (floored at 0.0).
        """
        subtotal = self.get_subtotal()
        if self._discount_code:
            discount_pct = DISCOUNT_CODES[self._discount_code]
            discount_amount = round(subtotal * discount_pct / 100, 2)
            total = round(subtotal - discount_amount, 2)
        else:
            total = subtotal
        return max(total, 0.0)

    # ------------------------------------------------------------------
    # Introspection helpers
    # ------------------------------------------------------------------

    def item_count(self) -> int:
        """Return the total number of individual units in the cart."""
        return sum(item.quantity for item in self._items.values())

    def is_empty(self) -> bool:
        """Return True if the cart contains no items."""
        return len(self._items) == 0

    def get_item(self, name: str) -> Optional[Item]:
        """Return the Item with the given name, or None if not present."""
        return self._items.get(name.strip())

    def __repr__(self) -> str:
        return (
            f"ShoppingCart(items={list(self._items.keys())}, "
            f"discount={self._discount_code!r})"
        )
