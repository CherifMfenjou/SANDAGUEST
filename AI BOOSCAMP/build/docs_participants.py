"""Script principal de génération des SUPPORTS PARTICIPANTS (04_Supports_Participants)
et de l'ÉVALUATION (05_Evaluation) pour le séminaire :
« AI BOOST CAMP – SMART STUDENT 2.0 » (AEFAS – Université de Yaoundé I, CUTI, 13–14 nov. 2026).

Usage :
    .venv/bin/python build/docs_participants.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from docs_kit import to_pdf
from part1_guide_charte import build_guide_activation, build_charte
from part2_cahier import build_cahier
from part3_prompts import build_bibliotheque_prompts
from part4_corpus import build_corpus_exercices
from part5_eval import (
    build_quiz_docx,
    build_grilles_evaluation,
    build_questionnaire_satisfaction,
)


def main():
    docx_files = [
        build_guide_activation(),
        build_cahier(),
        build_bibliotheque_prompts(),
        build_charte(),
        build_corpus_exercices(),
        build_quiz_docx(),
        build_grilles_evaluation(),
        build_questionnaire_satisfaction(),
    ]
    to_pdf(docx_files)


if __name__ == "__main__":
    main()
