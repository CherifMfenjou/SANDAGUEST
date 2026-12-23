#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pipeline ETL & Modélisation en Étoile Power BI — DNCM (MINFI Cameroun)
======================================================================
Transforme les sources brutes :
  - Source A : DonneÌ_es de la Brigarde.xlsx (onglet BD_BCOGM, 2 220 lignes)
  - Source B : Collecte d_information.xlsx (onglet Réponses au formulaire 1, 829 lignes)

Produit :
  - output_powerbi/csv/*.csv (UTF-8 avec BOM)
  - output_powerbi/DataModel_PowerBI_DNCM.xlsx (tables structurées nommées)
  - output/audit_qualite_dncm.md
  - output/table_anomalies.csv
  - output/matching_cm_inter_bases.csv
"""

from __future__ import annotations

import difflib
import glob
import os
import re
import unicodedata
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo
import pandas as pd

# =============================================================================
# 1. RÉFÉRENTIELS INSTITUTIONNELS CAMEROUN (DNCM / MINFI)
# =============================================================================

BASE_DIR = Path(__file__).resolve().parent.parent
OUT_PBI_DIR = BASE_DIR / "output_powerbi"
OUT_CSV_DIR = OUT_PBI_DIR / "csv"
OUT_AUDIT_DIR = BASE_DIR / "output"

NOISE_TOKENS = {
    "", "ras", "r.a.s", "r a s", "/", "//", "///", "////", ".", "..", "...",
    "-", "--", "---", "t'as", "t’as", "neant", "néant", "nan", "none", "null",
    "n/a", "na", "aucun", "aucune", "non", "option 1", "0", "00", "zero", "zéro",
}

NOISE_TEXT_ONLY = {
    "", "ras", "r.a.s", "r a s", "/", "//", "///", "////", ".", "..", "...",
    "-", "--", "---", "t'as", "t’as", "neant", "néant", "nan", "none", "null",
    "n/a", "na", "option 1",
}

REGIONS_REF: Dict[str, Dict[str, Any]] = {
    "ADAMAOUA": {
        "Region": "ADAMAOUA",
        "Code_ISO_Region": "CM-AD",
        "Region_Map_Query": "Adamawa, Cameroon",
        "Latitude_Region": 7.3167,
        "Longitude_Region": 13.5833,
    },
    "CENTRE": {
        "Region": "CENTRE",
        "Code_ISO_Region": "CM-CE",
        "Region_Map_Query": "Centre, Cameroon",
        "Latitude_Region": 3.8667,
        "Longitude_Region": 11.5167,
    },
    "EST": {
        "Region": "EST",
        "Code_ISO_Region": "CM-ES",
        "Region_Map_Query": "East, Cameroon",
        "Latitude_Region": 4.5833,
        "Longitude_Region": 13.6833,
    },
    "EXTREME-NORD": {
        "Region": "EXTRÊME-NORD",
        "Code_ISO_Region": "CM-EN",
        "Region_Map_Query": "Far North, Cameroon",
        "Latitude_Region": 10.5910,
        "Longitude_Region": 14.3159,
    },
    "LITTORAL": {
        "Region": "LITTORAL",
        "Code_ISO_Region": "CM-LT",
        "Region_Map_Query": "Littoral, Cameroon",
        "Latitude_Region": 4.0511,
        "Longitude_Region": 9.7679,
    },
    "NORD": {
        "Region": "NORD",
        "Code_ISO_Region": "CM-NO",
        "Region_Map_Query": "North, Cameroon",
        "Latitude_Region": 9.3014,
        "Longitude_Region": 13.3977,
    },
    "NORD-OUEST": {
        "Region": "NORD-OUEST",
        "Code_ISO_Region": "CM-NW",
        "Region_Map_Query": "North-West, Cameroon",
        "Latitude_Region": 5.9597,
        "Longitude_Region": 10.1460,
    },
    "OUEST": {
        "Region": "OUEST",
        "Code_ISO_Region": "CM-OU",
        "Region_Map_Query": "West, Cameroon",
        "Latitude_Region": 5.4778,
        "Longitude_Region": 10.4176,
    },
    "SUD": {
        "Region": "SUD",
        "Code_ISO_Region": "CM-SU",
        "Region_Map_Query": "South, Cameroon",
        "Latitude_Region": 2.9000,
        "Longitude_Region": 11.1500,
    },
    "SUD-OUEST": {
        "Region": "SUD-OUEST",
        "Code_ISO_Region": "CM-SW",
        "Region_Map_Query": "South-West, Cameroon",
        "Latitude_Region": 4.1527,
        "Longitude_Region": 9.2410,
    },
}

# Référentiel officiel des administrations (Sigle -> Libellé complet, Secteur)
STRUCTURES_REF: Dict[str, Tuple[str, str]] = {
    "MINFI": ("Ministère des Finances", "Finances & Économie"),
    "MINESEC": ("Ministère des Enseignements Secondaires", "Éducation & Recherche"),
    "MINEDUB": ("Ministère de l'Éducation de Base", "Éducation & Recherche"),
    "MINESUP": ("Ministère de l'Enseignement Supérieur", "Éducation & Recherche"),
    "MINRESI": ("Ministère de la Recherche Scientifique et de l'Innovation", "Éducation & Recherche"),
    "MINSANTE": ("Ministère de la Santé Publique", "Santé & Affaires Sociales"),
    "MINAS": ("Ministère des Affaires Sociales", "Santé & Affaires Sociales"),
    "MINPROFF": ("Ministère de la Promotion de la Femme et de la Famille", "Santé & Affaires Sociales"),
    "MINDDEVEL": ("Ministère de la Décentralisation et du Développement Local", "Administration Territoriale & CTD"),
    "MINAT": ("Ministère de l'Administration Territoriale", "Administration Territoriale & CTD"),
    "MINTP": ("Ministère des Travaux Publics", "Infrastructures & Transports"),
    "MINHDU": ("Ministère de l'Habitat et du Développement Urbain", "Infrastructures & Transports"),
    "MINTRANS": ("Ministère des Transports", "Infrastructures & Transports"),
    "MINEE": ("Ministère de l'Eau et de l'Énergie", "Infrastructures & Transports"),
    "MINMAP": ("Ministère des Marchés Publics", "Gouvernance & Souveraineté"),
    "MINJUSTICE": ("Ministère de la Justice", "Gouvernance & Souveraineté"),
    "MINDEF": ("Ministère de la Défense", "Gouvernance & Souveraineté"),
    "DGSN": ("Délégation Générale à la Sûreté Nationale", "Gouvernance & Souveraineté"),
    "MINFOPRA": ("Ministère de la Fonction Publique et de la Réforme Administrative", "Gouvernance & Souveraineté"),
    "MINREX": ("Ministère des Relations Extérieures", "Gouvernance & Souveraineté"),
    "PRC": ("Présidence de la République du Cameroun", "Gouvernance & Souveraineté"),
    "MINADER": ("Ministère de l'Agriculture et du Développement Rural", "Secteur Productif & Environnement"),
    "MINEPIA": ("Ministère de l'Élevage, des Pêches et des Industries Animales", "Secteur Productif & Environnement"),
    "MINFOF": ("Ministère des Forêts et de la Faune", "Secteur Productif & Environnement"),
    "MINEPDED": ("Ministère de l'Environnement, de la Protection de la Nature et du Développement Durable", "Secteur Productif & Environnement"),
    "MINMIDT": ("Ministère des Mines, de l'Industrie et du Développement Technologique", "Secteur Productif & Environnement"),
    "MINPMEESA": ("Ministère des Petites et Moyennes Entreprises, de l'Économie Sociale et de l'Artisanat", "Finances & Économie"),
    "MINEPAT": ("Ministère de l'Économie, de la Planification et de l'Aménagement du Territoire", "Finances & Économie"),
    "MINCOMMERCE": ("Ministère du Commerce", "Finances & Économie"),
    "MINDCAF": ("Ministère des Domaines, du Cadastre et des Affaires Foncières", "Finances & Économie"),
    "MINEFOP": ("Ministère de l'Emploi et de la Formation Professionnelle", "Emploi, Jeunesse & Culture"),
    "MINTSS": ("Ministère du Travail et de la Sécurité Sociale", "Emploi, Jeunesse & Culture"),
    "MINJEC": ("Ministère de la Jeunesse et de l'Éducation Civique", "Emploi, Jeunesse & Culture"),
    "MINSEP": ("Ministère des Sports et de l'Éducation Physique", "Emploi, Jeunesse & Culture"),
    "MINAC": ("Ministère des Arts et de la Culture", "Emploi, Jeunesse & Culture"),
    "MINTOUL": ("Ministère du Tourisme et des Loisirs", "Emploi, Jeunesse & Culture"),
    "MINCOM": ("Ministère de la Communication", "Communication & Numérique"),
    "MINPOSTEL": ("Ministère des Postes et Télécommunications", "Communication & Numérique"),
    # Établissements Publics / Institutions / CTD
    "UYI": ("Université de Yaoundé I", "Éducation & Recherche"),
    "UYII": ("Université de Yaoundé II", "Éducation & Recherche"),
    "ENS": ("École Normale Supérieure", "Éducation & Recherche"),
    "ENSTP": ("École Nationale Supérieure des Travaux Publics", "Éducation & Recherche"),
    "ISPM": ("Institut Supérieur des Pêches Maritimes", "Éducation & Recherche"),
    "OBC": ("Office du Baccalauréat du Cameroun", "Éducation & Recherche"),
    "HGOPY": ("Hôpital Gynéco-Obstétrique et Pédiatrique de Yaoundé", "Santé & Affaires Sociales"),
    "CURY": ("Centre des Urgences de Yaoundé", "Santé & Affaires Sociales"),
    "CAA": ("Caisse Autonome d'Amortissement", "Finances & Économie"),
    "INS": ("Institut National de la Statistique", "Finances & Économie"),
    "ANOR": ("Agence des Normes et de la Qualité", "Secteur Productif & Environnement"),
    "CENEEMA": ("Centre National d'Études et d'Expérimentation du Machinisme Agricole", "Secteur Productif & Environnement"),
    "IRGM": ("Institut de Recherches Géologiques et Minières", "Éducation & Recherche"),
    "IRAD": ("Institut de Recherche Agricole pour le Développement", "Éducation & Recherche"),
    "ANAFOR": ("Agence Nationale d'Appui au Développement Forestier", "Secteur Productif & Environnement"),
    "MIPROMALO": ("Mission de Promotion des Matériaux Locaux", "Éducation & Recherche"),
    "BUNEC": ("Bureau National de l'État Civil", "Administration Territoriale & CTD"),
    "CCAA": ("Autorité Aéronautique du Cameroun", "Infrastructures & Transports"),
    "CTD": ("Collectivités Territoriales Décentralisées", "Administration Territoriale & CTD"),
    "EPA": ("Établissement Public Administratif", "Établissements Publics"),
}

# Alias (variantes Source A et libellés complets Source B -> Sigle canonique)
STRUCTURE_ALIASES: Dict[str, str] = {
    "MINDUH": "MINHDU",
    "MINMITD": "MINMIDT",
    "MINTOURL": "MINTOUL",
    "MINFORPA": "MINFOPRA",
    "MINPROF": "MINPROFF",
    "MINDUB": "MINEDUB",
    "MINSEC": "MINESEC",
    "OBC": "OBC",
    "ОВС": "OBC",  # Homoglyphe cyrillique présent dans Source A
    "MINDDEVEL(AGENT COMMUNAL)": "MINDDEVEL",
    "MINISTERE DES FINANCES": "MINFI",
    "MINISTERE DE L EDUCATION DE BASE": "MINEDUB",
    "MINISTERE DES ENSEIGNEMENTS SECONDAIRES": "MINESEC",
    "MINISTERE DE LA DECENTRALISATION ET DU DEVELOPPEMENT LOCAL": "MINDDEVEL",
    "MINISTERE DE LA DEFENSE": "MINDEF",
    "MINISTERE DE L ENSEIGNEMENT SUPERIEUR": "MINESUP",
    "MINISTERE DE LA SANTE PUBLIQUE": "MINSANTE",
    "COLLECTIVITES TERRITORIALES DECENTRALISEES": "CTD",
    "MINISTERE DE L AGRICULTURE ET DU DEVELOPPEMENT RURAL": "MINADER",
    "MINISTERE DE L ADMINISTRATION TERRITORIALE": "MINAT",
    "MINISTERE DE LA JUSTICE GARDE DES SCEAUX": "MINJUSTICE",
    "MINISTERE DES SPORTS ET DE L EDUCATION PHYSIQUE": "MINSEP",
    "MINISTERE DE LA JEUNESSE ET DE L EDUCATION CIVIQUE": "MINJEC",
    "MINISTERE DES TRAVAUX PUBLICS": "MINTP",
    "MINISTERE DE L EAU ET DE L ENERGIE": "MINEE",
    "MINISTERE DE L ECONOMIE DE LA PLANIFICATION ET DE L AMENAGEMENT DU TERRITOIRE": "MINEPAT",
    "MINISTERE DE L EMPLOI ET DE LA FORMATION PROFESSIONNELLE": "MINEFOP",
    "MINISTERE DU COMMERCE": "MINCOMMERCE",
    "MINISTERE DU DEVELOPPEMENT URBAIN ET DE L HABITAT": "MINHDU",
    "MINISTERE DE LA FONCTION PUBLIQUE ET DE LA REFORME ADMINISTRATIVE": "MINFOPRA",
    "MINISTERE DES AFFAIRES SOCIALES": "MINAS",
    "MINISTERE DU TOURISME ET DES LOISIRS": "MINTOUL",
    "MINISTERE DES MARCHES PUBLICS": "MINMAP",
    "ETABLISSEMENT PUBLIC ADMINISTRATIF": "EPA",
    "MINISTERE DES PETITES ET MOYENNES ENTREPRISES DE L ECONOMIE SOCIALE ET DE L ARTISANAT": "MINPMEESA",
    "DELEGATION GENERALE A LA SURETE NATIONALE": "DGSN",
    "MINISTERE DES FORETS ET DE LA FAUNE": "MINFOF",
    "MINISTERE DE L ELEVAGE DES PECHES ET DES INDUSTRIES ANIMALES": "MINEPIA",
    "MINISTERE DE LA RECHERCHE SCIENTIFIQUE ET DE L INNOVATION": "MINRESI",
    "MINISTERE DES MINES DE L INDUSTRIE ET DU DEVELOPPEMENT TECHNOLOGIQUE": "MINMIDT",
    "MINISTERE DE LA PROMOTION DE LA FEMME ET DE LA FAMILLE": "MINPROFF",
    "MINISTERE DE L ENVIRONNEMENT DE LA PROTECTION DE LA NATURE ET DU DEVELOPPEMENT DURABLE": "MINEPDED",
    "MINISTERE DES POSTES ET TELECOMMUNICATIONS": "MINPOSTEL",
    "MINISTERE DE LA COMMUNICATION": "MINCOM",
    "MINISTERE DU TRAVAIL ET DE LA SECURITE SOCIALE": "MINTSS",
    "MINISTERE DES RELATIONS EXTERIEURES": "MINREX",
    "AUTORITE AERONAUTIQUE DU CAMEROUN": "CCAA",
    "PRESIDENCE DE LA REPUBLIQUE DU CAMEROUN": "PRC",
    "PRESIDENCE DE LA REPUBLIQUE": "PRC",
    "MINISTERE DES TRANSPORTS": "MINTRANS",
    "MINISTERE DES DOMAINES DU CADASTRE ET DES AFFAIRES FONCIERES": "MINDCAF",
}

FRENCH_NUMBERS = {
    "zero": 0, "zéro": 0, "aucun": 0, "aucune": 0, "neant": 0, "néant": 0,
    "un": 1, "une": 1, "deux": 2, "trois": 3, "quatre": 4, "cinq": 5,
    "six": 6, "sept": 7, "huit": 8, "neuf": 9, "dix": 10, "onze": 11,
    "douze": 12, "treize": 13, "quatorze": 14, "quinze": 15, "seize": 16,
    "dix-sept": 17, "dix-huit": 18, "dix-neuf": 19, "vingt": 20,
}

# =============================================================================
# 2. FONCTIONS UTILITAIRES DE NETTOYAGE ET NORMALISATION
# =============================================================================


def strip_accents(text: str) -> str:
    return unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")


def clean_str(val: Any, treat_aucun_as_null: bool = False) -> Optional[str]:
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return None
    s = str(val).replace("\u00a0", " ").strip()
    s = re.sub(r"[ \t]+", " ", s)
    low = strip_accents(s).lower().strip()
    if treat_aucun_as_null:
        if low in NOISE_TOKENS:
            return None
    else:
        if low in NOISE_TEXT_ONLY:
            return None
    return s if s else None


def normalize_key(val: Any) -> Optional[str]:
    s = clean_str(val, treat_aucun_as_null=True)
    if not s:
        return None
    s = strip_accents(s).upper()
    s = re.sub(r"[^A-Z0-9\s]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s if s else None


def normalize_phone(val: Any) -> Optional[str]:
    s = clean_str(val, treat_aucun_as_null=True)
    if not s:
        return None
    # Cherche un motif téléphonique camerounais (9 chiffres commençant par 6 ou 2)
    digits_groups = re.findall(r"(?:\+?237[\s\-\.]?)?([62](?:[\s\-\.]?\d){8})", s)
    if digits_groups:
        cleaned = re.sub(r"\D", "", digits_groups[0])
        if len(cleaned) == 9:
            return cleaned
    digits = re.sub(r"\D", "", s)
    m = re.findall(r"(?:237)?([62]\d{8})", digits)
    return m[0] if m else None


def normalize_region(val: Any) -> Dict[str, Any]:
    s = clean_str(val, treat_aucun_as_null=True)
    if not s:
        return {
            "Region": "Non renseigné",
            "Code_ISO_Region": "CM-NA",
            "Region_Map_Query": "Cameroon",
            "Latitude_Region": np.nan,
            "Longitude_Region": np.nan,
        }
    key = strip_accents(s).upper().strip()
    key = re.sub(r"\s+", "-", key)
    if key in REGIONS_REF:
        return REGIONS_REF[key]
    for rk, rv in REGIONS_REF.items():
        if rk.replace("-", "") == key.replace("-", ""):
            return rv
    return {
        "Region": s.upper(),
        "Code_ISO_Region": "CM-NA",
        "Region_Map_Query": f"{s}, Cameroon",
        "Latitude_Region": np.nan,
        "Longitude_Region": np.nan,
    }


def normalize_type_structure(val: Any, is_source_b: bool = False) -> str:
    s = clean_str(val, treat_aucun_as_null=True)
    if not s:
        return "Non renseigné"
    low = strip_accents(s).lower()
    if is_source_b and "," in s:
        parts = [p.strip() for p in s.split(",") if p.strip()]
        if len(parts) > 1:
            if any("projet" in strip_accents(p).lower() or "programme" in strip_accents(p).lower() for p in parts):
                return "Projet / Programme (Multi-services)"
            return "Multi-services (Recensement)"
    if "projet" in low or "programme" in low:
        return "Projet / Programme"
    if "central" in low:
        return "Service Central"
    if "deconcentre" in low:
        return "Service Déconcentré"
    if "etablissement" in low or "ep" == low:
        return "Établissement Public"
    if "collectivite" in low or "ctd" in low:
        return "Collectivité Territoriale Décentralisée"
    return s


def normalize_structure(val: Any) -> Tuple[str, str, str]:
    """Retourne (Sigle_Structure, Libelle_Complet_Administration, Secteur_Ministeriel)."""
    s = clean_str(val, treat_aucun_as_null=True)
    if not s:
        return ("Non renseigné", "Non renseigné", "Non renseigné")
    raw_up = s.strip().upper()
    if raw_up in STRUCTURE_ALIASES:
        sigle = STRUCTURE_ALIASES[raw_up]
    else:
        key = normalize_key(s) or raw_up
        if key in STRUCTURE_ALIASES:
            sigle = STRUCTURE_ALIASES[key]
        elif key in STRUCTURES_REF:
            sigle = key
        else:
            sigle = raw_up
    if sigle in STRUCTURES_REF:
        lib, sec = STRUCTURES_REF[sigle]
        return (sigle, lib, sec)
    return (sigle, s, "Autre / Non classé")


def normalize_categorie_poste(val: Any) -> str:
    s = clean_str(val, treat_aucun_as_null=True)
    if not s:
        return "Non renseigné"
    low = strip_accents(s).lower()
    if any(k in low for k in ["delegation departementale", "dd ", "dd-", "dd/", "dd."]):
        return "Délégation Départementale"
    if any(k in low for k in ["delegation regionale", "dr ", "dr-", "dr/", "dr."]):
        return "Délégation Régionale"
    if any(k in low for k in ["delegation d'arrondissement", "delegation d'arrodissement", "delegation arrondissement"]):
        return "Délégation d'Arrondissement"
    if any(k in low for k in ["lycee", "ces", "cetic", "cetif", "ecole normale", "eni", "enieg", "eniet", "college", "ecole publique", "sar/sm", "sar"]):
        return "Lycée / CES / CETIC / Établissement Scolaire"
    if any(k in low for k in ["commune", "communaute urbaine", "mairie", "ctd"]):
        return "Commune / Communauté Urbaine"
    if any(k in low for k in ["hopital", "centre de sante", "csi", "cma", "district de sante", "centre medical", "infirmerie", "clinique"]):
        return "Hôpital / CMA / CSI / Formation Sanitaire"
    if any(k in low for k in ["prison", "penitentiaire"]):
        return "Prison / Établissement Pénitentiaire"
    if any(k in low for k in ["universite", "faculte", "institut universitaire", "iut", "ens", "enstp", "grande ecole", "rectorat"]):
        return "Université / Faculté / Grande École"
    if any(k in low for k in ["inspection", "iaeb"]):
        return "Inspection / Contrôle / IAEB"
    if any(k in low for k in ["cabinet", "secretariat general", "secretariat particulier", "conseille", "conseiller technique", "direction", "sous direction", "sous-direction", "division", "cellule", "commission", "service central"]):
        return "Direction Centrale / Cabinet / Cellule"
    if any(k in low for k in ["commissariat", "brigade", "gendarmerie", "police", "legion", "region militaire", "bataillon"]):
        return "Sécurité / Défense (Police / Gendarmerie / Armée)"
    if any(k in low for k in ["tribunal", "cour d'appel", "parquet", "greffe"]):
        return "Juridiction / Tribunal / Cour"
    if any(k in low for k in ["poste agricole", "poste forestier", "poste de controle", "centre zootechnique", "secteur"]):
        return "Poste Technique / Secteur Opérationnel"
    if any(k in low for k in ["prefecture", "sous-prefecture", "sous prefecture", "gouverneur", "services du gouverneur"]):
        return "Préfecture / Sous-Préfecture / Gouvernorat"
    return "Autre Poste de Comptabilité-Matières"


def parse_int_french(val: Any) -> Optional[int]:
    s = clean_str(val, treat_aucun_as_null=False)
    if not s:
        return None
    low = strip_accents(s).lower().strip()
    if low in ("ras", "r.a.s", "/", "//", "-", ".", "n/a", "na"):
        return None
    if low in ("aucun", "aucune", "zero", "neant"):
        return 0
    # Cherche un nombre entier dans la chaîne
    m = re.search(r"\d+", s)
    if m:
        num = int(m.group(0))
        if num <= 80:  # garde-fou
            return num
    for word, num in FRENCH_NUMBERS.items():
        if re.search(rf"\b{re.escape(strip_accents(word))}\b", low):
            return num
    return None


def parse_anciennete_annees(val: Any) -> Optional[int]:
    s = clean_str(val, treat_aucun_as_null=False)
    if not s:
        return None
    low = strip_accents(s).lower().strip()
    if low in ("ras", "r.a.s", "/", "//", "-", ".", "n/a", "na", "neant", "aucun", "aucune"):
        return None
    # Cas en mois uniquement (ex: "6 mois", "08 mois") -> 0 an
    if "mois" in low and "an" not in low:
        m = re.search(r"\d+", low)
        if m:
            mois = int(m.group(0))
            return int(round(mois / 12.0))
    # Cas année d'entrée (ex: "2018")
    m_year = re.search(r"\b(19[89]\d|20[012]\d)\b", low)
    if m_year:
        yr = int(m_year.group(1))
        if 1980 <= yr <= 2026:
            return max(0, 2025 - yr)
    m = re.search(r"\d+", low)
    if m:
        val_int = int(m.group(0))
        if 0 <= val_int <= 50:
            return val_int
    return None


def tranche_anciennete(ans: Optional[int]) -> str:
    if ans is None or pd.isna(ans):
        return "Non renseigné"
    a = int(ans)
    if a < 2:
        return "< 2 ans"
    if a <= 5:
        return "2-5 ans"
    if a <= 10:
        return "6-10 ans"
    return "> 10 ans"


def tranche_cumul_info(n: int) -> Tuple[str, int, str]:
    """Retourne (Tranche_Cumul, Tri_Tranche_Cumul, Niveau_Risque_Cumul)."""
    if n <= 0:
        return ("Aucun poste contrôlé (Recensement)", 0, "Non applicable")
    if n == 1:
        return ("1 poste", 1, "Normal")
    if 2 <= n <= 4:
        return ("2 à 4 postes", 2, "Modéré")
    if 5 <= n <= 9:
        return ("5 à 9 postes", 3, "Élevé")
    if 10 <= n <= 14:
        return ("10 à 14 postes", 4, "Critique (>= 10 postes)")
    if 15 <= n <= 19:
        return ("15 à 19 postes", 5, "Critique (>= 10 postes)")
    return ("20 postes et plus", 6, "Critique (>= 10 postes)")


# =============================================================================
# 3. PARSEUR MULTI-POSTES SOURCE B (UNNESTING AUTOMATIQUE)
# =============================================================================


def parse_multi_postes(raw_text: Any, nb_declares: Optional[int] = None) -> List[Dict[str, Any]]:
    """
    Éclate une cellule multi-postes Google Forms en une liste ordonnée de postes.
    Gère :
      - Recollement des césures de mots (ex: 'DEPART\\nEMENTALE')
      - Préfixes numérotés : '1-', '01-', '1.', '1)', '1/', '1°'
      - Séparateurs '\\n', ';'
      - Nettoyage du bruit ('Aucun', 'RAS', '/')
    """
    if raw_text is None or (isinstance(raw_text, float) and np.isnan(raw_text)):
        return []
    text = str(raw_text).replace("\r\n", "\n").replace("\r", "\n").strip()
    low_all = strip_accents(text).lower().strip()
    if low_all in NOISE_TOKENS or low_all in ("neant", "aucun poste", "pas de poste"):
        return []

    # 1. Recollement des mots coupés sur deux lignes (ex: "DEPART\nEMENTALE" ou "DELEGATION-\nDEPARTEMENTALE")
    # Si une ligne se termine par un tiret suivi d'une lettre sans espace/numéro, on recolle
    text = re.sub(r"([A-Za-zÀ-ÿ])-\s*\n\s*([a-zà-ÿA-ZÀ-ÿ])", r"\1\2", text)
    # Si une ligne se termine par un fragment de mot et la ligne suivante ne commence pas par un numéro/puce
    lines_raw = [ln.strip() for ln in text.split("\n") if ln.strip()]
    merged_lines: List[str] = []
    num_prefix_re = re.compile(r"^(?:0?\d{1,2})\s*[-.)/°:]\s*")
    bullet_re = re.compile(r"^[-•*▪]\s+")

    for ln in lines_raw:
        if (
            merged_lines
            and not num_prefix_re.match(ln)
            and not bullet_re.match(ln)
            and not merged_lines[-1].endswith((";", ".", ","))
            and (
                len(merged_lines[-1].split()) == 1
                or (len(ln) < 20 and ln[0].islower())
                or re.search(r"\b(de|du|des|d'|de l'|la|le|les|et|à|au|aux|pour|en)$", merged_lines[-1].lower())
            )
        ):
            # Recollement mot coupé vs continuation de phrase
            if len(merged_lines[-1]) >= 3 and merged_lines[-1][-1].isalpha() and ln[0].isalpha() and not merged_lines[-1].endswith(" "):
                if merged_lines[-1].isupper() and ln.isupper() and len(ln.split()[0]) <= 10 and not any(
                    ln.startswith(w) for w in ("DE ", "DU ", "DES ", "LA ", "LE ", "LES ", "LYCEE", "CES", "CETIC", "COMMUNE", "DR", "DD")
                ):
                    merged_lines[-1] = merged_lines[-1] + ln
                else:
                    merged_lines[-1] = merged_lines[-1] + " " + ln
            else:
                merged_lines[-1] = merged_lines[-1] + " " + ln
        else:
            merged_lines.append(ln)

    text_clean = "\n".join(merged_lines)

    # 2. Découpage par numéros inline (ex: "1- Poste A 2- Poste B" sur une même ligne)
    text_clean = re.sub(r"(?<!^)(?<!\n)\s+(?=(?:0?[1-9]|[1-4]\d)\s*[-.)/°]\s*[A-Za-zÀ-ÿ])", "\n", text_clean)

    # 3. Découpage par sauts de ligne puis par point-virgule
    chunks: List[str] = []
    for ln in text_clean.split("\n"):
        ln = ln.strip()
        if not ln:
            continue
        if ";" in ln:
            sub = [p.strip() for p in ln.split(";") if p.strip()]
            chunks.extend(sub)
        else:
            chunks.append(ln)

    # 4. Si 1 seul bloc mais plusieurs postes déclarés (> 1) et présence de virgules séparant des entités
    if len(chunks) == 1 and nb_declares and nb_declares > 1:
        if "," in chunks[0]:
            cand = [p.strip() for p in chunks[0].split(",") if len(p.strip()) >= 4]
            if len(cand) >= 2:
                chunks = cand

    # 5. Nettoyage final des préfixes numérotés et ponctuation résiduelle
    postes: List[Dict[str, Any]] = []
    for idx, ch in enumerate(chunks, start=1):
        p = num_prefix_re.sub("", ch)
        p = bullet_re.sub("", p)
        p = p.strip(" ;.,-:")
        p = re.sub(r"\s+", " ", p).strip()
        if not p or strip_accents(p).lower() in NOISE_TOKENS:
            continue
        postes.append({
            "Rang_Poste": len(postes) + 1,
            "Intitule_Poste_Extrait": p,
        })

    # Évaluation de la confiance d'extraction
    n_ext = len(postes)
    if nb_declares is None:
        conf = "Moyenne (Nb déclaré absent)"
    elif n_ext == nb_declares:
        conf = "Élevée (Exact)"
    elif abs(n_ext - nb_declares) == 1:
        conf = "Moyenne (Écart ±1)"
    else:
        conf = "À vérifier (Écart > 1)"

    for item in postes:
        item["Confiance_Extraction"] = conf

    return postes


# =============================================================================
# 4. DÉTECTION DYNAMIQUE DES FICHIERS SOURCES
# =============================================================================


def find_source_file(base_dir: Path, keyword: str) -> Path:
    candidates = sorted(glob.glob(str(base_dir / "*.xlsx")))
    for path_str in candidates:
        fname = os.path.basename(path_str)
        norm_nfc = strip_accents(unicodedata.normalize("NFC", fname)).lower()
        norm_nfd = strip_accents(unicodedata.normalize("NFD", fname)).lower()
        if keyword.lower() in norm_nfc or keyword.lower() in norm_nfd:
            return Path(path_str)
    raise FileNotFoundError(f"Fichier source contenant '{keyword}' introuvable dans {base_dir}")


# =============================================================================
# 5. PIPELINE PRINCIPAL ETL
# =============================================================================


def run_etl() -> Dict[str, Any]:
    OUT_CSV_DIR.mkdir(parents=True, exist_ok=True)
    OUT_AUDIT_DIR.mkdir(parents=True, exist_ok=True)

    file_a = find_source_file(BASE_DIR, "brigarde")
    file_b = find_source_file(BASE_DIR, "collecte")

    df_a_raw = pd.read_excel(file_a, sheet_name="BD_BCOGM", dtype=str)
    df_b_raw = pd.read_excel(file_b, sheet_name="Réponses au formulaire 1", dtype=str)

    # Nettoyage systématique des en-têtes
    df_a_raw.columns = [str(c).strip() for c in df_a_raw.columns]
    df_b_raw.columns = [str(c).strip() for c in df_b_raw.columns]

    n_rows_a_raw = len(df_a_raw)
    n_rows_b_raw = len(df_b_raw)

    # -------------------------------------------------------------------------
    # A. PRÉTRAITEMENT SOURCE A (BD_BCOGM)
    # -------------------------------------------------------------------------
    df_a = df_a_raw.copy()
    df_a["row_id_brigade"] = np.arange(1, len(df_a) + 1)

    # Localisation
    reg_a = df_a["Région"].apply(normalize_region)
    df_a["Region"] = reg_a.apply(lambda d: d["Region"])
    df_a["Code_ISO_Region"] = reg_a.apply(lambda d: d["Code_ISO_Region"])
    df_a["Region_Map_Query"] = reg_a.apply(lambda d: d["Region_Map_Query"])
    df_a["Latitude_Region"] = reg_a.apply(lambda d: d["Latitude_Region"])
    df_a["Longitude_Region"] = reg_a.apply(lambda d: d["Longitude_Region"])
    df_a["Departement"] = df_a["Département"].apply(lambda x: clean_str(x, True) or "Non renseigné")
    df_a["Arrondissement"] = df_a["Arrondissement"].apply(lambda x: clean_str(x, True) or "Non renseigné")
    df_a["Lieu_Clean"] = df_a["Lieu"].apply(lambda x: clean_str(x, True) or "Non renseigné")

    # Structure
    struct_a = df_a["Nom de la Structure"].apply(normalize_structure)
    df_a["Sigle_Structure"] = struct_a.apply(lambda t: t[0])
    df_a["Libelle_Complet_Administration"] = struct_a.apply(lambda t: t[1])
    df_a["Secteur_Ministeriel"] = struct_a.apply(lambda t: t[2])
    df_a["Type_Structure_Canonique"] = df_a["Type de Structure"].apply(lambda x: normalize_type_structure(x, False))

    # Poste & Type de poste
    df_a["Poste_Gestion_Complet"] = df_a["Poste de gestion contrôlé (en toute lettre)"].apply(lambda x: clean_str(x, False) or "Non renseigné")
    df_a["Categorie_Poste_Normalisee"] = df_a["Poste de comptabilité-matières"].apply(normalize_categorie_poste)

    # Ordonnateur
    df_a["Nom_Ordonnateur_Clean"] = df_a["Noms et Prénoms (ordonnateur)"].apply(lambda x: clean_str(x, True) or "Non renseigné")
    df_a["ord_key"] = df_a["Nom_Ordonnateur_Clean"].apply(lambda x: None if x == "Non renseigné" else normalize_key(x))
    df_a["Matricule_Normalise"] = df_a["Matricule"].apply(lambda x: clean_str(x, True) or "Non renseigné")
    df_a["Qualite_Fonction_Normalisee"] = df_a["Qualité / Fonction"].apply(lambda x: clean_str(x, True) or "Non renseigné")
    df_a["Telephone_Ordonnateur"] = df_a["Contact télephone"].apply(normalize_phone)

    # Comptable-matières (clé + détection vacance)
    df_a["cm_nom_raw"] = df_a["Noms et Prénoms (comptable-matières)"]
    df_a["cm_key"] = df_a["cm_nom_raw"].apply(normalize_key)
    df_a["cm_phone"] = df_a["Contact téléphonique"].apply(normalize_phone)

    autres_low = df_a["Autres (à préciser)"].fillna("").apply(lambda x: strip_accents(str(x)).lower())
    mention_vacant = autres_low.str.contains(
        r"pas de comptable|non designe|pas designe|sans comptable", regex=True
    )
    df_a["Est_Poste_Vacant"] = df_a["cm_key"].isna() | mention_vacant
    # Si le poste est déclaré explicitement vacant dans Autres malgré un nom saisi (ex: intérimaire/erreur),
    # on conserve la trace dans l'audit mais on marque bien Est_Poste_Vacant = True.
    df_a["Commentaire_Autres_Nettoye"] = df_a["Autres (à préciser)"].apply(lambda x: clean_str(x, False))

    # Actes réglementaires (décomposition de la colonne Comptable-matières)
    actes_raw = df_a["Comptable-matières"].fillna("").apply(lambda x: strip_accents(str(x)).lower())
    df_a["A_Acte_Nomination"] = actes_raw.str.contains("nomination")
    df_a["A_Acte_Designation"] = actes_raw.str.contains("designation")
    df_a["A_Fiche_Accreditation"] = actes_raw.str.contains("accreditation")
    df_a["A_PV_Passation"] = actes_raw.str.contains("passation")

    def calc_statut_conformite(row: pd.Series) -> str:
        nom = bool(row["A_Acte_Nomination"])
        des = bool(row["A_Acte_Designation"])
        acc = bool(row["A_Fiche_Accreditation"])
        pv = bool(row["A_PV_Passation"])
        if nom and acc:
            return "Conforme complet"
        if nom or acc or pv:
            return "Partiellement conforme"
        if des:
            return "Désignation simple"
        return "Irrégulier / Sans acte"

    df_a["Statut_Conformite_DNCM"] = df_a.apply(calc_statut_conformite, axis=1)

    # Formation & Détection incohérence Diplôme vs École
    def norm_diplome(v: Any) -> str:
        s = clean_str(v, False)
        if not s:
            return "Aucun"
        u = strip_accents(s).upper()
        if "CFCM" in u:
            return "CFCM"
        if "ENAM" in u:
            return "ENAM"
        if "AUTRE" in u:
            return "Autre"
        if "AUCUN" in u:
            return "Aucun"
        return "Autre"

    def norm_ecole_a(v: Any) -> Optional[str]:
        s = clean_str(v, False)
        if not s:
            return None
        u = strip_accents(s).upper()
        if u in ("CFCM", "CENTRE DE FORMATION DE LA COMPTABILITE-MATIERES"):
            return "CFCM"
        if u == "ENAM":
            return "ENAM"
        if u in ("AUTRE", "AUTRES"):
            return "Autre"
        if u in ("AUCUN", "AUCUNE") or "NON FORME" in u:
            return "Aucun"
        return None  # Bruit ou arrêtés saisis dans la mauvaise colonne

    df_a["Diplome_Clean"] = df_a["Diplôme obtenu"].apply(norm_diplome)
    df_a["Ecole_Clean"] = df_a["Ecole/Institut de formation"].apply(norm_ecole_a)

    def check_incoherence_formation(row: pd.Series) -> bool:
        d = row["Diplome_Clean"]
        e = row["Ecole_Clean"]
        if e is None:
            return False
        if d == "Aucun" and e in ("CFCM", "ENAM"):
            return True
        if d == "CFCM" and e in ("ENAM", "Aucun", "Autre"):
            return True
        if d == "ENAM" and e in ("CFCM", "Aucun", "Autre"):
            return True
        if d == "Autre" and e in ("CFCM", "ENAM", "Aucun"):
            return True
        return False

    df_a["Alerte_Incoherence_Formation"] = df_a.apply(check_incoherence_formation, axis=1)
    df_a["Institution_Formation_Consolidee"] = df_a.apply(
        lambda r: r["Diplome_Clean"] if r["Diplome_Clean"] in ("CFCM", "ENAM", "Autre") else (r["Ecole_Clean"] or "Aucun"),
        axis=1,
    )
    df_a["Est_Forme_Row"] = df_a["Institution_Formation_Consolidee"].isin(["CFCM", "ENAM", "Autre"])

    # Stats dédoublonnage & cumul statique vs réel sur Source A
    raw_cm_unique_a = int(df_a["cm_nom_raw"].dropna().nunique())
    norm_cm_unique_a = int(df_a["cm_key"].dropna().nunique())
    faux_doublons_a = raw_cm_unique_a - norm_cm_unique_a

    # Cumul réel par cm_key (sur lignes non vacantes avec cm_key non nul)
    valid_cm_rows_a = df_a[df_a["cm_key"].notna()].copy()
    real_counts_a = valid_cm_rows_a.groupby("cm_key").size()
    df_a["Nb_Postes_Reels_CM"] = df_a["cm_key"].map(real_counts_a).fillna(0).astype(int)
    df_a["Static_Nb_Postes"] = pd.to_numeric(df_a["Nbre de poste occupés"], errors="coerce")

    agents_static_err = (
        valid_cm_rows_a.assign(
            real_cnt=valid_cm_rows_a["cm_key"].map(real_counts_a),
            static_cnt=pd.to_numeric(valid_cm_rows_a["Nbre de poste occupés"], errors="coerce"),
        )
        .groupby("cm_key")
        .apply(lambda g: bool((g["static_cnt"] != g["real_cnt"]).any()), include_groups=False)
    )
    nb_agents_cumul_fausse = int(agents_static_err.sum())

    # -------------------------------------------------------------------------
    # B. PRÉTRAITEMENT SOURCE B (COLLECTE D'INFORMATION RH)
    # -------------------------------------------------------------------------
    df_b = df_b_raw.copy()
    df_b["row_id_recensement"] = np.arange(1, len(df_b) + 1)

    reg_b = df_b["REGION"].apply(normalize_region)
    df_b["Region"] = reg_b.apply(lambda d: d["Region"])
    df_b["Code_ISO_Region"] = reg_b.apply(lambda d: d["Code_ISO_Region"])
    df_b["Region_Map_Query"] = reg_b.apply(lambda d: d["Region_Map_Query"])
    df_b["Latitude_Region"] = reg_b.apply(lambda d: d["Latitude_Region"])
    df_b["Longitude_Region"] = reg_b.apply(lambda d: d["Longitude_Region"])

    struct_b = df_b["Administration d'origine"].apply(normalize_structure)
    df_b["Sigle_Structure"] = struct_b.apply(lambda t: t[0])
    df_b["Libelle_Complet_Administration"] = struct_b.apply(lambda t: t[1])
    df_b["Secteur_Ministeriel"] = struct_b.apply(lambda t: t[2])
    df_b["Type_Structure_Canonique"] = df_b["Types de sevirce"].apply(lambda x: normalize_type_structure(x, True))

    df_b["cm_nom_raw"] = df_b["Noms et Prénoms (Comptable-Matières)"]
    df_b["cm_key"] = df_b["cm_nom_raw"].apply(normalize_key)
    df_b["cm_phone"] = df_b["Téléphone/Adresse e-mail"].apply(normalize_phone)
    df_b["Sexe_Clean"] = df_b["Sexe"].apply(lambda x: "Féminin" if str(x).strip().lower().startswith("f") else ("Masculin" if str(x).strip().lower().startswith("m") else "Non renseigné"))
    df_b["Langue_Clean"] = df_b["Langue d'expression"].apply(lambda x: "Français" if str(x).strip().lower().startswith("f") else ("Anglais" if str(x).strip().lower().startswith("a") else "Non renseigné"))
    df_b["Position_Clean"] = df_b["Position"].apply(lambda x: "Retraité" if "retrait" in strip_accents(str(x)).lower() else ("Actif" if "actif" in str(x).lower() else "Non renseigné"))
    df_b["Anciennete_Annees"] = df_b["Ancienneté au poste"].apply(parse_anciennete_annees)
    df_b["Tranche_Anciennete"] = df_b["Anciennete_Annees"].apply(tranche_anciennete)
    df_b["Nb_Postes_Declares"] = df_b["Nombre de poste(s) occupé(s)"].apply(parse_int_french)
    df_b["Est_Forme_B"] = df_b["Comptable-matières"].apply(lambda x: strip_accents(str(x)).lower().strip() == "forme")

    def norm_ecole_b(v: Any) -> str:
        s = strip_accents(str(v or "")).lower().strip()
        if "centre de formation" in s or "cfcm" in s:
            return "CFCM"
        if "enam" in s:
            return "ENAM"
        if "autre" in s:
            return "Autre"
        return "Aucun"

    df_b["Ecole_Clean_B"] = df_b["Ecole/Institut de formation"].apply(norm_ecole_b)
    df_b["Lien_Pieces_Justificatives"] = df_b["Bien vouloir joindre les photocopies des piéces solicitées"].apply(lambda x: clean_str(x, True))

    col_postes_b = "Bien vouloir lister les postes occupés suivant l'ordre des références"
    raw_cm_unique_b = int(df_b["cm_nom_raw"].dropna().nunique())
    norm_cm_unique_b = int(df_b["cm_key"].dropna().nunique())

    # -------------------------------------------------------------------------
    # C. RAPPROCHEMENT INTER-BASES AUDITABLE (SOURCE A <-> SOURCE B)
    # -------------------------------------------------------------------------
    # Agrégation des profils CM de Source A
    def first_valid(series: pd.Series) -> Optional[Any]:
        for v in series:
            if v is not None and not (isinstance(v, float) and np.isnan(v)) and str(v).strip() != "":
                return v
        return None

    def mode_valid(series: pd.Series, default: Any = "Non renseigné") -> Any:
        vals = [v for v in series if v is not None and not (isinstance(v, float) and np.isnan(v)) and str(v).strip() not in ("", "Non renseigné")]
        if not vals:
            return default
        return pd.Series(vals).mode().iloc[0]

    cm_a_profiles = (
        valid_cm_rows_a.groupby("cm_key", as_index=False)
        .agg(
            Nom_A=("cm_nom_raw", lambda s: mode_valid(s, "").strip().upper()),
            Phone_A=("cm_phone", first_valid),
            Region_A=("Region", mode_valid),
            Diplome_A=("Diplome_Clean", lambda s: mode_valid(s, "Aucun")),
            Ecole_A=("Institution_Formation_Consolidee", lambda s: mode_valid(s, "Aucun")),
            Est_Forme_A=("Est_Forme_Row", "any"),
            Nb_Postes_Controles_Reels=("row_id_brigade", "count"),
            Nb_Regions_Intervention=("Region", "nunique"),
            Nb_Departements_Intervention=("Departement", lambda s: s[s != "Non renseigné"].nunique()),
            Nb_Structures_Intervention=("Sigle_Structure", lambda s: s[s != "Non renseigné"].nunique()),
        )
    )

    cm_b_profiles = (
        df_b[df_b["cm_key"].notna()]
        .groupby("cm_key", as_index=False)
        .agg(
            Nom_B=("cm_nom_raw", lambda s: mode_valid(s, "").strip().upper()),
            Phone_B=("cm_phone", first_valid),
            Region_B=("Region", mode_valid),
            Sexe=("Sexe_Clean", mode_valid),
            Langue=("Langue_Clean", mode_valid),
            Position_RH=("Position_Clean", lambda s: "Retraité" if (s == "Retraité").any() else mode_valid(s, "Non renseigné")),
            Anciennete_Annees=("Anciennete_Annees", lambda s: float(s.dropna().max()) if s.dropna().any() else np.nan),
            Ecole_B=("Ecole_Clean_B", lambda s: mode_valid(s, "Aucun")),
            Est_Forme_B=("Est_Forme_B", "any"),
            Nb_Soumissions_B=("row_id_recensement", "count"),
        )
    )

    # Matching : 1) Exact sur cm_key ; 2) Téléphone identique + similarité nom >= 0.55 ; 3) Similarité nom >= 0.88 + même région
    a_by_key = cm_a_profiles.set_index("cm_key").to_dict("index")
    b_by_key = cm_b_profiles.set_index("cm_key").to_dict("index")

    def valid_phone(p: Any) -> Optional[str]:
        if p is None or (isinstance(p, float) and np.isnan(p)):
            return None
        s = str(p).strip()
        return s if s and s.lower() != "nan" else None

    a_phone_map: Dict[str, List[str]] = {}
    for k, rec in a_by_key.items():
        pa = valid_phone(rec["Phone_A"])
        rec["Phone_A"] = pa
        if pa:
            a_phone_map.setdefault(pa, []).append(k)
    for k, rec in b_by_key.items():
        rec["Phone_B"] = valid_phone(rec["Phone_B"])

    matched_b_to_a: Dict[str, str] = {}
    matched_a_keys: set = set()
    matching_rows: List[Dict[str, Any]] = []

    # Passe 1 : Exact cm_key
    for kb, rb in b_by_key.items():
        if kb in a_by_key:
            ra = a_by_key[kb]
            same_phone = bool(ra["Phone_A"] and rb["Phone_B"] and ra["Phone_A"] == rb["Phone_B"])
            same_reg = ra["Region_A"] == rb["Region_B"]
            matched_b_to_a[kb] = kb
            matched_a_keys.add(kb)
            matching_rows.append({
                "cm_key_Brigade": kb,
                "cm_key_Recensement": kb,
                "Nom_Brigade": ra["Nom_A"],
                "Nom_Recensement": rb["Nom_B"],
                "Telephone_Brigade": ra["Phone_A"],
                "Telephone_Recensement": rb["Phone_B"],
                "Region_Brigade": ra["Region_A"],
                "Region_Recensement": rb["Region_B"],
                "Methode_Rapprochement": "Exact (Nom normalisé)" + (" + Téléphone" if same_phone else ""),
                "Score_Similarite_Nom": 1.0,
                "Meme_Telephone": same_phone,
                "Meme_Region": same_reg,
                "Statut_Validation": "Fiable - Fusionné",
            })

    # Passe 2 : Téléphone identique (pour les clés B non encore appariées)
    for kb, rb in b_by_key.items():
        if kb in matched_b_to_a or not rb["Phone_B"]:
            continue
        cands = [ka for ka in a_phone_map.get(rb["Phone_B"], []) if ka not in matched_a_keys]
        best_ka = None
        best_sim = 0.0
        for ka in cands:
            sim = difflib.SequenceMatcher(None, kb, ka).ratio()
            tok_b, tok_a = set(kb.split()), set(ka.split())
            jaccard = len(tok_b & tok_a) / max(1, len(tok_b | tok_a))
            score = max(sim, jaccard)
            if score > best_sim:
                best_sim = score
                best_ka = ka
        if best_ka and best_sim >= 0.50:
            ra = a_by_key[best_ka]
            matched_b_to_a[kb] = best_ka
            matched_a_keys.add(best_ka)
            matching_rows.append({
                "cm_key_Brigade": best_ka,
                "cm_key_Recensement": kb,
                "Nom_Brigade": ra["Nom_A"],
                "Nom_Recensement": rb["Nom_B"],
                "Telephone_Brigade": ra["Phone_A"],
                "Telephone_Recensement": rb["Phone_B"],
                "Region_Brigade": ra["Region_A"],
                "Region_Recensement": rb["Region_B"],
                "Methode_Rapprochement": "Probable validé (Téléphone identique + Nom proche)",
                "Score_Similarite_Nom": round(best_sim, 3),
                "Meme_Telephone": True,
                "Meme_Region": ra["Region_A"] == rb["Region_B"],
                "Statut_Validation": "Fiable - Fusionné",
            })

    # Passe 3 : Similarité de nom très forte (>= 0.88) dans la même région (sans conflit de téléphone)
    unmatched_a_by_reg: Dict[str, List[str]] = {}
    for ka, ra in a_by_key.items():
        if ka not in matched_a_keys:
            unmatched_a_by_reg.setdefault(ra["Region_A"], []).append(ka)

    for kb, rb in b_by_key.items():
        if kb in matched_b_to_a:
            continue
        cands = unmatched_a_by_reg.get(rb["Region_B"], [])
        best_ka = None
        best_sim = 0.0
        for ka in cands:
            if ka in matched_a_keys:
                continue
            ra = a_by_key[ka]
            # Si deux téléphones différents sont renseignés, ne pas fusionner (évite homonymes)
            if ra["Phone_A"] and rb["Phone_B"] and ra["Phone_A"] != rb["Phone_B"]:
                continue
            sim = difflib.SequenceMatcher(None, kb, ka).ratio()
            if sim > best_sim:
                best_sim = sim
                best_ka = ka
        if best_ka and best_sim >= 0.88:
            ra = a_by_key[best_ka]
            matched_b_to_a[kb] = best_ka
            matched_a_keys.add(best_ka)
            matching_rows.append({
                "cm_key_Brigade": best_ka,
                "cm_key_Recensement": kb,
                "Nom_Brigade": ra["Nom_A"],
                "Nom_Recensement": rb["Nom_B"],
                "Telephone_Brigade": ra["Phone_A"],
                "Telephone_Recensement": rb["Phone_B"],
                "Region_Brigade": ra["Region_A"],
                "Region_Recensement": rb["Region_B"],
                "Methode_Rapprochement": "Probable validé (Nom >= 88% + Même région)",
                "Score_Similarite_Nom": round(best_sim, 3),
                "Meme_Telephone": False,
                "Meme_Region": True,
                "Statut_Validation": "Fiable - Fusionné",
            })

    df_matching = pd.DataFrame(matching_rows)
    df_matching.to_csv(OUT_AUDIT_DIR / "matching_cm_inter_bases.csv", index=False, encoding="utf-8-sig")

    # Clé canonique unifiée pour chaque agent
    df_b["cm_key_unified"] = df_b["cm_key"].apply(lambda k: matched_b_to_a.get(k, k) if pd.notna(k) else None)
    df_a["cm_key_unified"] = df_a["cm_key"]

    # -------------------------------------------------------------------------
    # D. CONSTRUCTION DES DIMENSIONS (SCHÉMA EN ÉTOILE)
    # -------------------------------------------------------------------------

    # 1. Dim_ComptableMatieres (id_cm = 0 réservé aux postes vacants / non renseignés)
    b_enriched_by_unified: Dict[str, Dict[str, Any]] = {}
    for kb, rb in b_by_key.items():
        ku = matched_b_to_a.get(kb, kb)
        if ku not in b_enriched_by_unified:
            b_enriched_by_unified[ku] = rb

    dim_cm_records: List[Dict[str, Any]] = [
        {
            "id_cm": 0,
            "cm_key": "__VACANT__",
            "Nom_Complet_Normalise": "POSTE VACANT / NON RENSEIGNÉ",
            "Telephone_Normalise": None,
            "Diplome_Consolide": "Non renseigné",
            "Ecole_Formation_Consolidee": "Non renseigné",
            "Est_Forme": False,
            "Sexe": "Non renseigné",
            "Langue": "Non renseigné",
            "Position_RH": "Non renseigné",
            "Anciennete_Annees": np.nan,
            "Tranche_Anciennete": "Non renseigné",
            "Source_Presence": "Poste vacant",
            "Nb_Postes_Controles_Reels": 0,
            "Tranche_Cumul": "Poste vacant",
            "Tri_Tranche_Cumul": 0,
            "Niveau_Risque_Cumul": "Poste vacant",
            "Nb_Regions_Intervention": 0,
            "Nb_Departements_Intervention": 0,
            "Nb_Structures_Intervention": 0,
        }
    ]

    all_unified_keys = sorted(set(a_by_key.keys()) | set(b_enriched_by_unified.keys()))
    cm_key_to_id: Dict[str, int] = {}

    for idx, ku in enumerate(all_unified_keys, start=1):
        cm_key_to_id[ku] = idx
        ra = a_by_key.get(ku)
        rb = b_enriched_by_unified.get(ku)

        if ra and rb:
            src = "Commun aux deux bases"
            nom = ra["Nom_A"]
            phone = ra["Phone_A"] or rb["Phone_B"]
            diplome = ra["Diplome_A"]
            ecole = ra["Ecole_A"] if ra["Ecole_A"] != "Aucun" else rb["Ecole_B"]
            est_forme = bool(ra["Est_Forme_A"] or rb["Est_Forme_B"])
            sexe = rb["Sexe"]
            langue = rb["Langue"]
            pos = rb["Position_RH"]
            anc = rb["Anciennete_Annees"]
            nb_postes = int(ra["Nb_Postes_Controles_Reels"])
            nb_reg = int(ra["Nb_Regions_Intervention"])
            nb_dep = int(ra["Nb_Departements_Intervention"])
            nb_str = int(ra["Nb_Structures_Intervention"])
        elif ra:
            src = "Brigade uniquement"
            nom = ra["Nom_A"]
            phone = ra["Phone_A"]
            diplome = ra["Diplome_A"]
            ecole = ra["Ecole_A"]
            est_forme = bool(ra["Est_Forme_A"])
            sexe = "Non renseigné"
            langue = "Non renseigné"
            pos = "Non renseigné"
            anc = np.nan
            nb_postes = int(ra["Nb_Postes_Controles_Reels"])
            nb_reg = int(ra["Nb_Regions_Intervention"])
            nb_dep = int(ra["Nb_Departements_Intervention"])
            nb_str = int(ra["Nb_Structures_Intervention"])
        else:
            src = "Recensement uniquement"
            nom = rb["Nom_B"]
            phone = rb["Phone_B"]
            diplome = rb["Ecole_B"] if rb["Ecole_B"] in ("CFCM", "ENAM", "Autre") else "Aucun"
            ecole = rb["Ecole_B"]
            est_forme = bool(rb["Est_Forme_B"])
            sexe = rb["Sexe"]
            langue = rb["Langue"]
            pos = rb["Position_RH"]
            anc = rb["Anciennete_Annees"]
            nb_postes = 0
            nb_reg = 0
            nb_dep = 0
            nb_str = 0

        tr_label, tr_sort, risque = tranche_cumul_info(nb_postes)
        dim_cm_records.append({
            "id_cm": idx,
            "cm_key": ku,
            "Nom_Complet_Normalise": nom,
            "Telephone_Normalise": phone,
            "Diplome_Consolide": diplome,
            "Ecole_Formation_Consolidee": ecole,
            "Est_Forme": est_forme,
            "Sexe": sexe,
            "Langue": langue,
            "Position_RH": pos,
            "Anciennete_Annees": int(anc) if pd.notna(anc) else np.nan,
            "Tranche_Anciennete": tranche_anciennete(int(anc) if pd.notna(anc) else None),
            "Source_Presence": src,
            "Nb_Postes_Controles_Reels": nb_postes,
            "Tranche_Cumul": tr_label,
            "Tri_Tranche_Cumul": tr_sort,
            "Niveau_Risque_Cumul": risque,
            "Nb_Regions_Intervention": nb_reg,
            "Nb_Departements_Intervention": nb_dep,
            "Nb_Structures_Intervention": nb_str,
        })

    dim_cm = pd.DataFrame(dim_cm_records)

    # 2. Dim_Localisation (union Source A + Source B)
    loc_a = df_a[["Region", "Code_ISO_Region", "Region_Map_Query", "Departement", "Arrondissement", "Lieu_Clean", "Latitude_Region", "Longitude_Region"]].rename(columns={"Lieu_Clean": "Lieu"})
    loc_b = df_b[["Region", "Code_ISO_Region", "Region_Map_Query", "Latitude_Region", "Longitude_Region"]].copy()
    loc_b["Departement"] = "Non renseigné"
    loc_b["Arrondissement"] = "Non renseigné"
    loc_b["Lieu"] = "Non renseigné"
    loc_b = loc_b[["Region", "Code_ISO_Region", "Region_Map_Query", "Departement", "Arrondissement", "Lieu", "Latitude_Region", "Longitude_Region"]]

    dim_loc = pd.concat([loc_a, loc_b], ignore_index=True).drop_duplicates(
        subset=["Region", "Departement", "Arrondissement", "Lieu"]
    ).sort_values(["Region", "Departement", "Arrondissement", "Lieu"]).reset_index(drop=True)
    dim_loc.insert(0, "id_localisation", np.arange(1, len(dim_loc) + 1))

    loc_lookup = dim_loc.set_index(["Region", "Departement", "Arrondissement", "Lieu"])["id_localisation"].to_dict()

    # 3. Dim_Structure (union Source A + Source B)
    str_a = df_a[["Sigle_Structure", "Libelle_Complet_Administration", "Type_Structure_Canonique", "Secteur_Ministeriel"]]
    str_b = df_b[["Sigle_Structure", "Libelle_Complet_Administration", "Type_Structure_Canonique", "Secteur_Ministeriel"]]
    dim_struct = pd.concat([str_a, str_b], ignore_index=True).drop_duplicates(
        subset=["Sigle_Structure", "Type_Structure_Canonique"]
    ).sort_values(["Sigle_Structure", "Type_Structure_Canonique"]).reset_index(drop=True)
    dim_struct.insert(0, "id_structure", np.arange(1, len(dim_struct) + 1))

    struct_lookup = dim_struct.set_index(["Sigle_Structure", "Type_Structure_Canonique"])["id_structure"].to_dict()

    # 4. Dim_Ordonnateur (depuis Source A, id_ordonnateur = 0 pour non renseigné)
    ord_df = df_a[df_a["ord_key"].notna()].copy()
    ord_grouped = (
        ord_df.groupby("ord_key", as_index=False)
        .agg(
            Nom_Ordonnateur=("Nom_Ordonnateur_Clean", lambda s: mode_valid(s, "Non renseigné").upper()),
            Matricule_Normalise=("Matricule_Normalise", lambda s: mode_valid(s, "Non renseigné")),
            Qualite_Fonction_Normalisee=("Qualite_Fonction_Normalisee", lambda s: mode_valid(s, "Non renseigné")),
            Telephone_Ordonnateur=("Telephone_Ordonnateur", first_valid),
        )
        .sort_values("Nom_Ordonnateur")
        .reset_index(drop=True)
    )
    ord_zero = pd.DataFrame([{
        "ord_key": "__NON_RENSEIGNE__",
        "Nom_Ordonnateur": "Non renseigné",
        "Matricule_Normalise": "Non renseigné",
        "Qualite_Fonction_Normalisee": "Non renseigné",
        "Telephone_Ordonnateur": None,
    }])
    dim_ord = pd.concat([ord_zero, ord_grouped], ignore_index=True)
    dim_ord.insert(0, "id_ordonnateur", np.arange(0, len(dim_ord)))
    ord_lookup = dim_ord.set_index("ord_key")["id_ordonnateur"].to_dict()

    # 5. Dim_TypePoste
    cats = sorted(df_a["Categorie_Poste_Normalisee"].dropna().unique().tolist())
    dim_type_poste = pd.DataFrame({
        "id_type_poste": np.arange(1, len(cats) + 1),
        "Categorie_Poste_Normalisee": cats,
    })
    tp_lookup = dim_type_poste.set_index("Categorie_Poste_Normalisee")["id_type_poste"].to_dict()

    # -------------------------------------------------------------------------
    # E. CONSTRUCTION DES TABLES DE FAITS (FACT_)
    # -------------------------------------------------------------------------

    # 1. Fact_Postes_Controles_Brigade (2 220 lignes conservées à 100%)
    fact_brigade = pd.DataFrame({
        "id_controle": df_a["row_id_brigade"].astype(int),
        "id_localisation": [
            loc_lookup[(r, d, a, l)]
            for r, d, a, l in zip(df_a["Region"], df_a["Departement"], df_a["Arrondissement"], df_a["Lieu_Clean"])
        ],
        "id_structure": [
            struct_lookup[(s, t)]
            for s, t in zip(df_a["Sigle_Structure"], df_a["Type_Structure_Canonique"])
        ],
        "id_cm": [
            0 if (vac or pd.isna(k)) else cm_key_to_id[k]
            for vac, k in zip(df_a["Est_Poste_Vacant"], df_a["cm_key_unified"])
        ],
        "id_ordonnateur": [
            0 if pd.isna(k) else ord_lookup[k]
            for k in df_a["ord_key"]
        ],
        "id_type_poste": [tp_lookup[c] for c in df_a["Categorie_Poste_Normalisee"]],
        "Poste_Gestion_Complet": df_a["Poste_Gestion_Complet"],
        "Poste_CM_Brut": df_a["Poste de comptabilité-matières"].apply(lambda x: clean_str(x, False) or "Non renseigné"),
        "Est_Poste_Vacant": df_a["Est_Poste_Vacant"].astype(bool),
        "A_Acte_Nomination": df_a["A_Acte_Nomination"].astype(bool),
        "A_Acte_Designation": df_a["A_Acte_Designation"].astype(bool),
        "A_Fiche_Accreditation": df_a["A_Fiche_Accreditation"].astype(bool),
        "A_PV_Passation": df_a["A_PV_Passation"].astype(bool),
        "Statut_Conformite_DNCM": df_a["Statut_Conformite_DNCM"],
        "Diplome_Row": df_a["Diplome_Clean"],
        "Institution_Formation_Row": df_a["Institution_Formation_Consolidee"],
        "Est_Forme_Row": df_a["Est_Forme_Row"].astype(bool),
        "Alerte_Incoherence_Formation": df_a["Alerte_Incoherence_Formation"].astype(bool),
        "Commentaire_Autres_Nettoye": df_a["Commentaire_Autres_Nettoye"],
    })

    # 2. Éclatement Source B -> Fact_Postes_Recensement_Eclates + Fact_Recensement_Historique_CM
    eclates_rows: List[Dict[str, Any]] = []
    per_row_ext_counts: List[int] = []

    for idx_b, row in df_b.iterrows():
        ku = row["cm_key_unified"]
        id_cm_val = cm_key_to_id[ku] if pd.notna(ku) and ku in cm_key_to_id else 0
        id_loc_val = loc_lookup[(row["Region"], "Non renseigné", "Non renseigné", "Non renseigné")]
        id_str_val = struct_lookup[(row["Sigle_Structure"], row["Type_Structure_Canonique"])]
        nb_dec = row["Nb_Postes_Declares"]
        nb_dec_int = int(nb_dec) if pd.notna(nb_dec) else None

        parsed = parse_multi_postes(row[col_postes_b], nb_declares=nb_dec_int)
        per_row_ext_counts.append(len(parsed))
        for item in parsed:
            eclates_rows.append({
                "id_poste_eclate": len(eclates_rows) + 1,
                "id_soumission_recensement": int(row["row_id_recensement"]),
                "id_cm": id_cm_val,
                "id_localisation": id_loc_val,
                "id_structure": id_str_val,
                "Rang_Poste": item["Rang_Poste"],
                "Intitule_Poste_Extrait": item["Intitule_Poste_Extrait"],
                "Categorie_Poste_Deduit": normalize_categorie_poste(item["Intitule_Poste_Extrait"]),
                "Confiance_Extraction": item["Confiance_Extraction"],
            })

    df_b["Nb_Postes_Extraits_Row"] = per_row_ext_counts
    fact_eclates = pd.DataFrame(eclates_rows)

    # Agrégation Fact_Recensement_Historique_CM (1 ligne par CM dédoublonné de Source B)
    df_b["id_cm"] = df_b["cm_key_unified"].apply(lambda k: cm_key_to_id[k] if pd.notna(k) and k in cm_key_to_id else 0)
    df_b["id_localisation"] = [
        loc_lookup[(r, "Non renseigné", "Non renseigné", "Non renseigné")] for r in df_b["Region"]
    ]
    df_b["id_structure"] = [
        struct_lookup[(s, t)] for s, t in zip(df_b["Sigle_Structure"], df_b["Type_Structure_Canonique"])
    ]

    fact_recensement = (
        df_b.groupby("id_cm", as_index=False)
        .agg(
            id_localisation=("id_localisation", "first"),
            id_structure=("id_structure", "first"),
            Nb_Soumissions_Brutes=("row_id_recensement", "count"),
            Sexe=("Sexe_Clean", mode_valid),
            Langue=("Langue_Clean", mode_valid),
            Position_RH=("Position_Clean", lambda s: "Retraité" if (s == "Retraité").any() else mode_valid(s, "Non renseigné")),
            Est_Forme_Recensement=("Est_Forme_B", "any"),
            Ecole_Formation_Recensement=("Ecole_Clean_B", lambda s: mode_valid(s, "Aucun")),
            Anciennete_Annees=("Anciennete_Annees", lambda s: float(s.dropna().max()) if s.dropna().any() else np.nan),
            Nb_Postes_Declares=("Nb_Postes_Declares", lambda s: int(s.dropna().max()) if s.dropna().any() else np.nan),
            Nb_Postes_Extraits=("Nb_Postes_Extraits_Row", "max"),
            Lien_Pieces_Justificatives=("Lien_Pieces_Justificatives", first_valid),
        )
    )
    fact_recensement["Tranche_Anciennete"] = fact_recensement["Anciennete_Annees"].apply(
        lambda x: tranche_anciennete(int(x) if pd.notna(x) else None)
    )
    fact_recensement["Ecart_Parsing"] = fact_recensement.apply(
        lambda r: (int(r["Nb_Postes_Extraits"]) - int(r["Nb_Postes_Declares"])) if pd.notna(r["Nb_Postes_Declares"]) else np.nan,
        axis=1,
    )

    # 3. Fact_Inventaire_Biens_2026 (table modèle vide pré-structurée pour JotForm)
    fact_inventaire_2026 = pd.DataFrame(columns=[
        "id_inventaire",
        "Date_Inventaire",
        "id_localisation",
        "id_structure",
        "id_cm",
        "Categorie_Bien",
        "Designation_Bien",
        "Code_Patrimoine",
        "Quantite",
        "Etat_Bien",
        "Valeur_Estimee_FCFA",
        "Observations",
    ])

    # Suppression des colonnes techniques internes non nécessaires dans les dimensions exportées
    dim_cm_export = dim_cm.drop(columns=["cm_key"])
    dim_ord_export = dim_ord.drop(columns=["ord_key"])

    tables_map: Dict[str, pd.DataFrame] = {
        "Dim_Localisation": dim_loc,
        "Dim_Structure": dim_struct,
        "Dim_ComptableMatieres": dim_cm_export,
        "Dim_Ordonnateur": dim_ord_export,
        "Dim_TypePoste": dim_type_poste,
        "Fact_Postes_Controles_Brigade": fact_brigade,
        "Fact_Recensement_Historique_CM": fact_recensement,
        "Fact_Postes_Recensement_Eclates": fact_eclates,
        "Fact_Inventaire_Biens_2026": fact_inventaire_2026,
    }

    # -------------------------------------------------------------------------
    # F. CONTRÔLE D'INTÉGRITÉ RÉFÉRENTIELLE (0 CLÉ ORPHELINE)
    # -------------------------------------------------------------------------
    ref_checks: List[Tuple[str, str, int]] = []
    checks_spec = [
        ("Fact_Postes_Controles_Brigade", "id_localisation", "Dim_Localisation", "id_localisation"),
        ("Fact_Postes_Controles_Brigade", "id_structure", "Dim_Structure", "id_structure"),
        ("Fact_Postes_Controles_Brigade", "id_cm", "Dim_ComptableMatieres", "id_cm"),
        ("Fact_Postes_Controles_Brigade", "id_ordonnateur", "Dim_Ordonnateur", "id_ordonnateur"),
        ("Fact_Postes_Controles_Brigade", "id_type_poste", "Dim_TypePoste", "id_type_poste"),
        ("Fact_Recensement_Historique_CM", "id_cm", "Dim_ComptableMatieres", "id_cm"),
        ("Fact_Recensement_Historique_CM", "id_localisation", "Dim_Localisation", "id_localisation"),
        ("Fact_Recensement_Historique_CM", "id_structure", "Dim_Structure", "id_structure"),
        ("Fact_Postes_Recensement_Eclates", "id_cm", "Dim_ComptableMatieres", "id_cm"),
        ("Fact_Postes_Recensement_Eclates", "id_localisation", "Dim_Localisation", "id_localisation"),
        ("Fact_Postes_Recensement_Eclates", "id_structure", "Dim_Structure", "id_structure"),
    ]
    for f_name, f_col, d_name, d_col in checks_spec:
        f_vals = set(tables_map[f_name][f_col].dropna().tolist())
        d_vals = set(tables_map[d_name][d_col].dropna().tolist())
        orphans = len(f_vals - d_vals)
        ref_checks.append((f"{f_name}.{f_col} -> {d_name}.{d_col}", "OK" if orphans == 0 else "ERREUR", orphans))
        assert orphans == 0, f"Clés orphelines détectées : {f_name}.{f_col} ({orphans})"

    # -------------------------------------------------------------------------
    # G. EXPORT CSV (UTF-8 BOM) & CLASSEUR EXCEL STRUCTURÉ
    # -------------------------------------------------------------------------
    for tname, tdf in tables_map.items():
        tdf.to_csv(OUT_CSV_DIR / f"{tname}.csv", index=False, encoding="utf-8-sig")

    excel_path = OUT_PBI_DIR / "DataModel_PowerBI_DNCM.xlsx"
    write_structured_excel(tables_map, excel_path)

    # -------------------------------------------------------------------------
    # H. AUDIT QUALITÉ AUTOMATISÉ (table_anomalies.csv + audit_qualite_dncm.md)
    # -------------------------------------------------------------------------
    anomalies_df = build_anomalies_table(df_a, df_b, fact_recensement, dim_cm_export)
    anomalies_df.to_csv(OUT_AUDIT_DIR / "table_anomalies.csv", index=False, encoding="utf-8-sig")

    audit_stats = {
        "n_rows_a_raw": n_rows_a_raw,
        "n_rows_a_out": len(fact_brigade),
        "n_rows_b_raw": n_rows_b_raw,
        "n_cm_recensement_dedup": len(fact_recensement),
        "n_soumissions_tracees_b": int(fact_recensement["Nb_Soumissions_Brutes"].sum()),
        "n_postes_eclates_b": len(fact_eclates),
        "raw_cm_unique_a": raw_cm_unique_a,
        "norm_cm_unique_a": norm_cm_unique_a,
        "faux_doublons_a": faux_doublons_a,
        "raw_cm_unique_b": raw_cm_unique_b,
        "norm_cm_unique_b": norm_cm_unique_b,
        "nb_agents_cumul_fausse": nb_agents_cumul_fausse,
        "nb_postes_vacants": int(fact_brigade["Est_Poste_Vacant"].sum()),
        "nb_sans_acte": int((fact_brigade["Statut_Conformite_DNCM"] == "Irrégulier / Sans acte").sum()),
        "nb_incoherences_formation": int(fact_brigade["Alerte_Incoherence_Formation"].sum()),
        "nb_retraites_recenses": int((fact_recensement["Position_RH"] == "Retraité").sum()),
        "nb_retraites_brut_b": int((df_b["Position_Clean"] == "Retraité").sum()),
        "nb_matches_inter_bases": len(df_matching),
        "ref_checks": ref_checks,
        "top10_cumul": dim_cm_export[dim_cm_export["id_cm"] > 0]
        .sort_values("Nb_Postes_Controles_Reels", ascending=False)
        .head(10)[["Nom_Complet_Normalise", "Nb_Postes_Controles_Reels", "Nb_Regions_Intervention", "Nb_Departements_Intervention", "Diplome_Consolide", "Niveau_Risque_Cumul"]],
    }

    write_audit_markdown(df_a_raw, df_b_raw, df_a, fact_brigade, fact_recensement, fact_eclates, anomalies_df, audit_stats)

    return audit_stats


def write_structured_excel(tables_map: Dict[str, pd.DataFrame], path: Path) -> None:
    wb = openpyxl.Workbook()
    # Supprime la feuille par défaut
    wb.remove(wb.active)

    header_fill = PatternFill(start_color="0F2942", end_color="0F2942", fill_type="solid")
    header_font = Font(name="Segoe UI", size=10, bold=True, color="FFFFFF")

    for tname, df in tables_map.items():
        # Nom d'onglet Excel limité à 31 caractères
        sheet_name = tname[:31]
        ws = wb.create_sheet(title=sheet_name)

        cols = list(df.columns)
        ws.append(cols)
        for col_idx in range(1, len(cols) + 1):
            cell = ws.cell(row=1, column=col_idx)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="left", vertical="center")

        if len(df) > 0:
            for row in df.itertuples(index=False, name=None):
                clean_row = [None if (isinstance(v, float) and np.isnan(v)) else v for v in row]
                ws.append(clean_row)
            max_row = len(df) + 1
        else:
            # Table vide : ajouter 1 ligne vide pour permettre la création d'une Table structurée Excel valide
            ws.append([None] * len(cols))
            max_row = 2

        max_col_letter = get_column_letter(len(cols))
        ref = f"A1:{max_col_letter}{max_row}"
        tab = Table(displayName=tname, ref=ref)
        tab.tableStyleInfo = TableStyleInfo(
            name="TableStyleMedium2",
            showFirstColumn=False,
            showLastColumn=False,
            showRowStripes=True,
            showColumnStripes=False,
        )
        ws.add_table(tab)

        # Ajustement largeur colonnes (échantillon)
        for col_idx, col_name in enumerate(cols, start=1):
            sample_vals = df[col_name].dropna().astype(str).head(50).tolist() if len(df) > 0 else []
            max_len = max([len(str(col_name))] + [min(len(v), 45) for v in sample_vals])
            ws.column_dimensions[get_column_letter(col_idx)].width = min(max_len + 4, 48)

    wb.save(path)


def build_anomalies_table(
    df_a: pd.DataFrame,
    df_b: pd.DataFrame,
    fact_recensement: pd.DataFrame,
    dim_cm: pd.DataFrame,
) -> pd.DataFrame:
    rows: List[Dict[str, Any]] = []

    # 1. Postes vacants (Source A)
    for _, r in df_a[df_a["Est_Poste_Vacant"]].iterrows():
        rows.append({
            "Source": "BD_BCOGM (Brigade)",
            "Ligne_Source": int(r["row_id_brigade"]),
            "Type_Anomalie": "Poste vacant / Sans CM désigné",
            "Severite": "Critique",
            "Region": r["Region"],
            "Structure": r["Sigle_Structure"],
            "Entite_Concernee": r["Poste_Gestion_Complet"],
            "Detail": f"Nom CM brut={r['cm_nom_raw']!r} | Autres={r['Commentaire_Autres_Nettoye']!r}",
        })

    # 2. Incohérences Diplôme vs École (Source A)
    for _, r in df_a[df_a["Alerte_Incoherence_Formation"]].iterrows():
        rows.append({
            "Source": "BD_BCOGM (Brigade)",
            "Ligne_Source": int(r["row_id_brigade"]),
            "Type_Anomalie": "Incohérence Diplôme vs École",
            "Severite": "Moyenne",
            "Region": r["Region"],
            "Structure": r["Sigle_Structure"],
            "Entite_Concernee": str(r["cm_nom_raw"] or "Non renseigné").strip(),
            "Detail": f"Diplôme='{r['Diplome_Clean']}' vs École='{r['Ecole_Clean']}'",
        })

    # 3. Postes sans acte réglementaire (Source A)
    for _, r in df_a[df_a["Statut_Conformite_DNCM"] == "Irrégulier / Sans acte"].iterrows():
        rows.append({
            "Source": "BD_BCOGM (Brigade)",
            "Ligne_Source": int(r["row_id_brigade"]),
            "Type_Anomalie": "Poste sans acte réglementaire",
            "Severite": "Élevée",
            "Region": r["Region"],
            "Structure": r["Sigle_Structure"],
            "Entite_Concernee": r["Poste_Gestion_Complet"],
            "Detail": f"Colonne Comptable-matières vide | Autres={r['Commentaire_Autres_Nettoye']!r}",
        })

    # 4. Agents en hyper-cumul (>= 10 postes)
    for _, r in dim_cm[(dim_cm["id_cm"] > 0) & (dim_cm["Nb_Postes_Controles_Reels"] >= 10)].iterrows():
        rows.append({
            "Source": "BD_BCOGM (Brigade)",
            "Ligne_Source": None,
            "Type_Anomalie": "Hyper-cumul critique (>= 10 postes)",
            "Severite": "Critique",
            "Region": "Multi / Nationale",
            "Structure": "Multi-structures",
            "Entite_Concernee": r["Nom_Complet_Normalise"],
            "Detail": f"{int(r['Nb_Postes_Controles_Reels'])} postes contrôlés sur {int(r['Nb_Departements_Intervention'])} département(s)",
        })

    # 5. Agents retraités recensés (Source B)
    cm_names = dim_cm.set_index("id_cm")["Nom_Complet_Normalise"].to_dict()
    for _, r in fact_recensement[fact_recensement["Position_RH"] == "Retraité"].iterrows():
        rows.append({
            "Source": "Collecte d_information (Recensement)",
            "Ligne_Source": None,
            "Type_Anomalie": "Agent en position Retraité recensé",
            "Severite": "Élevée",
            "Region": "Voir Dim_Localisation",
            "Structure": "Voir Dim_Structure",
            "Entite_Concernee": cm_names.get(int(r["id_cm"]), "Non renseigné"),
            "Detail": f"Position=Retraité | Postes déclarés={r['Nb_Postes_Declares']} | Extraits={r['Nb_Postes_Extraits']}",
        })

    # 6. Écarts de parsing multi-postes > 1 (Source B)
    for _, r in fact_recensement[fact_recensement["Ecart_Parsing"].abs() > 1].iterrows():
        rows.append({
            "Source": "Collecte d_information (Recensement)",
            "Ligne_Source": None,
            "Type_Anomalie": "Écart parsing multi-postes (> 1)",
            "Severite": "Faible",
            "Region": "Voir Dim_Localisation",
            "Structure": "Voir Dim_Structure",
            "Entite_Concernee": cm_names.get(int(r["id_cm"]), "Non renseigné"),
            "Detail": f"Déclarés={int(r['Nb_Postes_Declares'])} vs Extraits={int(r['Nb_Postes_Extraits'])}",
        })

    return pd.DataFrame(rows)


def write_audit_markdown(
    df_a_raw: pd.DataFrame,
    df_b_raw: pd.DataFrame,
    df_a: pd.DataFrame,
    fact_brigade: pd.DataFrame,
    fact_recensement: pd.DataFrame,
    fact_eclates: pd.DataFrame,
    anomalies_df: pd.DataFrame,
    stats: Dict[str, Any],
) -> None:
    # Calcul taux de complétude par colonne (hors bruit)
    def completeness_table(df_raw: pd.DataFrame) -> str:
        lines = ["| Colonne source | Valeurs non nulles brutes | Valeurs utiles (hors bruit) | Taux de complétude utile |", "| :--- | :---: | :---: | :---: |"]
        n = len(df_raw)
        for col in df_raw.columns:
            nn_raw = int(df_raw[col].notna().sum())
            nn_clean = int(df_raw[col].apply(lambda x: clean_str(x, False) is not None).sum())
            pct = (nn_clean / n * 100) if n else 0.0
            lines.append(f"| `{col}` | {nn_raw} / {n} | {nn_clean} / {n} | {pct:.1f} % |")
        return "\n".join(lines)

    # Note spécifique sur les 84 lignes sans acte dans Comptable-matières mais avec mention dans Autres
    nb_autres_acte = int(
        (fact_brigade["Statut_Conformite_DNCM"] == "Irrégulier / Sans acte").sum()
        - (
            (fact_brigade["Statut_Conformite_DNCM"] == "Irrégulier / Sans acte")
            & (~df_a["Autres (à préciser)"].fillna("").str.contains("Acte", case=False))
        ).sum()
    )

    top10_md = ["| Rang | Comptable-Matières (Normalisé) | Postes contrôlés | Régions | Départements | Diplôme | Niveau de risque |", "| :---: | :--- | :---: | :---: | :---: | :---: | :--- |"]
    for i, (_, r) in enumerate(stats["top10_cumul"].iterrows(), start=1):
        top10_md.append(
            f"| {i} | **{r['Nom_Complet_Normalise']}** | {int(r['Nb_Postes_Controles_Reels'])} | {int(r['Nb_Regions_Intervention'])} | {int(r['Nb_Departements_Intervention'])} | {r['Diplome_Consolide']} | {r['Niveau_Risque_Cumul']} |"
        )

    ref_md = ["| Relation (Clé étrangère → Clé primaire) | Statut | Clés orphelines |", "| :--- | :---: | :---: |"]
    for rel, st, orph in stats["ref_checks"]:
        ref_md.append(f"| `{rel}` | **{st}** | {orph} |")

    anom_counts = anomalies_df["Type_Anomalie"].value_counts()
    anom_md = ["| Type d'anomalie | Nombre de cas |", "| :--- | :---: |"]
    for k, v in anom_counts.items():
        anom_md.append(f"| {k} | {int(v)} |")

    md = f"""# Audit Automatisé de Qualité des Données — DNCM (MINFI Cameroun)

> Généré automatiquement par `src/etl_dncm.py` sur les sources brutes `BD_BCOGM` et `Collecte d_information.xlsx`.

---

## 1. Synthèse de Réconciliation & Intégrité

| Indicateur de contrôle | Valeur constatée | Statut |
| :--- | :---: | :---: |
| Lignes brutes Source A (`BD_BCOGM`) | **{stats['n_rows_a_raw']:,}** | ✅ 100 % conservées ({stats['n_rows_a_out']:,} lignes) |
| Lignes brutes Source B (`Collecte d_information`) | **{stats['n_rows_b_raw']:,}** | ✅ 100 % tracées ({stats['n_soumissions_tracees_b']:,} soumissions → {stats['n_cm_recensement_dedup']:,} CM uniques) |
| Postes éclatés automatiquement (Source B) | **{stats['n_postes_eclates_b']:,}** | ✅ Unnesting automatisé |
| Comptables-Matières uniques Source A (brut → normalisé) | **{stats['raw_cm_unique_a']:,} → {stats['norm_cm_unique_a']:,}** | ✅ **{stats['faux_doublons_a']} faux doublons** résolus |
| Comptables-Matières uniques Source B (brut → normalisé) | **{stats['raw_cm_unique_b']:,} → {stats['norm_cm_unique_b']:,}** | ✅ Dédoublonnage normalisé |
| Agents dont le cumul statique Excel était erroné | **{stats['nb_agents_cumul_fausse']}** | ✅ Recalculé dynamiquement |
| Rapprochements fiables inter-bases (Brigade ↔ Recensement) | **{stats['nb_matches_inter_bases']}** | ✅ Exportés dans `output/matching_cm_inter_bases.csv` |
| Postes vacants / sans CM désigné (`BD_BCOGM`) | **{stats['nb_postes_vacants']}** | ⚠️ Isolés via `Est_Poste_Vacant = True` |
| Postes sans acte dans `Comptable-matières` | **{stats['nb_sans_acte']}** | ⚠️ Dont {nb_autres_acte} avec mention d'acte dans `Autres (à préciser)` |
| Incohérences `Diplôme obtenu` vs `École de formation` | **{stats['nb_incoherences_formation']}** | ⚠️ Signalées via `Alerte_Incoherence_Formation` |
| Agents en position `Retraité` (Source B) | **{stats['nb_retraites_brut_b']} fiches ({stats['nb_retraites_recenses']} agents uniques)** | ⚠️ Alerte RH prioritaire |

---

## 2. Top 10 des Cumuls de Postes Recalculés (`BD_BCOGM`)

{chr(10).join(top10_md)}

---

## 3. Récapitulatif des Anomalies Détectées (`output/table_anomalies.csv`)

{chr(10).join(anom_md)}

---

## 4. Intégrité Référentielle du Modèle en Étoile

{chr(10).join(ref_md)}

---

## 5. Taux de Complétude par Colonne — Source A (`BD_BCOGM`)

{completeness_table(df_a_raw)}

---

## 6. Taux de Complétude par Colonne — Source B (`Collecte d_information`)

{completeness_table(df_b_raw)}
"""
    (OUT_AUDIT_DIR / "audit_qualite_dncm.md").write_text(md, encoding="utf-8")


if __name__ == "__main__":
    stats = run_etl()
    print("=" * 72)
    print("ETL DNCM EXÉCUTÉ AVEC SUCCÈS")
    print("=" * 72)
    print(f"Source A (BD_BCOGM)       : {stats['n_rows_a_raw']} brutes -> {stats['n_rows_a_out']} exportées (100%)")
    print(f"Source B (Recensement)    : {stats['n_rows_b_raw']} brutes -> {stats['n_cm_recensement_dedup']} CM uniques ({stats['n_soumissions_tracees_b']} soumissions tracées)")
    print(f"Postes éclatés Source B   : {stats['n_postes_eclates_b']} lignes")
    print(f"CM uniques Source A       : {stats['raw_cm_unique_a']} bruts -> {stats['norm_cm_unique_a']} normalisés ({stats['faux_doublons_a']} faux doublons résolus)")
    print(f"CM cumul statique erroné  : {stats['nb_agents_cumul_fausse']} agents corrigés")
    print(f"Rapprochements A <-> B    : {stats['nb_matches_inter_bases']} correspondances fiables")
    print(f"Postes vacants            : {stats['nb_postes_vacants']}")
    print(f"Incohérences Diplôme/École: {stats['nb_incoherences_formation']}")
    print(f"Retraités recensés (B)    : {stats['nb_retraites_brut_b']} fiches / {stats['nb_retraites_recenses']} agents uniques")
    print("\n--- TOP 10 CUMULS RECALCULÉS ---")
    print(stats["top10_cumul"].to_string(index=False))
    print("\n--- INTÉGRITÉ RÉFÉRENTIELLE (0 CLÉ ORPHELINE) ---")
    for rel, st, orph in stats["ref_checks"]:
        print(f"  [{st}] {rel} (orphelines={orph})")
