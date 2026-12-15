from flask import Flask, render_template, request, redirect, url_for
import json
import os

app = Flask(__name__)

DATOTEKA = "avtomobili.json"

# Podatke ob zagonu preberemo iz JSON datoteke.
def nalozi_avtomobile():
    if os.path.exists(DATOTEKA):
        with open(DATOTEKA, "r", encoding="utf-8") as datoteka:
            podatki = json.load(datoteka)
            return {int(id_avta): avto for id_avta, avto in podatki.items()}

    # Začetni primeri, ki se pokažejo ob prvem zagonu.
    return {
        1: {
            "znamka": "Chevrolet",
            "model": "Camaro",
            "leto": 2017,
            "gorivo": "Bencin",
            "tip": "Športni",
            "moc": 275,
            "oprema": ["Usnjeni sedeži", "Bluetooth", "Športni način"]
        },
        2: {
            "znamka": "Ford",
            "model": "Fiesta",
            "leto": 2013,
            "gorivo": "Bencin",
            "tip": "Mestni",
            "moc": 125,
            "oprema": ["Klimatska naprava", "Bluetooth"]
        }
    }


avtomobili = nalozi_avtomobile()


# Shranjevanje slovarja v JSON datoteko.
def shrani_avtomobile():
    with open(DATOTEKA, "w", encoding="utf-8") as datoteka:
        json.dump(avtomobili, datoteka, ensure_ascii=False, indent=4)


@app.route("/", methods=["GET", "POST"])
def index():
    napaka = ""

    if request.method == "POST":
        znamka = request.form.get("znamka", "").strip()
        model = request.form.get("model", "").strip()
        leto = request.form.get("leto", "").strip()
        gorivo = request.form.get("gorivo", "")
        tip = request.form.get("tip", "")
        moc = request.form.get("moc", "").strip()
        oprema_besedilo = request.form.get("oprema", "").strip()

        # Preverjanje, ali so obvezna polja izpolnjena.
        if znamka == "" or model == "" or leto == "" or moc == "":
            napaka = "Izpolni znamko, model, letnik in moč avtomobila."
        elif not leto.isdigit() or not moc.isdigit():
            napaka = "Letnik in moč morata biti zapisani s številkami."
        elif int(leto) < 1886 or int(leto) > 2100 or int(moc) <= 0:
            napaka = "Preveri letnik in moč avtomobila."

        if napaka == "":
            # Oprema, ločena z vejicami, se spremeni v seznam.
            oprema = []
            for element in oprema_besedilo.split(","):
                element = element.strip()
                if element != "":
                    oprema.append(element)

            # Ustvarimo nov ID in dodamo avtomobil v slovar.
            if avtomobili:
                nov_id = max(avtomobili) + 1
            else:
                nov_id = 1

            avtomobili[nov_id] = {
                "znamka": znamka,
                "model": model,
                "leto": int(leto),
                "gorivo": gorivo,
                "tip": tip,
                "moc": int(moc),
                "oprema": oprema
            }

            shrani_avtomobile()
            return redirect(url_for("index"))

    # Filtriranje po tipu avtomobila.
    izbran_tip = request.args.get("tip", "")
    iskanje = request.args.get("iskanje", "").strip().lower()
    razvrsti = request.args.get("razvrsti", "znamka")

    prikazani = {}
    for id_avta, avto in avtomobili.items():
        ustreza_tipu = izbran_tip == "" or avto["tip"] == izbran_tip
        ime_avta = (avto["znamka"] + " " + avto["model"]).lower()
        ustreza_iskanju = iskanje == "" or iskanje in ime_avta

        if ustreza_tipu and ustreza_iskanju:
            prikazani[id_avta] = avto

    # Razvrščanje seznama.
    if razvrsti == "leto":
        prikazani = dict(sorted(prikazani.items(), key=lambda par: par[1]["leto"]))
    elif razvrsti == "moc":
        prikazani = dict(sorted(prikazani.items(), key=lambda par: par[1]["moc"], reverse=True))
    else:
        prikazani = dict(sorted(prikazani.items(), key=lambda par: par[1]["znamka"].lower()))

    return render_template(
        "index.html",
        avtomobili=prikazani,
        napaka=napaka,
        izbran_tip=izbran_tip,
        iskanje=iskanje,
        razvrsti=razvrsti,
        stevilo=len(avtomobili)
    )


@app.route("/avto/<int:id_avta>")
def avto(id_avta):
    if id_avta not in avtomobili:
        return "Ta avtomobil ne obstaja.", 404

    return render_template("avto.html", avto=avtomobili[id_avta], id_avta=id_avta)


@app.route("/uredi/<int:id_avta>", methods=["GET", "POST"])
def uredi(id_avta):
    if id_avta not in avtomobili:
        return "Ta avtomobil ne obstaja.", 404

    napaka = ""
    avto = avtomobili[id_avta]

    if request.method == "POST":
        znamka = request.form.get("znamka", "").strip()
        model = request.form.get("model", "").strip()
        leto = request.form.get("leto", "").strip()
        gorivo = request.form.get("gorivo", "")
        tip = request.form.get("tip", "")
        moc = request.form.get("moc", "").strip()
        oprema_besedilo = request.form.get("oprema", "").strip()

        if znamka == "" or model == "" or leto == "" or moc == "":
            napaka = "Izpolni znamko, model, letnik in moč."
        elif not leto.isdigit() or not moc.isdigit():
            napaka = "Letnik in moč morata biti številki."
        elif int(leto) < 1886 or int(leto) > 2100 or int(moc) <= 0:
            napaka = "Preveri letnik in moč avtomobila."

        if napaka == "":
            oprema = []
            for element in oprema_besedilo.split(","):
                element = element.strip()
                if element != "":
                    oprema.append(element)

            avtomobili[id_avta] = {
                "znamka": znamka,
                "model": model,
                "leto": int(leto),
                "gorivo": gorivo,
                "tip": tip,
                "moc": int(moc),
                "oprema": oprema
            }
            shrani_avtomobile()
            return redirect(url_for("avto", id_avta=id_avta))

    return render_template("uredi.html", avto=avto, id_avta=id_avta, napaka=napaka)


@app.route("/izbrisi/<int:id_avta>", methods=["POST"])
def izbrisi(id_avta):
    if id_avta in avtomobili:
        del avtomobili[id_avta]
        shrani_avtomobile()

    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
