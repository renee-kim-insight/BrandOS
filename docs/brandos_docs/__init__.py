"""BrandOS for docs: brand-themed Word documents for agents."""
from .brand import Brand, load_brand
from .document import BrandDocument

__all__ = ["Brand", "BrandDocument", "load_brand"]
__version__ = "1.7.0"
