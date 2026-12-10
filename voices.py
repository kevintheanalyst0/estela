VOICES_BY_COUNTRY = {
    "República Dominicana": [("edge:es-DO-EmilioNeural", "Emilio (H) — nube"), ("edge:es-DO-RamonaNeural", "Ramona (M) — nube")],
    "España": [("edge:es-ES-AlvaroNeural", "Álvaro (H) — nube"), ("edge:es-ES-ElviraNeural", "Elvira (M) — nube"), ("edge:es-ES-XimenaNeural", "Ximena (M) — nube")],
    "México": [("edge:es-MX-JorgeNeural", "Jorge (H) — nube"), ("edge:es-MX-DaliaNeural", "Dalia (M) — nube")],
    "Argentina": [("edge:es-AR-TomasNeural", "Tomás (H) — nube"), ("edge:es-AR-ElenaNeural", "Elena (M) — nube")],
    "Colombia": [("edge:es-CO-GonzaloNeural", "Gonzalo (H) — nube"), ("edge:es-CO-SalomeNeural", "Salomé (M) — nube")],
    "Estados Unidos (español)": [("edge:es-US-AlonsoNeural", "Alonso (H) — nube"), ("edge:es-US-PalomaNeural", "Paloma (M) — nube")],
    "Venezuela": [("edge:es-VE-SebastianNeural", "Sebastián (H) — nube"), ("edge:es-VE-PaolaNeural", "Paola (M) — nube")],
    "Cuba": [("edge:es-CU-ManuelNeural", "Manuel (H) — nube"), ("edge:es-CU-BelkysNeural", "Belkys (M) — nube")],
    "Puerto Rico": [("edge:es-PR-VictorNeural", "Víctor (H) — nube"), ("edge:es-PR-KarinaNeural", "Karina (M) — nube")],
    "Perú": [("edge:es-PE-AlexNeural", "Alex (H) — nube"), ("edge:es-PE-CamilaNeural", "Camila (M) — nube")],
    "Chile": [("edge:es-CL-LorenzoNeural", "Lorenzo (H) — nube"), ("edge:es-CL-CatalinaNeural", "Catalina (M) — nube")],
    "Ecuador": [("edge:es-EC-LuisNeural", "Luis (H) — nube"), ("edge:es-EC-AndreaNeural", "Andrea (M) — nube")],
    "Guatemala": [("edge:es-GT-AndresNeural", "Andrés (H) — nube"), ("edge:es-GT-MartaNeural", "Marta (M) — nube")],
    "Costa Rica": [("edge:es-CR-JuanNeural", "Juan (H) — nube"), ("edge:es-CR-MariaNeural", "María (M) — nube")],
    "Panamá": [("edge:es-PA-RobertoNeural", "Roberto (H) — nube"), ("edge:es-PA-MargaritaNeural", "Margarita (M) — nube")],
    "Uruguay": [("edge:es-UY-MateoNeural", "Mateo (H) — nube"), ("edge:es-UY-ValentinaNeural", "Valentina (M) — nube")],
    "Paraguay": [("edge:es-PY-MarioNeural", "Mario (H) — nube"), ("edge:es-PY-TaniaNeural", "Tania (M) — nube")],
    "Bolivia": [("edge:es-BO-MarceloNeural", "Marcelo (H) — nube"), ("edge:es-BO-SofiaNeural", "Sofía (M) — nube")],
    "Honduras": [("edge:es-HN-CarlosNeural", "Carlos (H) — nube"), ("edge:es-HN-KarlaNeural", "Karla (M) — nube")],
    "El Salvador": [("edge:es-SV-RodrigoNeural", "Rodrigo (H) — nube"), ("edge:es-SV-LorenaNeural", "Lorena (M) — nube")],
    "Nicaragua": [("edge:es-NI-FedericoNeural", "Federico (H) — nube"), ("edge:es-NI-YolandaNeural", "Yolanda (M) — nube")],
    "Guinea Ecuatorial": [("edge:es-GQ-JavierNeural", "Javier (H) — nube"), ("edge:es-GQ-TeresaNeural", "Teresa (M) — nube")],
    "Piper (100% local, sin internet)": [
        ("piper:es_MX-claude-high", "Claude — México (H)"),
        ("piper:es_AR-daniela-high", "Daniela — Argentina (M)"),
        ("piper:es_ES-davefx-medium", "Davefx — España (H)"),
    ],
}

DEFAULT_VOICE = "edge:es-DO-EmilioNeural"

ALL_VOICE_IDS = {vid for voices in VOICES_BY_COUNTRY.values() for vid, _ in voices}
