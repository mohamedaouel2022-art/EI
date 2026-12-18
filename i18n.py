"""Tiny English/French translation layer."""
from __future__ import annotations

import unicodedata

import streamlit as st

LANGS = {"en": "English", "fr": "Français"}

STRINGS: dict[str, dict[str, str]] = {
    "en": {
        "lang_label": "Language",
        # navigation
        "nav_explore": "Explore",
        "nav_detail": "Country detail",
        "nav_compare": "Compare",
        "nav_favorites": "Favorites",
        "nav_trade": "World trade",
        # shared
        "api_error": "Couldn't reach the REST Countries API. Check your connection and try again.",
        "details": "Details",
        "details_err": "Details: {exc}",
        "retry": "Retry",
        "add_fav": "Add to favorites",
        "remove_fav": "Remove from favorites",
        "population": "Population",
        "area_km2": "Area (km²)",
        "capital": "Capital",
        "region": "Region",
        "country": "Country",
        "all": "All",
        "yes": "Yes",
        "no": "No",
        # home
        "home_title": " Country Explorer",
        "home_caption": "Browse, search and filter every country. Data: REST Countries API.",
        "search": "Search",
        "search_ph": "Name, capital or code…",
        "language": "Language",
        "currency": "Currency",
        "sort_by": "Sort by",
        "fav_only": "Favorites only",
        "name_az": "Name (A–Z)",
        "name_za": "Name (Z–A)",
        "pop_desc": "Population ↓",
        "pop_asc": "Population ↑",
        "area_desc": "Area ↓",
        "area_asc": "Area ↑",
        "n_countries": "**{n}** countries",
        "no_match": "No countries match those filters.",
        "pop_line": "Population: {n}",
        "prev": "← Previous",
        "next": "Next →",
        "page_of": "Page {p} of {n}",
        # detail
        "load_one_err": "Couldn't load that country right now.",
        "no_data": "No data found for that country.",
        "fav_btn_add": "Add to favorites",
        "fav_btn_remove": "Remove from favorites",
        "gmaps": "Open in Google Maps ↗",
        "languages_lbl": "Languages",
        "currencies_lbl": "Currencies",
        "timezones_lbl": "Timezones",
        "independent": "Independent",
        "un_member": "UN member",
        "location": "Location",
        "borders": "Bordering countries",
        # compare
        "compare_title": " Compare countries",
        "pick_up_to": "Pick up to 8 countries.",
        "popular": "Popular picks",
        "choose": "Choose countries…",
        "pick_two": "Select at least two countries to compare.",
        "density": "Density",
        "density_title": "Population density (people / km²)",
        # favorites
        "fav_title": " Favorites",
        "fav_empty": "No favorites yet. Add a country from Explore.",
        "fav_session": "Favorites live in this browser session only — they reset when you refresh or close the tab.",
        "remove": "Remove",
        "pop_short": "pop.",
        # trade
        "trade_title": " World Trade Currents",
        "tab_map": " Interactive map",
        "tab_data": " Data explorer",
        "map_caption": "Global trade corridors, IMF/World Bank indicators and historical events. Needs internet access (it loads D3 and fonts from a CDN). The map interface supports English and French; some historical event names and source descriptions remain in English.",
        "ind_over_time": "Indicators over time",
        "countries": "Countries",
        "indicator": "Indicator",
        "ind_gdp": "GDP (US$ bn)",
        "ind_x": "Exports of goods & services (US$ bn)",
        "ind_m": "Imports of goods & services (US$ bn)",
        "year": "Year",
        "prelim": "{year} figures are preliminary. Taiwan values are approximate.",
        "choose_one": "Choose at least one country.",
        "top_partners": "Top trading partners",
        "direction": "Direction",
        "dir_x": "Exports to",
        "dir_m": "Imports from",
        "partner": "Partner",
        "bilateral": "Bilateral flows are only available for the corridors in the dataset.",
        "no_flow": "No data in the dataset for {name} in {year} ({direction}).",
        "tab_sanc": " Sanctions & tariffs",
        "sanc_intro": "Tariff wars and sanctions in the dataset, with the trade on the affected corridors in the years before and after. Event titles and descriptions are in English.",
        "ev_type": "Type",
        "ev_tariff": "Tariffs",
        "ev_sanctions": "Sanctions & conflict",
        "ev_corridors": "Affected corridors (US$ bn)",
        "ev_route": "Corridor",
        "ev_before": "{y} (before)",
        "ev_after": "{y} (after)",
        "ev_change": "Change",
        "ev_none": "No events of that type.",
    },
    "fr": {
        "lang_label": "Langue",
        "nav_explore": "Explorer",
        "nav_detail": "Fiche pays",
        "nav_compare": "Comparer",
        "nav_favorites": "Favoris",
        "nav_trade": "Commerce mondial",
        "api_error": "Impossible de joindre l’API REST Countries. Vérifiez votre connexion et réessayez.",
        "details": "Détails",
        "details_err": "Détails : {exc}",
        "retry": "Réessayer",
        "add_fav": "Ajouter aux favoris",
        "remove_fav": "Retirer des favoris",
        "population": "Population",
        "area_km2": "Superficie (km²)",
        "capital": "Capitale",
        "region": "Région",
        "country": "Pays",
        "all": "Tous",
        "yes": "Oui",
        "no": "Non",
        "home_title": " Explorateur de pays",
        "home_caption": "Parcourez, recherchez et filtrez tous les pays. Données : API REST Countries.",
        "search": "Recherche",
        "search_ph": "Nom, capitale ou code…",
        "language": "Langue",
        "currency": "Devise",
        "sort_by": "Trier par",
        "fav_only": "Favoris uniquement",
        "name_az": "Nom (A–Z)",
        "name_za": "Nom (Z–A)",
        "pop_desc": "Population ↓",
        "pop_asc": "Population ↑",
        "area_desc": "Superficie ↓",
        "area_asc": "Superficie ↑",
        "n_countries": "**{n}** pays",
        "no_match": "Aucun pays ne correspond à ces filtres.",
        "pop_line": "Population : {n}",
        "prev": "← Précédent",
        "next": "Suivant →",
        "page_of": "Page {p} sur {n}",
        "load_one_err": "Impossible de charger ce pays pour le moment.",
        "no_data": "Aucune donnée trouvée pour ce pays.",
        "fav_btn_add": "Ajouter aux favoris",
        "fav_btn_remove": "Retirer des favoris",
        "gmaps": "Ouvrir dans Google Maps ↗",
        "languages_lbl": "Langues",
        "currencies_lbl": "Devises",
        "timezones_lbl": "Fuseaux horaires",
        "independent": "Indépendant",
        "un_member": "Membre de l’ONU",
        "location": "Localisation",
        "borders": "Pays limitrophes",
        "compare_title": " Comparer des pays",
        "pick_up_to": "Choisissez jusqu’à 8 pays.",
        "popular": "Sélection populaire",
        "choose": "Choisir des pays…",
        "pick_two": "Sélectionnez au moins deux pays à comparer.",
        "density": "Densité",
        "density_title": "Densité de population (habitants / km²)",
        "fav_title": " Favoris",
        "fav_empty": "Aucun favori pour l’instant. Ajoutez un pays depuis Explorer.",
        "fav_session": "Les favoris ne sont conservés que pendant cette session du navigateur : ils sont perdus si vous actualisez ou fermez l’onglet.",
        "remove": "Retirer",
        "pop_short": "pop.",
        "trade_title": " Courants du commerce mondial",
        "tab_map": " Carte interactive",
        "tab_data": " Données",
        "map_caption": "Corridors commerciaux mondiaux, indicateurs FMI/Banque mondiale et événements historiques. Nécessite un accès à Internet (D3 et les polices sont chargés depuis un CDN). L’interface de la carte est disponible en anglais et en français ; certains noms d’événements historiques et descriptifs de sources restent en anglais.",
        "ind_over_time": "Indicateurs dans le temps",
        "countries": "Pays",
        "indicator": "Indicateur",
        "ind_gdp": "PIB (milliards US$)",
        "ind_x": "Exportations de biens et services (milliards US$)",
        "ind_m": "Importations de biens et services (milliards US$)",
        "year": "Année",
        "prelim": "Les chiffres de {year} sont provisoires. Les valeurs de Taïwan sont approximatives.",
        "choose_one": "Choisissez au moins un pays.",
        "top_partners": "Principaux partenaires commerciaux",
        "direction": "Sens",
        "dir_x": "Exportations vers",
        "dir_m": "Importations depuis",
        "partner": "Partenaire",
        "bilateral": "Les flux bilatéraux ne sont disponibles que pour les corridors présents dans le jeu de données.",
        "no_flow": "Aucune donnée pour {name} en {year} ({direction}).",
        "tab_sanc": " Sanctions et droits de douane",
        "sanc_intro": "Guerres tarifaires et sanctions présentes dans le jeu de données, avec les échanges des corridors concernés avant et après. Les titres et descriptions des événements sont en anglais.",
        "ev_type": "Type",
        "ev_tariff": "Droits de douane",
        "ev_sanctions": "Sanctions et conflits",
        "ev_corridors": "Corridors concernés (milliards US$)",
        "ev_route": "Corridor",
        "ev_before": "{y} (avant)",
        "ev_after": "{y} (après)",
        "ev_change": "Variation",
        "ev_none": "Aucun événement de ce type.",
    },
}

REGIONS_FR = {
    "Africa": "Afrique",
    "Americas": "Amériques",
    "Asia": "Asie",
    "Europe": "Europe",
    "Oceania": "Océanie",
    "Antarctic": "Antarctique",
}


def lang() -> str:
    return st.session_state.get("lang", "en")


def t(key: str, **kw) -> str:
    s = STRINGS[lang()].get(key) or STRINGS["en"].get(key, key)
    return s.format(**kw) if kw else s


def region_label(region: str) -> str:
    return REGIONS_FR.get(region, region) if lang() == "fr" else region


def country_name(c: dict) -> str:
    """Display name of a country record from load_countries()."""
    return (c.get("name_fr") or c["name"]) if lang() == "fr" else c["name"]


def sort_key(text: str) -> str:
    """Accent-insensitive, case-insensitive key (so 'Écosse' sorts under E)."""
    return "".join(
        ch for ch in unicodedata.normalize("NFD", text) if unicodedata.category(ch) != "Mn"
    ).lower()


def fmt_int(n: float) -> str:
    s = f"{int(n):,}"
    return s.replace(",", "\u202f") if lang() == "fr" else s
