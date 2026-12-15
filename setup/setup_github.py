import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import naloge

KOREN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATOTEKA_STANJA = os.path.join(KOREN, "setup", ".stanje.json")

stanje = {}
opozorila = []


def shrani_stanje():
    f = open(DATOTEKA_STANJA, "w")
    json.dump(stanje, f, indent=2, ensure_ascii=False)
    f.close()


def nalozi_stanje():
    global stanje
    if os.path.exists(DATOTEKA_STANJA):
        stanje = json.load(open(DATOTEKA_STANJA))


def gh(args, vhod=None, preveri=True):
    r = subprocess.run(["gh"] + args, input=vhod, capture_output=True, text=True)
    if preveri and r.returncode != 0:
        print("NAPAKA: gh " + " ".join(args[:4]))
        print(r.stderr.strip())
        if "403" in r.stderr or "scope" in r.stderr.lower() or "permission" in r.stderr.lower():
            print("Morda manjkajo pravice. Poženi:")
            print("  gh auth refresh -h github.com -s admin:org,project,workflow")
        sys.exit(1)
    return r


def gh_json(args, vhod=None):
    r = gh(args, vhod)
    return json.loads(r.stdout)


def graphql(poizvedba, spremenljivke, preveri=True):
    telo = json.dumps({"query": poizvedba, "variables": spremenljivke})
    r = gh(["api", "graphql", "--input", "-"], vhod=telo, preveri=False)
    try:
        odgovor = json.loads(r.stdout)
    except ValueError:
        odgovor = {"errors": [{"message": r.stderr.strip()}]}
    if "errors" in odgovor and preveri:
        print("NAPAKA GraphQL: " + str(odgovor["errors"]))
        sys.exit(1)
    return odgovor


def git(args, preveri=True):
    r = subprocess.run(["git"] + args, cwd=KOREN, capture_output=True, text=True)
    if preveri and r.returncode != 0:
        print("NAPAKA: git " + " ".join(args))
        print(r.stderr.strip())
        sys.exit(1)
    return r


def korak(besedilo):
    print("")
    print("== " + besedilo)


def preveri_prijavo(org):
    korak("Preverjam prijavo v GitHub")
    r = gh(["auth", "status"], preveri=False)
    if r.returncode != 0:
        print("Nisi prijavljen. Poženi: gh auth login")
        sys.exit(1)
    uporabnik = gh(["api", "user", "-q", ".login"]).stdout.strip()
    print("Prijavljen kot " + uporabnik)
    r = gh(["api", "orgs/" + org], preveri=False)
    if r.returncode != 0:
        print("Organizacija " + org + " ne obstaja ali nimaš dostopa.")
        print("Ustvari jo tukaj: https://github.com/account/organizations/new?plan=free")
        sys.exit(1)
    return uporabnik


def repozitorij(org, repo, javen):
    korak("Repozitorij " + org + "/" + repo)
    r = gh(["repo", "view", org + "/" + repo], preveri=False)
    if r.returncode != 0:
        vidnost = "--public"
        if not javen:
            vidnost = "--private"
        gh(["repo", "create", org + "/" + repo, vidnost, "--description", "Spletna prijava na maturantski ples (Flask, PostgreSQL, Docker)"])
        print("Ustvarjen")
    else:
        print("Že obstaja")
    gh(["repo", "edit", org + "/" + repo, "--enable-issues", "--enable-wiki", "--enable-projects",
        "--delete-branch-on-merge", "--enable-squash-merge", "--enable-merge-commit=false", "--enable-rebase-merge=false"])
    print("Nastavitve: issues, wiki, squash merge, brisanje vej po združitvi")


def zamenjaj_organizacijo(org, repo):
    for ime in ["docs/wiki/Prvi-koraki.md", "README.md"]:
        pot = os.path.join(KOREN, ime)
        besedilo = open(pot).read()
        besedilo = besedilo.replace("ORGANIZACIJA/maturantski-ples", org + "/" + repo)
        open(pot, "w").write(besedilo)


def potisni_kodo(org, repo):
    korak("Nalagam kodo na GitHub")
    if stanje.get("koda"):
        print("Že naloženo")
        return
    zamenjaj_organizacijo(org, repo)
    gh(["auth", "setup-git"])
    if not os.path.exists(os.path.join(KOREN, ".git")):
        git(["init", "-b", "main"])
    git(["add", "-A"])
    r = git(["status", "--porcelain"])
    if r.stdout.strip() != "":
        git(["commit", "-m", "chore: osnovna struktura projekta (Flask, PostgreSQL, Docker, CI)"])
    r = git(["remote"], preveri=False)
    if "origin" not in r.stdout.split():
        git(["remote", "add", "origin", "https://github.com/" + org + "/" + repo + ".git"])
    git(["push", "-u", "origin", "main"])
    stanje["koda"] = True
    shrani_stanje()
    print("Koda je na veji main")


def oznake(org, repo):
    korak("Oznake (labels)")
    for o in naloge.OZNAKE:
        gh(["label", "create", o[0], "-R", org + "/" + repo, "--color", o[1], "--description", o[2], "--force"])
    print("Ustvarjenih " + str(len(naloge.OZNAKE)) + " oznak")


def mejniki(org, repo):
    korak("Mejniki (milestones)")
    obstojeci = gh_json(["api", "repos/" + org + "/" + repo + "/milestones?state=all&per_page=100"])
    imena = []
    for m in obstojeci:
        imena.append(m["title"])
    for kljuc in naloge.MEJNIKI:
        m = naloge.MEJNIKI[kljuc]
        if m["naziv"] in imena:
            print("Že obstaja: " + m["naziv"])
            continue
        gh(["api", "repos/" + org + "/" + repo + "/milestones", "-f", "title=" + m["naziv"],
            "-f", "due_on=" + m["rok"] + "T12:00:00Z", "-f", "description=" + m["opis"]])
        print("Ustvarjen: " + m["naziv"] + " (" + m["rok"] + ")")


def ekipe(org, repo, uporabnik):
    korak("Ekipe (Teams) za vloge")
    for e in naloge.EKIPE:
        slug = e["ime"].lower().replace(" ", "-")
        r = gh(["api", "orgs/" + org + "/teams/" + slug], preveri=False)
        if r.returncode != 0:
            odgovor = gh_json(["api", "orgs/" + org + "/teams", "-f", "name=" + e["ime"], "-f", "description=" + e["opis"], "-f", "privacy=closed"])
            slug = odgovor["slug"]
            print("Ustvarjena ekipa: " + e["ime"])
            if not e["jaz"]:
                gh(["api", "-X", "DELETE", "orgs/" + org + "/teams/" + slug + "/memberships/" + uporabnik], preveri=False)
        else:
            print("Že obstaja: " + e["ime"])
        gh(["api", "-X", "PUT", "orgs/" + org + "/teams/" + slug + "/repos/" + org + "/" + repo, "-f", "permission=push"])


POIZVEDBA_POLJA = """
query($id: ID!) {
  node(id: $id) {
    ... on ProjectV2 {
      fields(first: 50) {
        nodes {
          ... on ProjectV2Field { id name dataType }
          ... on ProjectV2SingleSelectField { id name dataType options { id name } }
          ... on ProjectV2IterationField { id name dataType configuration { iterations { id title startDate duration } } }
        }
      }
    }
  }
}
"""

USTVARI_POLJE = """
mutation($p: ID!, $ime: String!, $tip: ProjectV2CustomFieldType!, $moznosti: [ProjectV2SingleSelectFieldOptionInput!]) {
  createProjectV2Field(input: {projectId: $p, name: $ime, dataType: $tip, singleSelectOptions: $moznosti}) {
    projectV2Field { ... on ProjectV2FieldCommon { id } }
  }
}
"""

USTVARI_SPRINT = """
mutation($p: ID!, $cfg: ProjectV2IterationFieldConfigurationInput!) {
  createProjectV2Field(input: {projectId: $p, name: "Sprint", dataType: ITERATION, iterationConfiguration: $cfg}) {
    projectV2Field { ... on ProjectV2FieldCommon { id } }
  }
}
"""


def preberi_polja(projekt_id):
    odgovor = graphql(POIZVEDBA_POLJA, {"id": projekt_id})
    polja = {}
    for p in odgovor["data"]["node"]["fields"]["nodes"]:
        if "name" in p:
            polja[p["name"]] = p
    return polja


def projekt(org, repo):
    korak("GitHub Project")
    seznam = gh_json(["project", "list", "--owner", org, "--format", "json", "--limit", "100"])
    p = None
    for x in seznam.get("projects", []):
        if x["title"] == "Maturantski ples":
            p = x
    if p == None:
        p = gh_json(["project", "create", "--owner", org, "--title", "Maturantski ples", "--format", "json"])
        print("Ustvarjen projekt #" + str(p["number"]))
    else:
        print("Že obstaja projekt #" + str(p["number"]))
    stevilka = str(p["number"])
    r = gh(["project", "link", stevilka, "--owner", org, "--repo", org + "/" + repo], preveri=False)
    if r.returncode != 0:
        print("Povezava z repozitorijem ni uspela: " + r.stderr.strip()[:200])
        opozorila.append("Project poveži z repozitorijem ročno (repo -> Projects -> Link a project).")
    opis = ("Plan dela za spletno prijavo na maturantski ples. "
            "Sprinti se končajo na dan tedenskega poročila (sreda). "
            "Pravila dela so v CONTRIBUTING.md, dokumentacija v Wikiju.")
    gh(["project", "edit", stevilka, "--owner", org, "--description", opis], preveri=False)
    return stevilka, p["id"]


def polja(projekt_id):
    korak("Polja v projektu")
    obstojeca = preberi_polja(projekt_id)
    nova = [
        ("Prioriteta", "SINGLE_SELECT", [("Must", "RED"), ("Should", "YELLOW")]),
        ("Področje", "SINGLE_SELECT", [(x, "GRAY") for x in naloge.PODROCJA]),
        ("Ocena (ure)", "NUMBER", None),
        ("Začetek", "DATE", None),
        ("Rok", "DATE", None),
    ]
    barve = ["BLUE", "GREEN", "YELLOW", "ORANGE", "RED", "PINK", "PURPLE", "GRAY"]
    for ime, tip, moznosti in nova:
        if ime in obstojeca:
            print("Že obstaja: " + ime)
            continue
        spr = {"p": projekt_id, "ime": ime, "tip": tip}
        if moznosti != None:
            seznam = []
            i = 0
            for m in moznosti:
                barva = m[1]
                if ime == "Področje":
                    barva = barve[i % len(barve)]
                seznam.append({"name": m[0], "color": barva, "description": ""})
                i = i + 1
            spr["moznosti"] = seznam
        graphql(USTVARI_POLJE, spr)
        print("Ustvarjeno: " + ime)

    if "Sprint" not in obstojeca:
        iteracije = []
        for s in naloge.SPRINTI:
            iteracije.append({"title": s["naziv"], "startDate": s["zacetek"], "duration": s["dni"]})
        cfg = {"startDate": naloge.SPRINTI[0]["zacetek"], "duration": 7, "iterations": iteracije}
        odgovor = graphql(USTVARI_SPRINT, {"p": projekt_id, "cfg": cfg}, preveri=False)
        if "errors" in odgovor:
            print("Sprintov ni bilo mogoče ustvariti samodejno: " + str(odgovor["errors"])[:200])
            opozorila.append("Polje Sprint ustvari ročno (Project -> + -> New field -> Iteration) z datumi iz Wiki strani Načrt dela, nato skripto poženi še enkrat.")
        else:
            print("Ustvarjeni sprinti: " + ", ".join([s["naziv"] for s in naloge.SPRINTI]))
    else:
        print("Že obstaja: Sprint")
    return preberi_polja(projekt_id)


def moznost(polje, ime):
    for o in polje.get("options", []):
        if o["name"] == ime:
            return o["id"]
    return None


def sprint_id(polja_projekta, indeks):
    if "Sprint" not in polja_projekta:
        return None
    iteracije = polja_projekta["Sprint"]["configuration"]["iterations"]
    naziv = naloge.SPRINTI[indeks]["naziv"]
    for it in iteracije:
        if it["title"] == naziv:
            return it["id"]
    return None


def nastavi_polja(projekt_id, element, polja_projekta, podatki):
    osnova = ["project", "item-edit", "--id", element, "--project-id", projekt_id]
    if "prioriteta" in podatki:
        o = moznost(polja_projekta["Prioriteta"], podatki["prioriteta"])
        gh(osnova + ["--field-id", polja_projekta["Prioriteta"]["id"], "--single-select-option-id", o])
    if "podrocje" in podatki:
        o = moznost(polja_projekta["Področje"], podatki["podrocje"])
        gh(osnova + ["--field-id", polja_projekta["Področje"]["id"], "--single-select-option-id", o])
    if "ure" in podatki:
        gh(osnova + ["--field-id", polja_projekta["Ocena (ure)"]["id"], "--number", str(podatki["ure"])])
    if "zacetek" in podatki:
        gh(osnova + ["--field-id", polja_projekta["Začetek"]["id"], "--date", podatki["zacetek"]])
    if "rok" in podatki:
        gh(osnova + ["--field-id", polja_projekta["Rok"]["id"], "--date", podatki["rok"]])
    if "sprint" in podatki:
        s = sprint_id(polja_projekta, podatki["sprint"])
        if s != None:
            gh(osnova + ["--field-id", polja_projekta["Sprint"]["id"], "--iteration-id", s])
    if "status" in podatki:
        o = moznost(polja_projekta["Status"], podatki["status"])
        if o != None:
            gh(osnova + ["--field-id", polja_projekta["Status"]["id"], "--single-select-option-id", o])


def ustvari_issue(org, repo, naslov, opis, oznake_issue, mejnik, dodeli):
    if "issues" not in stanje:
        stanje["issues"] = {}
    if naslov in stanje["issues"]:
        return stanje["issues"][naslov], False
    args = ["issue", "create", "-R", org + "/" + repo, "--title", naslov, "--body", opis,
            "--milestone", naloge.MEJNIKI[mejnik]["naziv"]]
    for o in oznake_issue:
        args = args + ["--label", o]
    if dodeli != None:
        args = args + ["--assignee", dodeli]
    url = gh(args).stdout.strip().split("\n")[-1]
    st = url.rsplit("/", 1)[1]
    podatki = gh_json(["api", "repos/" + org + "/" + repo + "/issues/" + st])
    issue = {"stevilka": st, "id": podatki["id"], "node_id": podatki["node_id"], "url": url, "element": None, "polja": False, "povezan": False}
    stanje["issues"][naslov] = issue
    shrani_stanje()
    return issue, True


def dodaj_v_projekt(org, stevilka, issue):
    if issue["element"] == None:
        odgovor = gh_json(["project", "item-add", stevilka, "--owner", org, "--url", issue["url"], "--format", "json"])
        issue["element"] = odgovor["id"]
        shrani_stanje()


def naloge_in_epici(org, repo, stevilka, projekt_id, polja_projekta, uporabnik):
    korak("Naloge (issues) z podnalogami")
    skupaj = 0
    for e in naloge.EPICI:
        opis = e["opis"] + "\n\nPodnaloge so spodaj (Sub-issues). Napredek se vidi v Projectu."
        epic, nov = ustvari_issue(org, repo, e["naslov"], opis, ["epic", e["podrocje"].lower()], e["mejnik"], None)
        dodaj_v_projekt(org, stevilka, epic)
        if not epic["polja"]:
            nastavi_polja(projekt_id, epic["element"], polja_projekta,
                          {"prioriteta": "Must", "podrocje": e["podrocje"], "zacetek": e["zacetek"], "rok": e["rok"]})
            epic["polja"] = True
            shrani_stanje()
        print("Epic #" + epic["stevilka"] + " " + e["naslov"])
        for x in e["naloge"]:
            dodeli = None
            if x["vodja"]:
                dodeli = uporabnik
            besedilo = x["opis"] + "\n\n---\nPrioriteta: " + x["prioriteta"] + " | Ocena: " + str(x["ure"]) + " h | Rok: " + x["rok"]
            issue, nov = ustvari_issue(org, repo, x["naslov"], besedilo, x["oznake"], x["mejnik"], dodeli)
            if not issue["povezan"]:
                r = gh(["api", "-X", "POST", "repos/" + org + "/" + repo + "/issues/" + epic["stevilka"] + "/sub_issues",
                        "-F", "sub_issue_id=" + str(issue["id"])], preveri=False)
                if r.returncode != 0:
                    opozorila.append("Podnaloge (sub-issues) ni bilo mogoče povezati za #" + issue["stevilka"] + ", poveži ročno v epicu #" + epic["stevilka"] + ".")
                    print("   Povezava ni uspela: " + r.stderr.strip()[:200])
                else:
                    issue["povezan"] = True
                    shrani_stanje()
            dodaj_v_projekt(org, stevilka, issue)
            if not issue["polja"]:
                nastavi_polja(projekt_id, issue["element"], polja_projekta,
                              {"prioriteta": x["prioriteta"], "podrocje": x["podrocje"], "ure": x["ure"],
                               "zacetek": x["zacetek"], "rok": x["rok"], "sprint": x["sprint"], "status": "Todo"})
                issue["polja"] = "Sprint" in polja_projekta
                shrani_stanje()
            print("   #" + issue["stevilka"] + " " + x["naslov"])
            skupaj = skupaj + 1
    print("Skupaj nalog: " + str(skupaj))


def pripni_izbiro_vlog():
    korak("Pripenjam nalogo Izbira vlog")
    issue = stanje.get("issues", {}).get("Izbira vlog")
    if issue == None:
        return
    odgovor = graphql("mutation($id: ID!) { pinIssue(input: {issueId: $id}) { issue { number } } }", {"id": issue["node_id"]}, preveri=False)
    if "errors" in odgovor:
        opozorila.append("Nalogo Izbira vlog pripni ročno (odpri issue -> Pin issue).")
    else:
        print("Pripeto")


def zascita_veje(org, repo):
    korak("Zaščita veje main")
    pravila = {
        "required_status_checks": {"strict": False, "contexts": ["test"]},
        "enforce_admins": False,
        "required_pull_request_reviews": {"required_approving_review_count": 1, "dismiss_stale_reviews": False},
        "restrictions": None,
        "allow_force_pushes": False,
        "allow_deletions": False,
    }
    r = gh(["api", "-X", "PUT", "repos/" + org + "/" + repo + "/branches/main/protection", "--input", "-"], vhod=json.dumps(pravila), preveri=False)
    if r.returncode != 0:
        print("Ni uspelo: " + r.stderr.strip()[:200])
        opozorila.append("Zaščita veje main ni nastavljena. Pri zasebnem repozitoriju rabiš GitHub Pro (brezplačen s Student Developer Pack) ali javen repozitorij.")
    else:
        print("main: PR + 1 odobritev + zeleni testi")


def wiki(org, repo):
    korak("Wiki")
    zamenjaj_organizacijo(org, repo)
    mapa = tempfile.mkdtemp()
    r = subprocess.run(["git", "clone", "https://github.com/" + org + "/" + repo + ".wiki.git", mapa], capture_output=True, text=True)
    if r.returncode != 0:
        print("Wiki še ne obstaja.")
        opozorila.append("Wiki: odpri https://github.com/" + org + "/" + repo + "/wiki, klikni Create the first page in Save, nato poženi: python setup/setup_github.py --org " + org + " --samo-wiki")
        return
    izvor = os.path.join(KOREN, "docs", "wiki")
    for ime in os.listdir(izvor):
        shutil.copy(os.path.join(izvor, ime), os.path.join(mapa, ime))
    subprocess.run(["git", "add", "-A"], cwd=mapa)
    subprocess.run(["git", "commit", "-m", "docs: osnovne strani wikija"], cwd=mapa, capture_output=True)
    r = subprocess.run(["git", "push"], cwd=mapa, capture_output=True, text=True)
    if r.returncode != 0:
        opozorila.append("Wiki ni bil naložen: " + r.stderr.strip()[:200])
    else:
        print("Naloženih " + str(len(os.listdir(izvor))) + " strani")
    shutil.rmtree(mapa, ignore_errors=True)


def main():
    parser = argparse.ArgumentParser(description="Postavi GitHub organizacijo za projekt Maturantski ples")
    parser.add_argument("--org", required=True, help="ime GitHub organizacije")
    parser.add_argument("--repo", default="maturantski-ples")
    parser.add_argument("--zasebno", action="store_true", help="zaseben repozitorij (rabi GitHub Pro za wiki in zaščito vej)")
    parser.add_argument("--samo-wiki", action="store_true")
    a = parser.parse_args()

    nalozi_stanje()
    uporabnik = preveri_prijavo(a.org)

    if a.samo_wiki:
        wiki(a.org, a.repo)
    else:
        repozitorij(a.org, a.repo, not a.zasebno)
        potisni_kodo(a.org, a.repo)
        oznake(a.org, a.repo)
        mejniki(a.org, a.repo)
        ekipe(a.org, a.repo, uporabnik)
        stevilka, projekt_id = projekt(a.org, a.repo)
        polja_projekta = polja(projekt_id)
        naloge_in_epici(a.org, a.repo, stevilka, projekt_id, polja_projekta, uporabnik)
        pripni_izbiro_vlog()
        zascita_veje(a.org, a.repo)
        wiki(a.org, a.repo)
        print("")
        print("Project: https://github.com/orgs/" + a.org + "/projects/" + stevilka)

    print("Repozitorij: https://github.com/" + a.org + "/" + a.repo)
    if len(opozorila) > 0:
        print("")
        print("Še ročno:")
        for o in opozorila:
            print(" - " + o)
    print("")
    print("Končano.")


main()
