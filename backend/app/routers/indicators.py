"""Indicators Router for quick reference of major economic metrics."""
from fastapi import APIRouter
from app.tools.get_indicator import get_indicator
from app.tools.compare_years import compare_years

router = APIRouter(prefix="/indicators", tags=["indicators"])


@router.get("/{name}")
def get_macro_indicator(name: str, year: str | None = None):
    """Retrieves context and data points for a named macroeconomic indicator."""
    return get_indicator(name, year=year)


@router.get("/{name}/compare")
def compare_macro_indicator(name: str, years: str = "2021-22,2022-23,2023-24"):
    """Compares an indicator across comma-separated survey years."""
    year_list = [y.strip() for y in years.split(",") if y.strip()]
    return compare_years(indicator_name=name, years=year_list)
