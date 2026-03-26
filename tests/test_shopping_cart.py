"""
Unit tests for the ShoppingCart module.

Coverage: Item class, ShoppingCart item management,
pricing/totals, discount codes, and edge cases.
"""

import pytest
from src.shopping_cart import Item, ShoppingCart, DISCOUNT_CODES


# ===========================================================================
# Item class tests
# ===========================================================================

class TestItem:

    def test_item_creation_valid(self):
        item = Item("Apple", 1.50, 3)
        assert item.name == "Apple"
        assert item.price == 1.50
        assert item.quantity == 3

    def test_item_default_quantity_is_one(self):
        item = Item("Banana", 0.75)
        assert item.quantity == 1

    def test_item_subtotal(self):
        item = Item("Orange", 2.00, 4)
        assert item.subtotal() == 8.00

    def test_item_subtotal_zero_price(self):
        item = Item("Freebie", 0.00, 5)
        assert item.subtotal() == 0.00

    def test_item_empty_name_raises(self):
        with pytest.raises(ValueError, match="name cannot be empty"):
            Item("", 1.00)

    def test_item_whitespace_name_raises(self):
        with pytest.raises(ValueError, match="name cannot be empty"):
            Item("   ", 1.00)

    def test_item_negative_price_raises(self):
        with pytest.raises(ValueError, match="price cannot be negative"):
            Item("Bad", -1.00)

    def test_item_zero_quantity_raises(self):
        with pytest.raises(ValueError, match="quantity must be at least 1"):
            Item("Widget", 1.00, 0)

    def test_item_negative_quantity_raises(self):
        with pytest.raises(ValueError, match="quantity must be at least 1"):
            Item("Widget", 1.00, -3)

    def test_item_name_is_stripped(self):
        item = Item("  Milk  ", 1.20)
        assert item.name == "Milk"


# ===========================================================================
# ShoppingCart — add_item
# ===========================================================================

class TestAddItem:

    def test_add_single_item(self):
        cart = ShoppingCart()
        cart.add_item(Item("Apple", 1.00))
        assert cart.item_count() == 1

    def test_add_multiple_different_items(self):
        cart = ShoppingCart()
        cart.add_item(Item("Apple", 1.00))
        cart.add_item(Item("Banana", 0.50))
        assert cart.item_count() == 2

    def test_add_same_item_accumulates_quantity(self):
        cart = ShoppingCart()
        cart.add_item(Item("Apple", 1.00, 2))
        cart.add_item(Item("Apple", 1.00, 3))
        assert cart.get_item("Apple").quantity == 5

    def test_add_non_item_raises_type_error(self):
        cart = ShoppingCart()
        with pytest.raises(TypeError):
            cart.add_item("not an item")  # type: ignore

    def test_cart_is_empty_initially(self):
        cart = ShoppingCart()
        assert cart.is_empty() is True

    def test_cart_not_empty_after_add(self):
        cart = ShoppingCart()
        cart.add_item(Item("Apple", 1.00))
        assert cart.is_empty() is False


# ===========================================================================
# ShoppingCart — remove_item
# ===========================================================================

class TestRemoveItem:

    def test_remove_item_completely(self):
        cart = ShoppingCart()
        cart.add_item(Item("Apple", 1.00))
        cart.remove_item("Apple")
        assert cart.is_empty() is True

    def test_remove_partial_quantity(self):
        cart = ShoppingCart()
        cart.add_item(Item("Apple", 1.00, 5))
        cart.remove_item("Apple", 2)
        assert cart.get_item("Apple").quantity == 3

    def test_remove_item_not_in_cart_raises_key_error(self):
        cart = ShoppingCart()
        with pytest.raises(KeyError):
            cart.remove_item("Ghost")

    def test_remove_more_than_available_raises_value_error(self):
        cart = ShoppingCart()
        cart.add_item(Item("Apple", 1.00, 2))
        with pytest.raises(ValueError, match="Cannot remove"):
            cart.remove_item("Apple", 5)

    def test_remove_zero_quantity_raises_value_error(self):
        cart = ShoppingCart()
        cart.add_item(Item("Apple", 1.00))
        with pytest.raises(ValueError, match="at least 1"):
            cart.remove_item("Apple", 0)

    def test_remove_exact_quantity_empties_item(self):
        cart = ShoppingCart()
        cart.add_item(Item("Apple", 1.00, 3))
        cart.remove_item("Apple", 3)
        assert cart.get_item("Apple") is None


# ===========================================================================
# ShoppingCart — totals
# ===========================================================================

class TestTotals:

    def test_subtotal_single_item(self):
        cart = ShoppingCart()
        cart.add_item(Item("Apple", 2.00, 3))
        assert cart.get_subtotal() == 6.00

    def test_subtotal_multiple_items(self):
        cart = ShoppingCart()
        cart.add_item(Item("Apple", 1.00, 2))
        cart.add_item(Item("Banana", 0.50, 4))
        assert cart.get_subtotal() == 4.00

    def test_subtotal_empty_cart_is_zero(self):
        cart = ShoppingCart()
        assert cart.get_subtotal() == 0.00

    def test_total_without_discount_equals_subtotal(self):
        cart = ShoppingCart()
        cart.add_item(Item("Apple", 5.00, 2))
        assert cart.get_total() == cart.get_subtotal()

    def test_clear_resets_cart(self):
        cart = ShoppingCart()
        cart.add_item(Item("Apple", 5.00))
        cart.clear()
        assert cart.is_empty() is True
        assert cart.get_total() == 0.00


# ===========================================================================
# ShoppingCart — discount codes
# ===========================================================================

class TestDiscountCodes:

    def test_apply_valid_discount_save10(self):
        cart = ShoppingCart()
        cart.add_item(Item("Apple", 10.00))
        cart.apply_discount("SAVE10")
        assert cart.get_total() == 9.00

    def test_apply_valid_discount_save20(self):
        cart = ShoppingCart()
        cart.add_item(Item("Apple", 10.00))
        cart.apply_discount("SAVE20")
        assert cart.get_total() == 8.00

    def test_apply_halfoff_discount(self):
        cart = ShoppingCart()
        cart.add_item(Item("Apple", 10.00))
        cart.apply_discount("HALFOFF")
        assert cart.get_total() == 5.00

    def test_discount_code_case_insensitive(self):
        cart = ShoppingCart()
        cart.add_item(Item("Apple", 10.00))
        cart.apply_discount("save10")
        assert cart.get_total() == 9.00

    def test_invalid_discount_code_raises(self):
        cart = ShoppingCart()
        with pytest.raises(ValueError, match="Invalid discount code"):
            cart.apply_discount("FAKE99")

    def test_apply_discount_returns_percentage(self):
        cart = ShoppingCart()
        pct = cart.apply_discount("SAVE10")
        assert pct == 10.0

    def test_discount_cleared_on_cart_clear(self):
        cart = ShoppingCart()
        cart.add_item(Item("Apple", 10.00))
        cart.apply_discount("SAVE10")
        cart.clear()
        cart.add_item(Item("Apple", 10.00))
        assert cart.get_total() == 10.00
