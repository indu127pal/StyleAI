"""Deterministic mock product catalogue.

Generates a repeatable set of fashion SKUs so the semantic-search demo has real
data to work against without a database. The generator is seeded, so the same
catalogue is produced on every boot (stable IDs, prices, and images). In a
production build this module would be replaced by a `pgvector`-backed table.
"""
from __future__ import annotations

import random
from functools import lru_cache

from app.models.schemas import Product

BRANDS = [
    "Atelier North", "Vela", "Kestrel", "Mono+", "Rue Sept", "Halden",
    "Corso", "Bower & Field", "Nomad Loom", "Studio Ochre", "Palette",
    "Grayson Row", "Terra", "Lumen", "Verano", "Osei",
]

# category -> (garment names, base price band)
CATEGORIES: dict[str, tuple[list[str], tuple[int, int]]] = {
    "Dresses": (["Slip Dress", "Wrap Dress", "Midi Dress", "Shirt Dress", "Knit Dress"], (49, 220)),
    "Tops": (["Oversized Tee", "Silk Blouse", "Ribbed Tank", "Poplin Shirt", "Cropped Knit"], (24, 130)),
    "Outerwear": (["Wool Coat", "Trench Coat", "Bomber Jacket", "Denim Jacket", "Puffer"], (89, 480)),
    "Bottoms": (["Wide-Leg Trouser", "Straight Jeans", "Pleated Skirt", "Cargo Pant", "Tailored Short"], (39, 190)),
    "Knitwear": (["Cashmere Sweater", "Cable Cardigan", "Turtleneck", "Vest", "Mohair Pullover"], (59, 260)),
    "Footwear": (["Leather Loafer", "Chunky Sneaker", "Ankle Boot", "Strappy Heel", "Suede Mule"], (69, 320)),
    "Accessories": (["Structured Tote", "Silk Scarf", "Leather Belt", "Bucket Hat", "Chain Necklace"], (19, 210)),
}

COLORS = [
    "black", "ivory", "camel", "olive", "charcoal", "sage", "burgundy",
    "navy", "rust", "cream", "dusty pink", "cobalt", "chocolate", "sand",
]

STYLES = [
    "minimalist", "streetwear", "old money", "cottagecore", "y2k",
    "business casual", "athleisure", "bohemian", "avant-garde",
    "scandi", "coastal grandma", "grunge",
]

SEASONS = ["Spring", "Summer", "Autumn", "Winter", "All-season"]

MATERIALS = ["cotton", "linen", "wool", "silk", "cashmere", "denim", "leather", "recycled poly"]

FITS = ["relaxed", "tailored", "oversized", "cropped", "slim", "boxy"]


def _describe(name: str, color: str, style: str, material: str, fit: str, season: str) -> str:
    return (
        f"A {fit} {color} {name.lower()} in {material}, cut for a {style} wardrobe. "
        f"Ideal for {season.lower()} layering and easy to dress up or down."
    )


@lru_cache
def build_catalog(size: int = 500) -> list[Product]:
    """Build (and cache) a deterministic catalogue of `size` products."""
    rng = random.Random(42)
    category_names = list(CATEGORIES.keys())
    products: list[Product] = []

    for i in range(size):
        category = category_names[i % len(category_names)]
        garments, (low, high) = CATEGORIES[category]
        name = rng.choice(garments)
        brand = rng.choice(BRANDS)
        color = rng.choice(COLORS)
        style = rng.choice(STYLES)
        season = rng.choice(SEASONS)
        material = rng.choice(MATERIALS)
        fit = rng.choice(FITS)
        price = round(rng.uniform(low, high), 2)
        sku = f"SKU-{i:05d}"

        tags = sorted({style, color, season.lower(), material, fit, category.lower()})
        products.append(
            Product(
                id=sku,
                name=f"{fit.title()} {color.title()} {name}",
                brand=brand,
                category=category,
                color=color,
                style=style,
                season=season,
                price=price,
                image=f"https://picsum.photos/seed/{sku}/600/800",
                tags=tags,
                description=_describe(name, color, style, material, fit, season),
            )
        )
    return products
