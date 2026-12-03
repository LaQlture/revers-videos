OUTPUT = "revers07_netflix.mp4"
TOTAL = 70.7  # voix eleven_v4 (68,96 s) ; 74.0 avec la voix Turbo de test

# Corrections de la transcription (la voix dit bien le texte du script)
FIXES = [("DVDs", "DVD"), ("esture.", "est sûr :"), ("2", "deux"), ("Quickster.", "Qwikster."), ("Quickster", "Qwikster"),
         ("partentent", "partent"), ("perdu", "perdus"), ("trois", "3", 0)]

# DA Revers : le gros chiffre d'ouverture s'affiche en TITRE et sert de sous-titre -> la 1re phrase n'est pas sous-titrée
SUB_TITLE_FIRST = True
SUB_PHRASES = [
    "800 000 abonnés perdus en 3 mois.", "À cause d'une seule décision.", "Juillet 2011.", "Netflix va très bien.",
    "Pour 10 dollars par mois,", "tu reçois des DVD", "par la poste.", "Et tu regardes des films", "en streaming.",
    "Mais son patron,", "Reed Hastings, en est sûr :", "l'avenir, c'est le streaming.", "Alors il sépare",
    "les deux offres.", "Pour garder les deux,", "il faut maintenant payer", "16 dollars.", "60 % plus cher,",
    "du jour au lendemain.", "Les clients sont furieux.", "Le 18 septembre,", "Hastings s'excuse…",
    "et annonce encore pire.", "Les DVD vont partir", "dans une nouvelle entreprise,", "appelée Qwikster.",
    "Un autre site,", "un autre compte,", "une autre facture.", "C'est la goutte d'eau.", "Internet se moque,",
    "les abonnés partent,", "et l'action s'effondre", "de plus de 70 %", "en quelques mois.", "Le 10 octobre,",
    "Qwikster est abandonné.", "23 jours après son annonce.", "Sans avoir jamais ouvert.", "Le plus fou ?",
    "Hastings avait raison", "sur le fond.", "Aujourd'hui, Netflix compte", "plus de 325 millions d'abonnés…",
    "en streaming.", "Il voulait juste aller trop vite.", "Et toi, tu resterais abonné", "si ton abonnement",
    "augmentait de 60 % ?", "Abonne-toi pour la prochaine histoire.",
]

SUB_KEYWORDS = {"furieux": "red", "pire": "red", "seffondre": "red", "abandonné": "red", "perdus": "red",
                "cher": "red", "raison": "green", "bien": "green"}
