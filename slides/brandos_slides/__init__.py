"""BrandOS for slides: brand-themed PowerPoint decks for agents."""
from .brand import Brand, load_brand
from .deck import BrandDeck, icon_names

__all__ = ["Brand", "BrandDeck", "icon_names", "load_brand"]
__version__ = "1.8.0"
