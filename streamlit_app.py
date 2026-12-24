import pandas as pd
import streamlit as st
from streamlit_gsheets import GSheetsConnection

st.set_page_config(page_title="Love(ia) - Inscription", page_icon="💘", layout="centered")

COLUMNS = [
    "a_name", "a_age", "a_education", "a_location", "a_career",
    "a_ambition", "a_openness", "a_extraversion", "a_agreeableness",
    "a_conscientiousness", "a_chronotype", "a_spontaneity",
    "a_expressiveness", "a_love_language", "a_originalresults",
]

LIKERT_OPTIONS = {
    1: "1 - Pas du tout d'accord",
    2: "2 - Plutôt pas d'accord",
    3: "3 - Neutre",
    4: "4 - Plutôt d'accord",
    5: "5 - Tout à fait d'accord",
}

SLIDER_KEYS = {
    "ambition": "slider_ambition",
    "ouverture": "slider_ouverture",
    "extraversion": "slider_extraversion",
    "agreabilite": "slider_agreabilite",
    "conscienciosite": "slider_conscienciosite",
    "spontaneite": "slider_spontaneite",
    "expressivite": "slider_expressivite",
}

TRAIT_SHORT_CODES = {
    "ambition": "amb",
    "ouverture": "ope",
    "extraversion": "ext",
    "agreabilite": "agr",
    "conscienciosite": "con",
    "spontaneite": "spo",
    "expressivite": "exp",
}

for slider_key in SLIDER_KEYS.values():
    st.session_state.setdefault(slider_key, 0.00)

EDUC_MAP = {"Bac ou moins": 0, "Bac +1/2": 1, "Bac +3": 2, "Bac +5": 3, "Doctorat": 4}
ENVI_MAP = {"Centre-ville": 0, "Banlieue": 1, "Rural": 2}
CARRIERE_MAP = {
    "Finance": "Finance", "Ingénierie": "Engineering", "Santé": "Healthcare", "Technologie": "Tech",
    "Marketing": "Marketing", "Entreprenariat": "Entrepreneurship", "Science": "Science",
    "Droit": "Law", "Arts": "Arts", "Education": "Education",
}
LANGAGE_MAP = {
    "Recevoir des cadeaux": "Receiving Gifts", "Moments partagés": "Quality Time",
    "Rendre service": "Acts of Service", "Le toucher": "Physical Touch",
    "Les mots d'affirmation": "Words of Affirmation",
}


def norm_moyenne(valeurs: list[int]) -> float:
    return round(((sum(valeurs) / len(valeurs)) - 1.0) / 4.0, 2)


def calculer_scores_questionnaire(reponses: dict[str, int]) -> dict[str, float]:
    rev = lambda k: 6 - reponses[k]
    return {
        "ouverture": norm_moyenne([reponses["q_ouv_1"], reponses["q_ouv_2"], rev("q_ouv_3"), reponses["q_ouv_4"]]),
        "conscienciosite": norm_moyenne([reponses["q_cons_1"], reponses["q_cons_2"], rev("q_cons_3"), reponses["q_cons_4"]]),
        "extraversion": norm_moyenne([reponses["q_ext_1"], reponses["q_ext_2"], rev("q_ext_3"), reponses["q_ext_4"]]),
        "agreabilite": norm_moyenne([reponses["q_agr_1"], reponses["q_agr_2"], rev("q_agr_3"), reponses["q_agr_4"]]),
        "ambition": norm_moyenne([reponses["q_amb_1"], reponses["q_amb_2"], rev("q_amb_3"), reponses["q_amb_4"]]),
        "spontaneite": norm_moyenne([reponses["q_spo_1"], reponses["q_spo_2"], rev("q_spo_3"), reponses["q_spo_4"]]),
        "expressivite": norm_moyenne([reponses["q_exp_1"], reponses["q_exp_2"], rev("q_exp_3"), reponses["q_exp_4"]]),
    }


def formater_originalresults(scores_quiz: dict[str, float], valeurs_envoyees: dict[str, float]) -> str:
    modifie = any(
        abs(float(scores_quiz[trait]) - float(valeurs_envoyees[trait])) > 1e-6
        for trait in SLIDER_KEYS
    )
    statut = "altered" if modifie else "intact"
    details = ";".join(
        f"{TRAIT_SHORT_CODES[trait]}={float(scores_quiz[trait]):.2f}"
        for trait in SLIDER_KEYS
    )
    return f"{statut};{details}"


def faire_row(
    a_name, a_age, a_educ, a_envi, a_carriere, a_ambi, a_ouver,
    a_extra, a_agrea, a_cons, a_chrono, a_sponta, a_express, a_langage,
    a_originalresults,
) -> pd.DataFrame:
    return pd.DataFrame([{
        "a_name": (a_name or "").strip(),
        "a_age": int(a_age),
        "a_education": int(EDUC_MAP[a_educ]),
        "a_location": int(ENVI_MAP[a_envi]),
        "a_career": CARRIERE_MAP[a_carriere],
        "a_ambition": float(a_ambi),
        "a_openness": float(a_ouver),
        "a_extraversion": float(a_extra),
        "a_agreeableness": float(a_agrea),
        "a_conscientiousness": float(a_cons),
        "a_chronotype": float(a_chrono),
        "a_spontaneity": float(a_sponta),
        "a_expressiveness": float(a_express),
        "a_love_language": LANGAGE_MAP[a_langage],
        "a_originalresults": a_originalresults,
    }])


def ajouter_profil_sheets(nouvelle_ligne: pd.DataFrame) -> None:
    conn = st.connection("gsheets", type=GSheetsConnection)
    existant = conn.read(worksheet="profils", ttl=0)
    if existant is None or existant.empty:
        mis_a_jour = nouvelle_ligne.reindex(columns=COLUMNS)
    else:
        existant = existant.dropna(how="all")
        existant = existant.reindex(columns=COLUMNS)
        mis_a_jour = pd.concat([existant, nouvelle_ligne.reindex(columns=COLUMNS)], ignore_index=True)
    conn.update(worksheet="profils", data=mis_a_jour)


st.title("Love(ia)")
st.subheader("Inscription au fichier des amours")
st.markdown("Réponds au test de personnalité et au questionnaire pour qu'on puisse trouver ton âme soeur !")

with st.expander("Test de personnalité", expanded=True):
    opts = list(LIKERT_OPTIONS.keys())
    fmt = LIKERT_OPTIONS.__getitem__

    q_ouv_1 = st.radio("1. J'aime explorer des idées abstraites ou des concepts nouveaux.", opts, format_func=fmt, index=2, key="q_ouv_1")
    q_ouv_2 = st.radio("2. Je m'intéresse volontiers à des sujets culturels, artistiques ou théoriques.", opts, format_func=fmt, index=2, key="q_ouv_2")
    q_ouv_3 = st.radio("3. Je préfère m'en tenir à des méthodes déjà éprouvées plutôt qu'expérimenter.", opts, format_func=fmt, index=2, key="q_ouv_3")
    q_ouv_4 = st.radio("4. Les questions complexes ou inhabituelles piquent ma curiosité.", opts, format_func=fmt, index=2, key="q_ouv_4")

    q_cons_1 = st.radio("5. Je planifie mes tâches et je respecte les échéances fixées.", opts, format_func=fmt, index=2, key="q_cons_1")
    q_cons_2 = st.radio("6. Je vérifie mon travail avec soin pour éviter les oublis ou erreurs.", opts, format_func=fmt, index=2, key="q_cons_2")
    q_cons_3 = st.radio("7. Il m'arrive de remettre à plus tard des choses importantes sans raison.", opts, format_func=fmt, index=2, key="q_cons_3")
    q_cons_4 = st.radio("8. Mon organisation au quotidien est plutôt rigoureuse et régulière.", opts, format_func=fmt, index=2, key="q_cons_4")

    q_ext_1 = st.radio("9. Je me sens énergisé(e) après avoir passé du temps avec d'autres personnes.", opts, format_func=fmt, index=2, key="q_ext_1")
    q_ext_2 = st.radio("10. J'engage facilement la conversation avec des personnes que je connais peu.", opts, format_func=fmt, index=2, key="q_ext_2")
    q_ext_3 = st.radio("11. Je préfère nettement travailler ou réfléchir seul(e) la plupart du temps.", opts, format_func=fmt, index=2, key="q_ext_3")
    q_ext_4 = st.radio("12. Dans un groupe, je prends volontiers une place active.", opts, format_func=fmt, index=2, key="q_ext_4")

    q_agr_1 = st.radio("13. Je cherche souvent des compromis pour maintenir de bonnes relations.", opts, format_func=fmt, index=2, key="q_agr_1")
    q_agr_2 = st.radio("14. Je perçois facilement ce que ressentent les autres.", opts, format_func=fmt, index=2, key="q_agr_2")
    q_agr_3 = st.radio("15. Je réagis souvent de façon critique ou méfiante face aux autres.", opts, format_func=fmt, index=2, key="q_agr_3")
    q_agr_4 = st.radio("16. J'aide volontiers lorsqu'un collègue ou un proche rencontre une difficulté.", opts, format_func=fmt, index=2, key="q_agr_4")

    q_amb_1 = st.radio("17. Je me fixe des objectifs exigeants pour progresser sur le long terme.", opts, format_func=fmt, index=2, key="q_amb_1")
    q_amb_2 = st.radio("18. Réussir à un haut niveau dans ce que j'entreprends est important pour moi.", opts, format_func=fmt, index=2, key="q_amb_2")
    q_amb_3 = st.radio("19. Je me contente facilement d'un niveau moyen dès que ça fonctionne.", opts, format_func=fmt, index=2, key="q_amb_3")
    q_amb_4 = st.radio("20. Je cherche activement des occasions d'évoluer ou de prendre des responsabilités.", opts, format_func=fmt, index=2, key="q_amb_4")

    q_spo_1 = st.radio("21. J'aime décider sur le coup et saisir des opportunités imprévues.", opts, format_func=fmt, index=2, key="q_spo_1")
    q_spo_2 = st.radio("22. Je m'adapte facilement à un changement de programme de dernière minute.", opts, format_func=fmt, index=2, key="q_spo_2")
    q_spo_3 = st.radio("23. J'ai besoin que tout soit prévu à l'avance pour me sentir à l'aise.", opts, format_func=fmt, index=2, key="q_spo_3")
    q_spo_4 = st.radio("24. Mes réactions sont souvent naturelles et peu calculées.", opts, format_func=fmt, index=2, key="q_spo_4")

    q_exp_1 = st.radio("25. Les autres voient assez facilement ce que je ressens ou ce que je pense.", opts, format_func=fmt, index=2, key="q_exp_1")
    q_exp_2 = st.radio("26. J'exprime ouvertement mon enthousiasme ou mon désaccord.", opts, format_func=fmt, index=2, key="q_exp_2")
    q_exp_3 = st.radio("27. Je garde généralement mes émotions et réactions pour moi.", opts, format_func=fmt, index=2, key="q_exp_3")
    q_exp_4 = st.radio("28. Ma façon de parler ou de réagir est vivante et marquée.", opts, format_func=fmt, index=2, key="q_exp_4")

    quiz_responses = {
        "q_ouv_1": q_ouv_1, "q_ouv_2": q_ouv_2, "q_ouv_3": q_ouv_3, "q_ouv_4": q_ouv_4,
        "q_cons_1": q_cons_1, "q_cons_2": q_cons_2, "q_cons_3": q_cons_3, "q_cons_4": q_cons_4,
        "q_ext_1": q_ext_1, "q_ext_2": q_ext_2, "q_ext_3": q_ext_3, "q_ext_4": q_ext_4,
        "q_agr_1": q_agr_1, "q_agr_2": q_agr_2, "q_agr_3": q_agr_3, "q_agr_4": q_agr_4,
        "q_amb_1": q_amb_1, "q_amb_2": q_amb_2, "q_amb_3": q_amb_3, "q_amb_4": q_amb_4,
        "q_spo_1": q_spo_1, "q_spo_2": q_spo_2, "q_spo_3": q_spo_3, "q_spo_4": q_spo_4,
        "q_exp_1": q_exp_1, "q_exp_2": q_exp_2, "q_exp_3": q_exp_3, "q_exp_4": q_exp_4,
    }

    st.markdown("N'oublie pas d'appliquer les scores au formulaire !")
    if st.button("Appliquer ces scores au formulaire", type="secondary", use_container_width=True):
        scores_estimes = calculer_scores_questionnaire(quiz_responses)
        for trait_name, slider_key in SLIDER_KEYS.items():
            st.session_state[slider_key] = float(scores_estimes[trait_name])
        st.success("Résultats appliqués.")

with st.form("Formulaire"):
    nom = st.text_input("Prénom et nom")
    age = st.number_input("Ton âge", 0, 200, 18)
    a_education = st.select_slider("Quel est ton niveau d'éducation ?", ["Bac ou moins", "Bac +1/2", "Bac +3", "Bac +5", "Doctorat"])
    a_environnement = st.segmented_control("Dans quel environnement vis-tu ?", ["Centre-ville", "Banlieue", "Rural"])
    a_carriere = st.selectbox("Quel est ton domaine d'activité ?", ["Finance", "Ingénierie", "Santé", "Technologie", "Marketing", "Entreprenariat", "Science", "Droit", "Arts", "Education"])
    a_langage = st.selectbox("Qu'est-ce qui te touche le plus en amour ?", ["Recevoir des cadeaux", "Moments partagés", "Rendre service", "Le toucher", "Les mots d'affirmation"])

    st.divider()
    st.markdown("Pour les prochaines questions, réponds sur une échelle de 0 à 1.")
    a_chronotype = st.slider("Est-tu plutôt du matin ou du soir ? (0 = lève-tôt, 1 = couche-tard)", 0.00, 1.00, 0.00, 0.01)

    with st.expander("Ajuster manuellement les traits de personnalité"):
        st.markdown("Les prochaines questions concernent le modèle de personnalité Big Five. Les valeurs sont calculées automatiquement grâce au test de personnalité, mais tu peux les ajuster.")
        a_ambition = st.slider("A quel point est tu une personne ambitieuse ? (ambition)", 0.00, 1.00, step=0.01, key=SLIDER_KEYS["ambition"])
        a_ouverture = st.slider("A quel point est tu ouvert.e d'esprit ? (ouverture)", 0.00, 1.00, step=0.01, key=SLIDER_KEYS["ouverture"])
        a_extraversion = st.slider("A quel point est-tu extraverti.e ? (0 = introverti.e, 1 = extraverti.e) (extraversion)", 0.00, 1.00, step=0.01, key=SLIDER_KEYS["extraversion"])
        a_agreabilite = st.slider("A quel point privilégies-tu la coopération plutôt que la compétition ? (0 = compétition, 1 = coopération) (agréabilité)", 0.00, 1.00, step=0.01, key=SLIDER_KEYS["agreabilite"])
        a_consciensiosite = st.slider("A quel point est-tu rigoureux.se, organisé.e ? (consciensiosité)", 0.00, 1.00, step=0.01, key=SLIDER_KEYS["conscienciosite"])
        a_spontaneite = st.slider("A quel point est-tu crazy ? Tu agis sur des coups de tête, sans planification. (spontanéité)", 0.00, 1.00, step=0.01, key=SLIDER_KEYS["spontaneite"])
        a_expressivite = st.slider("A quel point montres-tu tes émotions ? (expressivité)", 0.00, 1.00, step=0.01, key=SLIDER_KEYS["expressivite"])

    envoyer = st.form_submit_button("Envoyer mon dossier", use_container_width=True, type="primary")

if envoyer:
    if a_environnement is None:
        st.error("Choisis un environnement avant d'envoyer.")
        st.stop()

    scores_quiz = calculer_scores_questionnaire(quiz_responses)

    traits_vals = [
        a_ambition, a_ouverture, a_extraversion, a_agreabilite,
        a_consciensiosite, a_spontaneite, a_expressivite,
    ]
    if all(v == 0.00 for v in traits_vals):
        a_ambition = float(scores_quiz["ambition"])
        a_ouverture = float(scores_quiz["ouverture"])
        a_extraversion = float(scores_quiz["extraversion"])
        a_agreabilite = float(scores_quiz["agreabilite"])
        a_consciensiosite = float(scores_quiz["conscienciosite"])
        a_spontaneite = float(scores_quiz["spontaneite"])
        a_expressivite = float(scores_quiz["expressivite"])
        st.info("Réponses du test de personnalité appliquées automatiquement.")

    valeurs_envoyees = {
        "ambition": float(a_ambition),
        "ouverture": float(a_ouverture),
        "extraversion": float(a_extraversion),
        "agreabilite": float(a_agreabilite),
        "conscienciosite": float(a_consciensiosite),
        "spontaneite": float(a_spontaneite),
        "expressivite": float(a_expressivite),
    }
    original_results = formater_originalresults(scores_quiz, valeurs_envoyees)

    profil = faire_row(
        nom, age, a_education, a_environnement, a_carriere,
        a_ambition, a_ouverture, a_extraversion, a_agreabilite,
        a_consciensiosite, a_chronotype, a_spontaneite, a_expressivite,
        a_langage, original_results,
    )

    try:
        ajouter_profil_sheets(profil)
    except Exception as exc:
        st.error(f"Erreur d'enregistrement : {exc}")
    else:
        st.success("Ton dossier a été enregistré !")