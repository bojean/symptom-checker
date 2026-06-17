-- SNOMED CT concepts seed — common symptoms, diseases, findings
-- Sources: SNOMED CT International Edition (public knowledge)

CREATE EXTENSION IF NOT EXISTS pg_trgm;

CREATE TABLE IF NOT EXISTS snomed_local (
  concept_id   BIGINT  PRIMARY KEY,
  label_en     TEXT    NOT NULL,
  label_fr     TEXT    NOT NULL,
  semantic_tag TEXT    NOT NULL,
  icd10        TEXT
);

CREATE INDEX IF NOT EXISTS snomed_local_en_trgm ON snomed_local USING gin (label_en  gin_trgm_ops);
CREATE INDEX IF NOT EXISTS snomed_local_fr_trgm ON snomed_local USING gin (label_fr  gin_trgm_ops);
CREATE INDEX IF NOT EXISTS snomed_local_tag_idx  ON snomed_local (semantic_tag);

INSERT INTO snomed_local (concept_id, label_en, label_fr, semantic_tag, icd10) VALUES

-- ── SYMPTOMS & FINDINGS ──────────────────────────────────────────────────
(386661006, 'Fever',                        'Fièvre',                           'finding',  'R50.9'),
(25064002,  'Headache',                     'Céphalée',                         'finding',  'R51'),
(57676002,  'Joint pain',                   'Douleur articulaire',              'finding',  'M25.5'),
(22253000,  'Pain',                         'Douleur',                          'finding',  'R52'),
(267036007, 'Dyspnea',                      'Dyspnée',                          'finding',  'R06.0'),
(49727002,  'Cough',                        'Toux',                             'finding',  'R05'),
(11833005,  'Dry cough',                    'Toux sèche',                       'finding',  'R05'),
(62315008,  'Diarrhea',                     'Diarrhée',                         'finding',  'R19.7'),
(422587007, 'Nausea',                       'Nausée',                           'finding',  'R11.0'),
(422400008, 'Vomiting',                     'Vomissement',                      'finding',  'R11.1'),
(16932000,  'Nausea and vomiting',          'Nausées et vomissements',          'finding',  'R11'),
(84229001,  'Fatigue',                      'Fatigue',                          'finding',  'R53.8'),
(13791008,  'Asthenia',                     'Asthénie',                         'finding',  'R53.1'),
(230145002, 'Difficulty breathing',         'Difficultés respiratoires',        'finding',  'R06.0'),
(267102003, 'Sore throat',                  'Mal de gorge',                     'finding',  'R07.0'),
(271807003, 'Skin rash',                    'Éruption cutanée',                 'finding',  'R21'),
(68962001,  'Muscle pain',                  'Douleur musculaire',               'finding',  'M79.1'),
(44169009,  'Loss of smell',                'Perte de l''odorat',               'finding',  'R43.0'),
(36955009,  'Loss of taste',                'Perte du goût',                    'finding',  'R43.2'),
(21522001,  'Abdominal pain',               'Douleur abdominale',               'finding',  'R10.9'),
(247592009, 'Palpitations',                 'Palpitations',                     'finding',  'R00.2'),
(404640003, 'Vertigo',                      'Vertige',                          'finding',  'R42'),
(271594007, 'Dizziness',                    'Étourdissements',                  'finding',  'R42'),
(193699007, 'Tinnitus',                     'Acouphènes',                       'finding',  'H93.1'),
(29857009,  'Chest pain',                   'Douleur thoracique',               'finding',  'R07.9'),
(699448007, 'Chest tightness',              'Oppression thoracique',            'finding',  'R07.4'),
(267064002, 'Urinary frequency',            'Pollakiurie',                      'finding',  'R35.0'),
(49650001,  'Dysuria',                      'Dysurie',                          'finding',  'R30.0'),
(95891005,  'Night sweats',                 'Sueurs nocturnes',                 'finding',  'R61'),
(8943002,   'Tremor',                       'Tremblement',                      'finding',  'R25.1'),
(57354009,  'Shortness of breath',          'Essoufflement',                    'finding',  'R06.0'),
(70153002,  'Hoarseness',                   'Enrouement',                       'finding',  'R49.0'),
(247372002, 'Nasal congestion',             'Congestion nasale',                'finding',  'R09.8'),
(64531003,  'Nasal discharge',              'Rhinorrhée',                       'finding',  'R09.8'),
(182888003, 'Swollen lymph nodes',          'Ganglions lymphatiques enflés',    'finding',  'R59'),
(248491001, 'Swelling of limb',             'Gonflement d''un membre',          'finding',  'R60.0'),
(279039007, 'Low back pain',                'Lombalgie',                        'finding',  'M54.5'),
(198432007, 'Vaginal discharge',            'Leucorrhées',                      'finding',  'N89.8'),

-- ── RESPIRATORY ───────────────────────────────────────────────────────────
(840544004, 'COVID-19',                     'COVID-19',                         'disorder', 'U07.1'),
(6142004,   'Influenza',                    'Grippe',                           'disorder', 'J11'),
(233604007, 'Pneumonia',                    'Pneumonie',                        'disorder', 'J18'),
(195967001, 'Asthma',                       'Asthme',                           'disorder', 'J45'),
(13645005,  'COPD',                         'Bronchopneumopathie chronique obstructive', 'disorder', 'J44'),
(50417007,  'Upper respiratory infection',  'Infection des voies respiratoires supérieures', 'disorder', 'J06'),
(195724001, 'Acute bronchitis',             'Bronchite aiguë',                  'disorder', 'J20'),
(10509002,  'Acute sinusitis',              'Sinusite aiguë',                   'disorder', 'J01'),
(363746003, 'Allergic rhinitis',            'Rhinite allergique',               'disorder', 'J30'),
(70995007,  'Pulmonary embolism',           'Embolie pulmonaire',               'disorder', 'I26'),
(57514007,  'Bronchiectasis',               'Bronchectasie',                    'disorder', 'J47'),
(373945007, 'Community-acquired pneumonia', 'Pneumonie communautaire',          'disorder', 'J18.9'),
(40122008,  'Pneumonitis',                  'Pneumopathie',                     'disorder', 'J70'),

-- ── CARDIOVASCULAR ────────────────────────────────────────────────────────
(22298006,  'Myocardial infarction',        'Infarctus du myocarde',            'disorder', 'I21'),
(53741008,  'Coronary artery disease',      'Maladie coronarienne',             'disorder', 'I25'),
(38341003,  'Hypertension',                 'Hypertension artérielle',          'disorder', 'I10'),
(84114007,  'Heart failure',                'Insuffisance cardiaque',           'disorder', 'I50'),
(49436004,  'Atrial fibrillation',          'Fibrillation auriculaire',         'disorder', 'I48'),
(230690007, 'Stroke',                       'Accident vasculaire cérébral',     'disorder', 'I64'),
(266257000, 'Transient ischemic attack',    'Accident ischémique transitoire',  'disorder', 'G45'),
(41339005,  'Deep vein thrombosis',         'Thrombose veineuse profonde',      'disorder', 'I82.4'),
(48447003,  'Chronic venous insufficiency', 'Insuffisance veineuse chronique',  'disorder', 'I87'),
(432504007, 'Cerebral infarction',          'Infarctus cérébral',               'disorder', 'I63'),

-- ── GASTROINTESTINAL ──────────────────────────────────────────────────────
(44186003,  'Gastroenteritis',              'Gastro-entérite',                  'disorder', 'A09'),
(66987003,  'Cholecystitis',                'Cholécystite',                     'disorder', 'K81'),
(235595009, 'Pancreatitis',                 'Pancréatite',                      'disorder', 'K85'),
(34000006,  'Crohn disease',                'Maladie de Crohn',                 'disorder', 'K50'),
(64766004,  'Ulcerative colitis',           'Rectocolite hémorragique',         'disorder', 'K51'),
(40639003,  'Acute appendicitis',           'Appendicite aiguë',                'disorder', 'K35'),
(25374005,  'Gastritis',                    'Gastrite',                         'disorder', 'K29'),
(44989007,  'Peptic ulcer',                 'Ulcère gastroduodénal',            'disorder', 'K27'),
(14760008,  'Constipation',                 'Constipation',                     'disorder', 'K59.0'),
(47693006,  'GERD',                         'Reflux gastro-œsophagien',         'disorder', 'K21'),
(36785005,  'Irritable bowel syndrome',     'Syndrome de l''intestin irritable','disorder', 'K58'),
(24526004,  'Inflammatory bowel disease',   'Maladie inflammatoire de l''intestin', 'disorder', 'K50'),

-- ── NEUROLOGICAL ──────────────────────────────────────────────────────────
(37796009,  'Migraine',                     'Migraine',                         'disorder', 'G43'),
(84757009,  'Epilepsy',                     'Épilepsie',                        'disorder', 'G40'),
(26929004,  'Alzheimer disease',            'Maladie d''Alzheimer',             'disorder', 'G30'),
(24700007,  'Multiple sclerosis',           'Sclérose en plaques',              'disorder', 'G35'),
(49049000,  'Parkinson disease',            'Maladie de Parkinson',             'disorder', 'G20'),
(57653000,  'Meningitis',                   'Méningite',                        'disorder', 'G03'),
(47447008,  'Peripheral neuropathy',        'Neuropathie périphérique',         'disorder', 'G62'),
(28055006,  'Encephalitis',                 'Encéphalite',                      'disorder', 'G04'),
(425390006, 'Bell''s palsy',               'Paralysie faciale a frigore',      'disorder', 'G51.0'),

-- ── MUSCULOSKELETAL ───────────────────────────────────────────────────────
(69896004,  'Rheumatoid arthritis',         'Polyarthrite rhumatoïde',          'disorder', 'M05'),
(396275006, 'Osteoarthritis',               'Arthrose',                         'disorder', 'M15'),
(203082005, 'Fibromyalgia',                 'Fibromyalgie',                     'disorder', 'M79.7'),
(3723001,   'Arthritis',                    'Arthrite',                         'disorder', 'M13'),
(225544001, 'Muscle strain',                'Élongation musculaire',            'disorder', 'M62.6'),

-- ── ENDOCRINE / METABOLIC ─────────────────────────────────────────────────
(73211009,  'Diabetes mellitus',            'Diabète sucré',                    'disorder', 'E14'),
(44054006,  'Type 2 diabetes mellitus',     'Diabète de type 2',                'disorder', 'E11'),
(46635009,  'Type 1 diabetes mellitus',     'Diabète de type 1',                'disorder', 'E10'),
(40930008,  'Hypothyroidism',               'Hypothyroïdie',                    'disorder', 'E03'),
(34486009,  'Hyperthyroidism',              'Hyperthyroïdie',                   'disorder', 'E05'),
(238131007, 'Obesity',                      'Obésité',                          'disorder', 'E66'),
(302870006, 'Hypercholesterolemia',         'Hypercholestérolémie',             'disorder', 'E78.0'),
(237602007, 'Metabolic syndrome',           'Syndrome métabolique',             'disorder', 'E88.8'),

-- ── INFECTIOUS DISEASES ───────────────────────────────────────────────────
(77506005,  'Sepsis',                       'Sepsis',                           'disorder', 'A41'),
(75365009,  'Urinary tract infection',      'Infection urinaire',               'disorder', 'N39.0'),
(302835009, 'Pyelonephritis',               'Pyélonéphrite',                    'disorder', 'N12'),
(56717001,  'Tuberculosis',                 'Tuberculose',                      'disorder', 'A15'),
(18099001,  'Rubella',                      'Rubéole',                          'disorder', 'B06'),
(14189004,  'Measles',                      'Rougeole',                         'disorder', 'B05'),
(27836007,  'Pertussis',                    'Coqueluche',                       'disorder', 'A37'),
(66071002,  'Hepatitis B',                  'Hépatite B',                       'disorder', 'B18.1'),
(50711007,  'Hepatitis C',                  'Hépatite C',                       'disorder', 'B18.2'),
(186706003, 'HIV infection',                'Infection VIH',                    'disorder', 'B20'),
(125665001, 'Erysipelas',                   'Érysipèle',                        'disorder', 'A46'),
(111852003, 'Candidiasis',                  'Candidose',                        'disorder', 'B37'),

-- ── DERMATOLOGICAL ────────────────────────────────────────────────────────
(414029004, 'Atopic dermatitis',            'Dermatite atopique',               'disorder', 'L20'),
(9014002,   'Psoriasis',                    'Psoriasis',                        'disorder', 'L40'),
(238717005, 'Urticaria',                    'Urticaire',                        'disorder', 'L50'),
(402234004, 'Eczema',                       'Eczéma',                           'disorder', 'L30'),
(4448006,   'Acne',                         'Acné',                             'disorder', 'L70'),
(27325007,  'Herpes zoster',                'Zona',                             'disorder', 'B02'),
(19841006,  'Herpes simplex',               'Herpès simplex',                   'disorder', 'B00'),
(238781002, 'Seborrheic dermatitis',        'Dermatite séborrhéique',           'disorder', 'L21'),
(128045006, 'Cellulitis',                   'Cellulite infectieuse',            'disorder', 'L03'),

-- ── MENTAL HEALTH ─────────────────────────────────────────────────────────
(35489007,  'Depressive disorder',          'Dépression',                       'disorder', 'F32'),
(197480006, 'Anxiety disorder',             'Trouble anxieux',                  'disorder', 'F41'),
(58214004,  'Schizophrenia',                'Schizophrénie',                    'disorder', 'F20'),
(13746004,  'Bipolar disorder',             'Trouble bipolaire',                'disorder', 'F31'),
(309475007, 'Panic disorder',               'Trouble panique',                  'disorder', 'F41.0'),
(47505003,  'PTSD',                         'Syndrome de stress post-traumatique', 'disorder', 'F43.1'),
(72366004,  'Eating disorder',              'Trouble des conduites alimentaires','disorder', 'F50'),

-- ── UROLOGICAL / NEPHROLOGY ───────────────────────────────────────────────
(40275004,  'Cystitis',                     'Cystite',                          'disorder', 'N30'),
(90688005,  'Chronic kidney disease',       'Insuffisance rénale chronique',    'disorder', 'N18'),
(95570007,  'Kidney stone',                 'Calcul rénal',                     'disorder', 'N20'),
(53335003,  'Benign prostatic hyperplasia', 'Hypertrophie bénigne de la prostate', 'disorder', 'N40'),

-- ── HAEMATOLOGY ───────────────────────────────────────────────────────────
(271737000, 'Anemia',                       'Anémie',                           'disorder', 'D64'),
(36923009,  'Iron deficiency anemia',       'Anémie ferriprive',                'disorder', 'D50'),
(13092008,  'Leukemia',                     'Leucémie',                         'disorder', 'C91'),
(363346000, 'Malignant neoplasm',           'Néoplasme malin',                  'disorder', 'C80'),
(188340000, 'Lymphoma',                     'Lymphome',                         'disorder', 'C85'),

-- ── ENT / OPHTHALMOLOGY ───────────────────────────────────────────────────
(193570009, 'Conjunctivitis',               'Conjonctivite',                    'disorder', 'H10'),
(362975007, 'Glaucoma',                     'Glaucome',                         'disorder', 'H40'),
(95722004,  'Otitis media',                 'Otite moyenne',                    'disorder', 'H66'),
(62480006,  'Pharyngitis',                  'Pharyngite',                       'disorder', 'J02'),
(3116009,   'Tonsillitis',                  'Amygdalite',                       'disorder', 'J03'),
(40055000,  'Laryngitis',                   'Laryngite',                        'disorder', 'J04'),
(195881009, 'Acute otitis externa',         'Otite externe aiguë',             'disorder', 'H60'),

-- ── GYNAECOLOGY ───────────────────────────────────────────────────────────
(34801009,  'Endometriosis',                'Endométriose',                     'disorder', 'N80'),
(309529002, 'Ovarian cyst',                 'Kyste ovarien',                    'disorder', 'N83'),
(414413001, 'Premenstrual syndrome',        'Syndrome prémenstruel',            'disorder', 'N94.3')

ON CONFLICT (concept_id) DO UPDATE
  SET label_en = EXCLUDED.label_en,
      label_fr = EXCLUDED.label_fr,
      semantic_tag = EXCLUDED.semantic_tag,
      icd10 = EXCLUDED.icd10;
