"""Runtime data of a Gustl config entry."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.config_entries import ConfigEntry

from .settings import GustlSettings
from .storage import PlanRepository, RecipeRepository, ShoppingRepository


@dataclass(slots=True)
class GustlData:
    """Everything a loaded Gustl entry holds."""

    settings: GustlSettings
    recipes: RecipeRepository
    plan: PlanRepository
    shopping: ShoppingRepository


type GustlConfigEntry = ConfigEntry[GustlData]
