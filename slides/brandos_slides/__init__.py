"""BrandOS for slides: brand-themed PowerPoint decks for agents."""
from .brand import Brand, load_brand
from .deck import BrandDeck

__all__ = ["Brand", "BrandDeck", "load_brand"]
__version__ = "1.7.0"
