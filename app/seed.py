import random

from models import db, Prijava

IMENA = ["Ana", "Luka", "Maja", "Jan", "Nika", "Žan", "Eva", "Nejc", "Lara", "Tim",
         "Sara", "Jaka", "Zala", "Miha", "Tjaša", "Rok", "Neža", "Gal", "Pia", "Vid"]
PRIIMKI = ["Novak", "Horvat", "Kovačič", "Krajnc", "Zupančič", "Potočnik", "Kovač",
           "Mlakar", "Vidmar", "Golob", "Turk", "Kos", "Božič", "Kralj", "Zupan"]
RAZREDI = ["4.a", "4.b", "4.c", "4.d", "4.e"]
ALERGIJE = [None, None, None, None, "oreščki", "jajca", "školjke"]


def napolni(stevilo=30):
    """Doda testne prijave. Vrne število dodanih prijav."""
    if Prijava.query.count() > 0:
        return 0

    rnd = random.Random(42)  # vedno isti podatki
    for i in range(stevilo):
        ime = rnd.choice(IMENA)
        priimek = rnd.choice(PRIIMKI)
        st_oseb = rnd.randint(1, 6)
        vegi = rnd.randint(0, st_oseb // 2)
        db.session.add(Prijava(
            ime=ime,
            priimek=priimek,
            email=f"dijak{i + 1}@example.com",
            razred=RAZREDI[i % len(RAZREDI)],
            st_oseb=st_oseb,
            st_vegetarijansko=vegi,
            st_vegansko=rnd.randint(0, 1) if st_oseb - vegi > 1 else 0,
            st_brez_glutena=rnd.randint(0, 1) if rnd.random() < 0.2 else 0,
            st_brez_laktoze=rnd.randint(0, 1) if rnd.random() < 0.2 else 0,
            alergije=rnd.choice(ALERGIJE),
        ))
    db.session.commit()
    return stevilo
