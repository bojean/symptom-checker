"""
Natural language disorder descriptions and clinical paragraph generator.

Each concept has (name_fr, name_en, body_fr, body_en) text blocks.
The generate() function assembles a full clinical output paragraph.
"""

from __future__ import annotations

# ── Per-disorder clinical descriptions ───────────────────────────────────────
# Keyed by SNOMED concept_id → (label_fr, label_en, paragraph_fr, paragraph_en)
_DISORDER_TEXT: dict[int, tuple[str, str, str, str]] = {
    # Influenza / Flu
    6142004: (
        "Grippe",
        "Influenza",
        "La grippe est une infection virale respiratoire aiguë caractérisée par "
        "une apparition soudaine de fièvre, de courbatures, de toux et de fatigue intense. "
        "Elle peut évoluer vers des complications respiratoires, notamment chez les personnes âgées ou immunodéprimées.",
        "Influenza is an acute viral respiratory infection marked by sudden onset of fever, "
        "body aches, cough, and severe fatigue. It can progress to respiratory complications, "
        "particularly in elderly or immunocompromised individuals.",
    ),
    # COVID-19
    840544004: (
        "COVID-19",
        "COVID-19",
        "La COVID-19 est une infection au SARS-CoV-2 pouvant se manifester par de la fièvre, "
        "une toux sèche, une perte de goût ou d'odorat, et un essoufflement. "
        "La sévérité varie de l'infection asymptomatique à la détresse respiratoire grave.",
        "COVID-19 is a SARS-CoV-2 infection that can present with fever, dry cough, "
        "loss of taste or smell, and shortness of breath. "
        "Severity ranges from asymptomatic to severe respiratory distress.",
    ),
    # Pneumonia
    233604007: (
        "Pneumonie",
        "Pneumonia",
        "La pneumonie est une inflammation du tissu pulmonaire souvent d'origine bactérienne ou virale. "
        "Elle se manifeste par de la fièvre, une toux productive, des difficultés respiratoires "
        "et des douleurs thoraciques. Une prise en charge médicale rapide est recommandée.",
        "Pneumonia is an inflammation of the lung tissue, often bacterial or viral in origin. "
        "It presents with fever, productive cough, breathing difficulties, and chest pain. "
        "Prompt medical attention is recommended.",
    ),
    # Meningitis (bacterial)
    57653000: (
        "Méningite bactérienne",
        "Bacterial meningitis",
        "La méningite bactérienne est une urgence médicale caractérisée par une inflammation des méninges. "
        "Elle se manifeste par une fièvre élevée, des céphalées intenses, une raideur de la nuque "
        "et parfois des troubles de la conscience. Consultez immédiatement un médecin.",
        "Bacterial meningitis is a medical emergency involving inflammation of the meninges. "
        "It presents with high fever, severe headache, neck stiffness, and sometimes altered consciousness. "
        "Seek immediate medical attention.",
    ),
    # Sinusitis
    10509002: (
        "Sinusite",
        "Sinusitis",
        "La sinusite est une inflammation des sinus paranasaux, souvent secondaire à une infection virale ou bactérienne. "
        "Elle provoque des douleurs faciales, des maux de tête, une congestion nasale et parfois de la fièvre. "
        "Un traitement médical peut être nécessaire si les symptômes persistent au-delà de dix jours.",
        "Sinusitis is an inflammation of the paranasal sinuses, often following a viral or bacterial infection. "
        "It causes facial pain, headache, nasal congestion, and sometimes fever. "
        "Medical treatment may be needed if symptoms persist beyond ten days.",
    ),
    # Bronchitis
    195724001: (
        "Bronchite",
        "Bronchitis",
        "La bronchite est une inflammation des bronches généralement d'origine virale. "
        "Elle se manifeste par une toux persistante, parfois accompagnée d'expectoration, "
        "d'essoufflement léger et d'inconfort thoracique. Elle se résout habituellement en deux à trois semaines.",
        "Bronchitis is a viral inflammation of the bronchi. "
        "It presents with persistent cough, sometimes with sputum, mild shortness of breath, "
        "and chest discomfort. It typically resolves within two to three weeks.",
    ),
    # Asthma
    195967001: (
        "Asthme",
        "Asthma",
        "L'asthme est une maladie respiratoire chronique caractérisée par une inflammation "
        "et un rétrécissement des voies aériennes. Les crises se manifestent par des sifflements, "
        "une toux sèche, un essoufflement et une oppression thoracique.",
        "Asthma is a chronic respiratory condition characterised by airway inflammation and narrowing. "
        "Attacks present with wheezing, dry cough, shortness of breath, and chest tightness.",
    ),
    # COPD
    13645005: (
        "Bronchopneumopathie chronique obstructive (BPCO)",
        "Chronic obstructive pulmonary disease (COPD)",
        "La BPCO est une maladie pulmonaire chronique entraînant une obstruction progressive du flux aérien. "
        "Elle se manifeste par un essoufflement progressif, une toux chronique et des expectorations. "
        "Elle est souvent liée au tabagisme.",
        "COPD is a chronic lung disease causing progressive airflow obstruction. "
        "It presents with progressive dyspnoea, chronic cough, and sputum production. "
        "It is frequently associated with smoking.",
    ),
    # Pulmonary embolism
    70995007: (
        "Embolie pulmonaire",
        "Pulmonary embolism",
        "L'embolie pulmonaire est une urgence cardiovasculaire causée par l'obstruction d'une artère pulmonaire. "
        "Elle peut provoquer un essoufflement brutal, des douleurs thoraciques et une accélération du rythme cardiaque. "
        "Consultez immédiatement un service d'urgence.",
        "Pulmonary embolism is a cardiovascular emergency caused by obstruction of a pulmonary artery. "
        "It can cause sudden dyspnoea, chest pain, and rapid heart rate. "
        "Seek emergency care immediately.",
    ),
    # Heart failure
    84114007: (
        "Insuffisance cardiaque",
        "Heart failure",
        "L'insuffisance cardiaque est une incapacité du cœur à pomper le sang efficacement. "
        "Elle se manifeste par un essoufflement à l'effort ou au repos, des œdèmes des membres inférieurs "
        "et une fatigue chronique.",
        "Heart failure is the inability of the heart to pump blood effectively. "
        "It presents with dyspnoea on exertion or at rest, lower limb oedema, and chronic fatigue.",
    ),
    # Chest pain (angina)
    22298006: (
        "Angine de poitrine",
        "Angina pectoris",
        "L'angine de poitrine est une douleur thoracique causée par une réduction du flux sanguin vers le cœur. "
        "Elle se manifeste généralement par une douleur ou une pression dans la poitrine, "
        "irradiant parfois vers le bras gauche, la mâchoire ou l'épaule.",
        "Angina pectoris is chest pain caused by reduced blood flow to the heart. "
        "It typically presents as pain or pressure in the chest, sometimes radiating to the left arm, jaw, or shoulder.",
    ),
    # Myocardial infarction
    53741008: (
        "Infarctus du myocarde",
        "Myocardial infarction",
        "L'infarctus du myocarde est une urgence médicale causée par l'obstruction d'une artère coronaire. "
        "Il se manifeste par une douleur thoracique intense et prolongée, des sueurs, des nausées "
        "et un essoufflement. Appelez immédiatement le 15 ou le 112.",
        "Myocardial infarction is a medical emergency caused by blockage of a coronary artery. "
        "It presents with intense prolonged chest pain, sweating, nausea, and shortness of breath. "
        "Call emergency services immediately.",
    ),
    # Atrial fibrillation
    49436004: (
        "Fibrillation auriculaire",
        "Atrial fibrillation",
        "La fibrillation auriculaire est un trouble du rythme cardiaque provoquant des palpitations, "
        "un essoufflement et une fatigue. Elle peut augmenter le risque d'accident vasculaire cérébral.",
        "Atrial fibrillation is a heart rhythm disorder causing palpitations, shortness of breath, and fatigue. "
        "It can increase the risk of stroke.",
    ),
    # Hypertension
    38341003: (
        "Hypertension artérielle",
        "Hypertension",
        "L'hypertension artérielle est une élévation persistante de la pression sanguine dans les artères. "
        "Souvent asymptomatique, elle peut provoquer des maux de tête ou des bourdonnements d'oreilles "
        "et augmente le risque de maladies cardiovasculaires.",
        "Hypertension is a persistent elevation of blood pressure in the arteries. "
        "Often asymptomatic, it may cause headaches or tinnitus and increases the risk of cardiovascular disease.",
    ),
    # Pharyngitis
    62480006: (
        "Pharyngite",
        "Pharyngitis",
        "La pharyngite est une inflammation du pharynx le plus souvent d'origine virale. "
        "Elle se manifeste par des douleurs à la gorge, une gêne à la déglutition et parfois de la fièvre.",
        "Pharyngitis is an inflammation of the pharynx, most often viral in origin. "
        "It presents with sore throat, swallowing discomfort, and sometimes fever.",
    ),
    # Tonsillitis
    3116009: (
        "Amygdalite",
        "Tonsillitis",
        "L'amygdalite est une inflammation des amygdales généralement d'origine bactérienne (streptocoque) ou virale. "
        "Elle provoque une douleur intense à la gorge, de la fièvre, et des difficultés à avaler.",
        "Tonsillitis is an inflammation of the tonsils, usually bacterial (streptococcal) or viral. "
        "It causes intense sore throat, fever, and difficulty swallowing.",
    ),
    # Rhinitis / Allergic rhinitis
    363746003: (
        "Rhinite allergique",
        "Allergic rhinitis",
        "La rhinite allergique est une réaction immunitaire à des allergènes provoquant des éternuements, "
        "une congestion nasale, un écoulement nasal et des démangeaisons oculaires.",
        "Allergic rhinitis is an immune reaction to allergens causing sneezing, nasal congestion, "
        "runny nose, and itchy eyes.",
    ),
    # Common cold / Upper respiratory
    50417007: (
        "Rhinopharyngite (rhume commun)",
        "Common cold",
        "Le rhume commun est une infection virale des voies respiratoires supérieures. "
        "Il se manifeste par une congestion nasale, des éternuements, un écoulement nasal et une légère fièvre. "
        "Il guérit généralement en sept à dix jours.",
        "The common cold is a viral infection of the upper respiratory tract. "
        "It presents with nasal congestion, sneezing, runny nose, and mild fever. "
        "It typically resolves within seven to ten days.",
    ),
    # Laryngitis
    40055000: (
        "Laryngite",
        "Laryngitis",
        "La laryngite est une inflammation du larynx provoquant un enrouement ou une perte de voix, "
        "une toux sèche et parfois une gêne à la déglutition.",
        "Laryngitis is an inflammation of the larynx causing hoarseness or voice loss, "
        "dry cough, and sometimes swallowing discomfort.",
    ),
    # Migraine / Headache
    37796009: (
        "Migraine",
        "Migraine",
        "La migraine est une céphalée récurrente et invalidante souvent unilatérale, "
        "accompagnée de nausées, de vomissements et d'une sensibilité à la lumière et au bruit. "
        "Elle peut durer de quelques heures à plusieurs jours.",
        "Migraine is a recurrent and disabling headache, often one-sided, "
        "accompanied by nausea, vomiting, and sensitivity to light and noise. "
        "It can last from a few hours to several days.",
    ),
    # Tension headache
    25064002: (
        "Céphalée de tension",
        "Tension headache",
        "La céphalée de tension est la forme la plus courante de maux de tête, "
        "caractérisée par une sensation de pression ou de serrement autour de la tête. "
        "Elle est souvent liée au stress ou à une mauvaise posture.",
        "Tension headache is the most common type of headache, "
        "characterised by a sensation of pressure or tightening around the head. "
        "It is often related to stress or poor posture.",
    ),
    # Vertigo
    404640003: (
        "Vertige positionnel paroxystique bénin",
        "Benign paroxysmal positional vertigo",
        "Le vertige positionnel paroxystique bénin provoque des épisodes brefs de vertiges "
        "déclenchés par les changements de position de la tête. "
        "Il est généralement bénin et traitable par des manœuvres spécifiques.",
        "Benign paroxysmal positional vertigo causes brief episodes of dizziness "
        "triggered by head position changes. It is generally benign and treatable with specific manoeuvres.",
    ),
    # Dizziness/presyncope
    271594007: (
        "Étourdissement / Présyncope",
        "Dizziness / Presyncope",
        "Les étourdissements peuvent avoir de nombreuses causes, allant de la déshydratation "
        "à une hypotension orthostatique ou un trouble cardiaque. "
        "Une évaluation médicale est recommandée si les épisodes sont fréquents ou sévères.",
        "Dizziness can have many causes, ranging from dehydration to orthostatic hypotension or cardiac disorders. "
        "Medical evaluation is recommended if episodes are frequent or severe.",
    ),
    # Neuropathy
    47447008: (
        "Neuropathie périphérique",
        "Peripheral neuropathy",
        "La neuropathie périphérique entraîne des engourdissements, des fourmillements ou des douleurs "
        "dans les membres. Elle peut être causée par le diabète, une carence vitaminique ou d'autres conditions.",
        "Peripheral neuropathy causes numbness, tingling, or pain in the limbs. "
        "It can be caused by diabetes, vitamin deficiency, or other conditions.",
    ),
    # Gastroenteritis
    44186003: (
        "Gastro-entérite",
        "Gastroenteritis",
        "La gastro-entérite est une inflammation du tube digestif souvent d'origine virale ou bactérienne. "
        "Elle provoque des nausées, des vomissements, des diarrhées et des douleurs abdominales. "
        "Une bonne hydratation est essentielle.",
        "Gastroenteritis is an inflammation of the digestive tract, often viral or bacterial. "
        "It causes nausea, vomiting, diarrhoea, and abdominal pain. Adequate hydration is essential.",
    ),
    # Irritable bowel syndrome
    36785005: (
        "Syndrome de l'intestin irritable",
        "Irritable bowel syndrome",
        "Le syndrome de l'intestin irritable est un trouble fonctionnel digestif chronique "
        "associant douleurs abdominales, ballonnements, diarrhée et/ou constipation, "
        "sans lésion organique identifiable.",
        "Irritable bowel syndrome is a chronic functional digestive disorder "
        "combining abdominal pain, bloating, diarrhoea, and/or constipation, "
        "without identifiable organic lesion.",
    ),
    # Appendicitis
    40639003: (
        "Appendicite",
        "Appendicitis",
        "L'appendicite est une inflammation de l'appendice nécessitant une intervention chirurgicale d'urgence. "
        "Elle se manifeste par une douleur abdominale progressive localisée au niveau de la fosse iliaque droite, "
        "accompagnée de fièvre et de nausées.",
        "Appendicitis is an inflammation of the appendix requiring emergency surgery. "
        "It presents with progressive abdominal pain localized to the right iliac fossa, "
        "accompanied by fever and nausea.",
    ),
    # Gastritis / Peptic ulcer
    25374005: (
        "Gastrite",
        "Gastritis",
        "La gastrite est une inflammation de la muqueuse gastrique pouvant causer "
        "des douleurs à l'estomac, des nausées et des brûlures épigastriques. "
        "Elle peut être liée à une infection à H. pylori, à des AINS ou au stress.",
        "Gastritis is an inflammation of the gastric mucosa that can cause "
        "stomach pain, nausea, and epigastric burning. "
        "It may be linked to H. pylori infection, NSAIDs, or stress.",
    ),
    # GERD
    47693006: (
        "Reflux gastro-œsophagien",
        "Gastroesophageal reflux disease",
        "Le reflux gastro-œsophagien provoque des brûlures d'estomac et des régurgitations acides. "
        "Il peut entraîner des douleurs thoraciques et une toux chronique si non traité.",
        "Gastroesophageal reflux disease causes heartburn and acid regurgitation. "
        "It can lead to chest pain and chronic cough if left untreated.",
    ),
    # Constipation
    14760008: (
        "Constipation",
        "Constipation",
        "La constipation est définie par une fréquence des selles inférieure à trois fois par semaine "
        "ou des difficultés à l'exonération. Elle peut être fonctionnelle ou liée à un autre trouble.",
        "Constipation is defined as fewer than three bowel movements per week or difficulty with defecation. "
        "It can be functional or related to an underlying condition.",
    ),
    # Crohn's disease
    34000006: (
        "Maladie de Crohn",
        "Crohn's disease",
        "La maladie de Crohn est une maladie inflammatoire chronique de l'intestin "
        "se manifestant par des douleurs abdominales, des diarrhées, une fatigue et une perte de poids.",
        "Crohn's disease is a chronic inflammatory bowel disease "
        "presenting with abdominal pain, diarrhoea, fatigue, and weight loss.",
    ),
    # Peritonitis
    66987003: (
        "Péritonite",
        "Peritonitis",
        "La péritonite est une inflammation du péritoine, souvent secondaire à une appendicite perforée "
        "ou une autre urgence abdominale. Elle est caractérisée par des douleurs abdominales intenses, "
        "une rigidité de la paroi abdominale et de la fièvre. C'est une urgence chirurgicale.",
        "Peritonitis is an inflammation of the peritoneum, often secondary to a perforated appendix "
        "or other abdominal emergency. It is characterised by intense abdominal pain, "
        "abdominal wall rigidity, and fever. It is a surgical emergency.",
    ),
    # Cholecystitis
    235595009: (
        "Cholécystite",
        "Cholecystitis",
        "La cholécystite est une inflammation de la vésicule biliaire, souvent causée par des calculs biliaires. "
        "Elle provoque des douleurs dans le quadrant supérieur droit, de la fièvre et des nausées.",
        "Cholecystitis is an inflammation of the gallbladder, often caused by gallstones. "
        "It causes pain in the right upper quadrant, fever, and nausea.",
    ),
    # Cystitis / UTI
    40275004: (
        "Cystite / Infection urinaire basse",
        "Cystitis / Urinary tract infection",
        "La cystite est une infection bactérienne de la vessie provoquant des brûlures à la miction, "
        "une pollakiurie et parfois des urines troubles ou malodorantes.",
        "Cystitis is a bacterial infection of the bladder causing burning on urination, "
        "frequent urination, and sometimes cloudy or malodorous urine.",
    ),
    # Urinary frequency
    75365009: (
        "Pollakiurie / Syndrome mictionnel",
        "Urinary frequency syndrome",
        "La pollakiurie (mictions fréquentes) peut être le signe d'une infection urinaire, "
        "d'une hyperactivité vésicale, d'un trouble prostatique ou d'un diabète.",
        "Urinary frequency can be a sign of urinary tract infection, "
        "overactive bladder, prostatic disorder, or diabetes.",
    ),
    # Urinary retention
    53335003: (
        "Rétention urinaire",
        "Urinary retention",
        "La rétention urinaire est l'incapacité à vider complètement la vessie. "
        "Elle peut être aiguë ou chronique et nécessite une évaluation médicale.",
        "Urinary retention is the inability to completely empty the bladder. "
        "It can be acute or chronic and requires medical evaluation.",
    ),
    # Dermatitis / Eczema
    402234004: (
        "Eczéma atopique",
        "Atopic dermatitis",
        "L'eczéma atopique est une dermatose inflammatoire chronique caractérisée par des plaques "
        "rouges, des démangeaisons et une peau sèche. Il est souvent associé à des allergies.",
        "Atopic dermatitis is a chronic inflammatory skin condition characterised by red patches, "
        "itching, and dry skin. It is often associated with allergies.",
    ),
    # Urticaria
    238717005: (
        "Urticaire",
        "Urticaria",
        "L'urticaire est une réaction cutanée allergique ou idiopathique provoquant des plaques "
        "rouges et prurigineuses. Elle peut être aiguë ou chronique.",
        "Urticaria is an allergic or idiopathic skin reaction causing red, itchy welts. "
        "It can be acute or chronic.",
    ),
    # Psoriasis
    9014002: (
        "Psoriasis",
        "Psoriasis",
        "Le psoriasis est une maladie inflammatoire cutanée chronique se manifestant par des plaques "
        "érythémato-squameuses. Il peut être associé à une arthrite psoriasique.",
        "Psoriasis is a chronic inflammatory skin disease presenting with erythematous scaly plaques. "
        "It can be associated with psoriatic arthritis.",
    ),
    # Herpes zoster
    27325007: (
        "Zona (herpès zoster)",
        "Herpes zoster (shingles)",
        "Le zona est une réactivation du virus varicelle-zona provoquant une éruption cutanée "
        "douloureuse localisée en bande, souvent précédée de douleurs ou de brûlures.",
        "Shingles is a reactivation of the varicella-zoster virus causing a painful banded skin rash, "
        "often preceded by pain or burning sensations.",
    ),
    # Anxiety
    197480006: (
        "Trouble anxieux",
        "Anxiety disorder",
        "Le trouble anxieux se manifeste par une inquiétude excessive, des palpitations, "
        "une tension musculaire et des difficultés de concentration. "
        "Une thérapie cognitivo-comportementale et/ou un traitement médicamenteux peut être indiqué.",
        "Anxiety disorder presents with excessive worry, palpitations, "
        "muscle tension, and difficulty concentrating. "
        "Cognitive-behavioural therapy and/or medication may be indicated.",
    ),
    # Panic disorder
    309475007: (
        "Trouble panique",
        "Panic disorder",
        "Le trouble panique est caractérisé par des attaques de panique récurrentes : "
        "palpitations intenses, essoufflement, sensation de mort imminente et vertiges. "
        "Il est traitable par thérapie et médicaments.",
        "Panic disorder is characterised by recurrent panic attacks: "
        "intense palpitations, shortness of breath, sense of impending doom, and dizziness. "
        "It is treatable with therapy and medication.",
    ),
    # Depression
    35489007: (
        "Dépression",
        "Depression",
        "La dépression est un trouble de l'humeur caractérisé par une tristesse persistante, "
        "une perte d'intérêt, des troubles du sommeil et de la fatigue. "
        "Elle nécessite une prise en charge médicale et psychologique.",
        "Depression is a mood disorder characterised by persistent sadness, "
        "loss of interest, sleep disturbances, and fatigue. "
        "It requires medical and psychological support.",
    ),
    # Insomnia
    56717001: (
        "Insomnie",
        "Insomnia",
        "L'insomnie est une difficulté à s'endormir ou à maintenir le sommeil. "
        "Elle peut être transitoire ou chronique et altérer significativement la qualité de vie.",
        "Insomnia is difficulty falling or staying asleep. "
        "It can be transient or chronic and significantly impair quality of life.",
    ),
    # Diabetes type 2
    73211009: (
        "Diabète de type 2",
        "Type 2 diabetes mellitus",
        "Le diabète de type 2 est une maladie métabolique caractérisée par une hyperglycémie chronique "
        "due à une résistance à l'insuline. Il peut provoquer fatigue, soif excessive et perte de poids.",
        "Type 2 diabetes mellitus is a metabolic disease characterised by chronic hyperglycaemia "
        "due to insulin resistance. It can cause fatigue, excessive thirst, and weight loss.",
    ),
    # Diabetes type 1
    44054006: (
        "Diabète de type 1",
        "Type 1 diabetes mellitus",
        "Le diabète de type 1 est une maladie auto-immune caractérisée par la destruction des cellules bêta "
        "du pancréas. Il nécessite une insulinothérapie à vie.",
        "Type 1 diabetes mellitus is an autoimmune disease characterised by destruction of pancreatic beta cells. "
        "It requires lifelong insulin therapy.",
    ),
    # Obesity
    238131007: (
        "Obésité",
        "Obesity",
        "L'obésité est un excès de masse grasse corporelle pouvant entraîner de nombreuses complications "
        "cardiovasculaires, métaboliques et articulaires.",
        "Obesity is an excess of body fat that can lead to numerous cardiovascular, "
        "metabolic, and joint complications.",
    ),
    # Dyslipidaemia
    302870006: (
        "Dyslipidémie",
        "Dyslipidaemia",
        "La dyslipidémie est une anomalie des taux de lipides sanguins (cholestérol, triglycérides). "
        "Elle augmente le risque cardiovasculaire et peut être traitée par régime et médicaments.",
        "Dyslipidaemia is an abnormality in blood lipid levels (cholesterol, triglycerides). "
        "It increases cardiovascular risk and can be treated with diet and medication.",
    ),
    # Fatigue / Asthenia
    84229001: (
        "Asthénie (fatigue chronique)",
        "Chronic fatigue",
        "L'asthénie est une fatigue persistante non soulagée par le repos, pouvant être liée "
        "à de nombreuses affections : anémie, hypothyroïdie, dépression, infection chronique ou cancer.",
        "Chronic fatigue is persistent tiredness not relieved by rest, which may be linked to "
        "numerous conditions: anaemia, hypothyroidism, depression, chronic infection, or malignancy.",
    ),
    # Anaemia
    271737000: (
        "Anémie",
        "Anaemia",
        "L'anémie est une diminution des globules rouges ou de l'hémoglobine entraînant "
        "une fatigue, une pâleur, des palpitations et un essoufflement à l'effort.",
        "Anaemia is a decrease in red blood cells or haemoglobin causing "
        "fatigue, pallor, palpitations, and dyspnoea on exertion.",
    ),
    # Lymphadenopathy
    182888003: (
        "Adénopathie",
        "Lymphadenopathy",
        "L'adénopathie est un gonflement des ganglions lymphatiques pouvant être la conséquence "
        "d'une infection, d'une inflammation ou plus rarement d'un processus néoplasique.",
        "Lymphadenopathy is a swelling of the lymph nodes that can result from infection, "
        "inflammation, or rarely a neoplastic process.",
    ),
    # Malignancy
    363346000: (
        "Néoplasme malin",
        "Malignant neoplasm",
        "Un néoplasme malin désigne un cancer. Les symptômes varient selon le type et la localisation. "
        "Une perte de poids inexpliquée, des douleurs persistantes ou des ganglions doivent inciter "
        "à consulter rapidement.",
        "A malignant neoplasm refers to cancer. Symptoms vary by type and location. "
        "Unexplained weight loss, persistent pain, or swollen nodes should prompt prompt medical evaluation.",
    ),
    # Back pain
    279039007: (
        "Lombalgie",
        "Low back pain",
        "La lombalgie est une douleur dans le bas du dos pouvant être aiguë ou chronique. "
        "Elle est souvent musculo-squelettique et peut être aggravée par l'effort ou les mauvaises postures.",
        "Low back pain is pain in the lower back that can be acute or chronic. "
        "It is often musculoskeletal and may be worsened by exertion or poor posture.",
    ),
    # Fibromyalgia
    203082005: (
        "Fibromyalgie",
        "Fibromyalgia",
        "La fibromyalgie est un syndrome de douleurs musculaires diffuses chroniques "
        "associé à une fatigue, des troubles du sommeil et des troubles cognitifs.",
        "Fibromyalgia is a syndrome of chronic widespread muscle pain "
        "associated with fatigue, sleep disturbances, and cognitive difficulties.",
    ),
    # Arthralgia
    69896004: (
        "Arthralgie",
        "Arthralgia",
        "L'arthralgie désigne des douleurs articulaires sans inflammation visible. "
        "Elle peut être liée à une infection virale, une arthrose ou d'autres maladies rhumatologiques.",
        "Arthralgia refers to joint pain without visible inflammation. "
        "It can be linked to viral infection, osteoarthritis, or other rheumatological conditions.",
    ),
    # Rheumatoid arthritis
    396275006: (
        "Polyarthrite rhumatoïde",
        "Rheumatoid arthritis",
        "La polyarthrite rhumatoïde est une maladie inflammatoire auto-immune "
        "touchant les articulations de façon symétrique, provoquant douleurs, gonflement et raideur matinale.",
        "Rheumatoid arthritis is an autoimmune inflammatory disease "
        "affecting joints symmetrically, causing pain, swelling, and morning stiffness.",
    ),
    # Osteoarthritis
    3723001: (
        "Arthrose",
        "Osteoarthritis",
        "L'arthrose est une maladie articulaire dégénérative causant des douleurs, "
        "une raideur et une réduction des mouvements, particulièrement dans les hanches, genoux et mains.",
        "Osteoarthritis is a degenerative joint disease causing pain, "
        "stiffness, and reduced movement, particularly in the hips, knees, and hands.",
    ),
    # Dermatitis (general)
    271807003: (
        "Dermatite",
        "Dermatitis",
        "La dermatite est une inflammation cutanée provoquant rougeurs, démangeaisons et parfois "
        "des cloques. Elle peut être d'origine allergique, irritative ou infectieuse.",
        "Dermatitis is skin inflammation causing redness, itching, and sometimes blisters. "
        "It can be allergic, irritant, or infectious in origin.",
    ),
    # Allergic reaction
    414029004: (
        "Réaction allergique",
        "Allergic reaction",
        "Une réaction allergique est une réponse immunitaire excessive à un allergène. "
        "Elle peut provoquer une éruption cutanée, des démangeaisons, un œdème ou, dans les cas graves, "
        "un choc anaphylactique nécessitant une assistance médicale immédiate.",
        "An allergic reaction is an excessive immune response to an allergen. "
        "It can cause a rash, itching, oedema, or in severe cases "
        "anaphylactic shock requiring immediate medical attention.",
    ),
    # Weight loss (sign)
    307649006: (
        "Perte de poids inexpliquée",
        "Unexplained weight loss",
        "Une perte de poids inexpliquée peut signaler une maladie sous-jacente grave "
        "comme un cancer, une infection chronique, un diabète décompensé ou une maladie digestive.",
        "Unexplained weight loss can signal a serious underlying disease "
        "such as cancer, chronic infection, decompensated diabetes, or digestive disease.",
    ),
    # Lymphoma
    188340000: (
        "Lymphome",
        "Lymphoma",
        "Un lymphome est un cancer du système lymphatique pouvant se manifester par "
        "des ganglions gonflés, de la fièvre, des sueurs nocturnes et une perte de poids.",
        "Lymphoma is a cancer of the lymphatic system that can present with "
        "swollen lymph nodes, fever, night sweats, and weight loss.",
    ),
    # Stroke / CVA
    230690007: (
        "Accident vasculaire cérébral (AVC)",
        "Stroke",
        "L'AVC est une urgence médicale causée par une interruption du flux sanguin cérébral. "
        "Il peut provoquer une paralysie, des troubles de la parole, une perte de vision ou de conscience. "
        "Appelez immédiatement le 15 ou le 112.",
        "Stroke is a medical emergency caused by interruption of cerebral blood flow. "
        "It can cause paralysis, speech disturbance, vision loss, or loss of consciousness. "
        "Call emergency services immediately.",
    ),
    # TIA
    266257000: (
        "Accident ischémique transitoire (AIT)",
        "Transient ischaemic attack",
        "L'AIT est un épisode bref de dysfonctionnement neurologique dû à une ischémie cérébrale transitoire. "
        "Il est souvent précurseur d'un AVC et nécessite une évaluation médicale urgente.",
        "A transient ischaemic attack is a brief episode of neurological dysfunction "
        "due to transient cerebral ischaemia. It often precedes a stroke and requires urgent evaluation.",
    ),
    # Epilepsy
    41339005: (
        "Épilepsie",
        "Epilepsy",
        "L'épilepsie est un trouble neurologique caractérisé par des crises récurrentes. "
        "Les crises peuvent se manifester par des convulsions, des absences ou des comportements inhabituels.",
        "Epilepsy is a neurological disorder characterised by recurrent seizures. "
        "Seizures can present as convulsions, absences, or unusual behaviours.",
    ),
    # Acute respiratory distress
    28055006: (
        "Syndrome de détresse respiratoire aiguë",
        "Acute respiratory distress syndrome",
        "Le SDRA est une insuffisance respiratoire grave nécessitant une hospitalisation d'urgence. "
        "Il se manifeste par un essoufflement sévère, une cyanose et une hypoxémie.",
        "ARDS is a severe respiratory failure requiring emergency hospitalisation. "
        "It presents with severe dyspnoea, cyanosis, and hypoxaemia.",
    ),
    # Dyslipidaemia (alt code)
    302835009: (
        "Hypercholestérolémie",
        "Hypercholesterolaemia",
        "L'hypercholestérolémie est une élévation du taux de cholestérol dans le sang "
        "augmentant le risque cardiovasculaire. Elle est souvent asymptomatique.",
        "Hypercholesterolaemia is an elevated blood cholesterol level "
        "that increases cardiovascular risk. It is often asymptomatic.",
    ),
    # Renal failure
    90688005: (
        "Insuffisance rénale",
        "Renal failure",
        "L'insuffisance rénale est une altération de la fonction des reins pouvant entraîner "
        "une rétention d'eau, une hypertension et une accumulation de toxines.",
        "Renal failure is an impairment of kidney function that can cause "
        "fluid retention, hypertension, and accumulation of toxins.",
    ),
    # Renal calculus
    64766004: (
        "Colique néphrétique",
        "Renal colic",
        "La colique néphrétique est une douleur intense causée par le passage d'un calcul rénal. "
        "Elle se localise dans le flanc et peut irradier vers l'aine, accompagnée parfois d'hématurie.",
        "Renal colic is intense pain caused by the passage of a kidney stone. "
        "It is localised in the flank and can radiate to the groin, sometimes with haematuria.",
    ),
}

_DEFAULT_TEXT: dict[str, tuple[str, str]] = {
    "fr": (
        "Condition médicale compatible avec les symptômes décrits.",
        "Une évaluation par un professionnel de santé est recommandée pour confirmer ce diagnostic.",
    ),
    "en": (
        "Medical condition compatible with the described symptoms.",
        "Evaluation by a healthcare professional is recommended to confirm this diagnosis.",
    ),
}


def get_disorder_text(concept_id: int, lang: str) -> tuple[str, str]:
    """Return (name, clinical_paragraph) for concept_id in the requested language."""
    entry = _DISORDER_TEXT.get(concept_id)
    if entry:
        if lang == "fr":
            return entry[0], entry[2]
        return entry[1], entry[3]
    # Fallback for unknown concepts
    d = _DEFAULT_TEXT.get(lang, _DEFAULT_TEXT["en"])
    return f"Concept {concept_id}", d[0] + " " + d[1]


# ── Natural language output builder ──────────────────────────────────────────

def build_summary(
    matched_terms: list[str],
    negated_terms: list[str],
    intensity_notes: list[tuple[str, str, str]],  # (term, label_fr, label_en)
    diagnostics: list[dict],
    lang: str,
) -> str:
    """Generate a clinical summary paragraph in *lang*."""

    if lang == "fr":
        return _summary_fr(matched_terms, negated_terms, intensity_notes, diagnostics)
    return _summary_en(matched_terms, negated_terms, intensity_notes, diagnostics)


def build_disorder_description(
    disorder: dict,
    votes: int,
    total_terms: int,
    lang: str,
) -> str:
    """Return a rich clinical paragraph for a single disorder."""
    cid = disorder["concept_id"]
    _, paragraph = get_disorder_text(cid, lang)
    return paragraph


def _fmt_term_fr(term: str, intensity: str) -> str:
    """Format a symptom term with its intensity label as a French noun phrase."""
    if intensity:
        return f"{term} {intensity}"  # e.g. "fièvre légère", "douleur sévère"
    return term  # plain term, no inflection attempted


def _summary_fr(matched, negated, intensity_notes, diagnostics) -> str:
    parts: list[str] = []

    # Opening — what the patient presents with
    if matched:
        intensity_map = {t: lf for t, lf, _ in intensity_notes}
        symp_phrases = [_fmt_term_fr(t, intensity_map.get(t, "")) for t in matched[:5]]
        if len(symp_phrases) > 1:
            symp_str = ", ".join(symp_phrases[:-1]) + " et " + symp_phrases[-1]
        else:
            symp_str = symp_phrases[0]
        parts.append(f"Le patient présente les symptômes suivants : {symp_str}.")
    else:
        parts.append("Les symptômes décrits ont été analysés.")

    # Explicitly mention what is absent
    if negated:
        absent_str = ", ".join(negated[:3])
        parts.append(f"En revanche, {absent_str} {'ont été' if len(negated) > 1 else 'a été'} explicitement exclu{'s' if len(negated) > 1 else ''} du tableau clinique.")

    # Hypotheses
    if diagnostics:
        top = diagnostics[0]
        top_name = top.get("name_fr") or top.get("name", "")
        conf = top.get("confidence", 0)
        if conf >= 55:
            certainty = "très compatibles"
        elif conf >= 35:
            certainty = "compatibles"
        else:
            certainty = "possiblement compatibles"
        parts.append(
            f"Ces symptômes sont {certainty} avec {top_name}."
            + (" D'autres diagnostics différentiels méritent également d'être considérés." if len(diagnostics) > 1 else "")
        )

    # Disclaimer
    parts.append(
        "Ces informations sont fournies à titre indicatif et ne remplacent pas une consultation médicale. "
        "Consultez un professionnel de santé pour un diagnostic précis."
    )

    return " ".join(parts)


def _summary_en(matched, negated, intensity_notes, diagnostics) -> str:
    parts: list[str] = []

    if matched:
        intensity_map = {t: le for t, _, le in intensity_notes}
        symp_phrases = []
        for t in matched[:5]:
            intensity = intensity_map.get(t, "")
            label = f"{intensity} {t}" if intensity else t
            symp_phrases.append(label)
        if len(symp_phrases) > 1:
            symp_str = ", ".join(symp_phrases[:-1]) + " and " + symp_phrases[-1]
        else:
            symp_str = symp_phrases[0]
        parts.append(f"The patient presents with {symp_str}.")
    else:
        parts.append("The described symptoms have been analysed.")

    if negated:
        absent_str = ", ".join(negated[:3])
        verb = "have" if len(negated) > 1 else "has"
        parts.append(f"Notably, {absent_str} {verb} been explicitly excluded from the clinical picture.")

    if diagnostics:
        top = diagnostics[0]
        top_name = top.get("name", "")
        conf = top.get("confidence", 0)
        if conf >= 55:
            certainty = "highly compatible"
        elif conf >= 35:
            certainty = "compatible"
        else:
            certainty = "possibly compatible"
        parts.append(
            f"These symptoms are {certainty} with {top_name}."
            + (" Other differential diagnoses should also be considered." if len(diagnostics) > 1 else "")
        )

    parts.append(
        "This information is provided for informational purposes only and does not replace a medical consultation. "
        "Please consult a healthcare professional for an accurate diagnosis."
    )

    return " ".join(parts)
