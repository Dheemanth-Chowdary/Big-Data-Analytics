# MediAlert results

Data: FDA adverse event reports, 2026q2 2026q3

| Measure | Result |
|---|---|
| Raw data in HDFS | 508.9 MB |
| Reports loaded (DEMO) | 843,863 |
| Medicine rows (DRUG) | 3,210,211 |
| Reaction rows (REAC) | 2,756,954 |
| Medicines studied | 103 |
| Old case versions removed | 33,517 (3.97%) |
| Deleted cases removed | 904 |
| Reports with a studied medicine | 503,802 |
| Very long reports removed | 40,089 |
| Repeated reports removed | 18,618 (4.01%) |
| Clean reports used | 445,095 |
| MapReduce output rows | 878,150 |
| Medicine pairs scored | 455 |
| Pair and reaction scores | 3,034 |
| Scores above 1 | 2,307 |
| Scores above 2 | 786 |
| HBase lookup, median | 13.0 ms |
| HBase lookup, slowest | 59.1 ms |
| Module times 1 to 5 | 173 s, 454 s, 36 s, 207 s, 67 s |
| Total time | 15.6 minutes |

Rules: a report may list at most 5 studied medicines and 20 reactions.
A score needs at least 20 reports of the reaction with the pair,
and at least 10 with one of the medicines alone.

## Known interactions

| medicine_a | medicine_b | reaction | reports | pair_score | result |
|---|---|---|---|---|---|
| ASPIRIN | WARFARIN | GASTROINTESTINAL HAEMORRHAGE | 3 |  | Too few reports to score |
| ASPIRIN | CLOPIDOGREL | GASTROINTESTINAL HAEMORRHAGE | 42 | 3.49 | Higher with the pair |
| APIXABAN | ASPIRIN | GASTROINTESTINAL HAEMORRHAGE | 13 |  | Too few reports to score |
| LISINOPRIL | SPIRONOLACTONE | HYPERKALAEMIA | 3 |  | Too few reports to score |
| AMLODIPINE | SIMVASTATIN | RHABDOMYOLYSIS | 1 |  | Too few reports to score |
| CLARITHROMYCIN | SIMVASTATIN | RHABDOMYOLYSIS | 2 |  | Too few reports to score |
| SERTRALINE | TRAMADOL | SEROTONIN SYNDROME | 1 |  | Too few reports to score |
| FUROSEMIDE | LISINOPRIL | ACUTE KIDNEY INJURY | 2 |  | Too few reports to score |
| ALPRAZOLAM | OXYCODONE | RESPIRATORY DEPRESSION | 4 |  | Too few reports to score |
| ASPIRIN | IBUPROFEN | GASTROINTESTINAL HAEMORRHAGE | 7 |  | Too few reports to score |
| INSULIN GLARGINE | SEMAGLUTIDE | HYPOGLYCAEMIA | 19 |  | Too few reports to score |

## Ten highest scores

| medicine_a | medicine_b | reaction | pair_reaction_reports | pair_score |
|---|---|---|---|---|
| IBUPROFEN | TRAZODONE | DISTRIBUTIVE SHOCK | 20 | 111.37 |
| ACETAMINOPHEN | METHYLPREDNISOLONE | EAR PRURITUS | 68 | 103.97 |
| ACETAMINOPHEN | RITUXIMAB | THROAT IRRITATION | 132 | 58.28 |
| ABATACEPT | CYCLOSPORINE | POST TRANSPLANT LYMPHOPROLIFERATIVE DISORDER | 24 | 54.35 |
| DIPHENHYDRAMINE | RITUXIMAB | EAR PRURITUS | 64 | 47.03 |
| ACETAMINOPHEN | METHYLPREDNISOLONE | THROAT IRRITATION | 127 | 42.72 |
| ASPIRIN | CLOPIDOGREL | VASCULAR STENT THROMBOSIS | 39 | 39.48 |
| CYCLOSPORINE | MONTELUKAST | ANGIOEDEMA | 21 | 37.89 |
| SEMAGLUTIDE | TIRZEPATIDE | GASTROINTESTINAL HYPOMOTILITY | 38 | 35.85 |
| BUPROPION | QUETIAPINE | HAEMODYNAMIC INSTABILITY | 24 | 31.3 |

A high score is a pattern to investigate. It does not prove that the medicines caused the reaction.
Often the illness explains it. For example, aspirin and clopidogrel are given together after a stent,
so stent problems are reported with that pair because of the heart disease being treated.
