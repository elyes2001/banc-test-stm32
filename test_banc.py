"""Banc de test : UART via TCP (Renode). Produit rapport.csv et tableau.html."""
import csv, html, sys, time
import serial

URL = sys.argv[1] if len(sys.argv) > 1 else "socket://localhost:3456"
ADC_MIN, ADC_MAX = 1900, 2200

def echanger(carte, commande):
    carte.reset_input_buffer()
    debut = time.perf_counter()
    carte.write((commande + "\n").encode())
    brut = carte.readline()
    duree = (time.perf_counter() - debut) * 1000
    if not brut.endswith(b"\n"):
        return "TIMEOUT", duree
    return brut.decode(errors="replace").strip(), duree

def adc_ok(r):
    return r.isdigit() and ADC_MIN <= int(r) <= ADC_MAX

TESTS = [("Version", "VERSION?", lambda r: r == "V1.0"),
         ("Commande invalide", "ABC", lambda r: r == "ERR:CMD"),
         ("Commande vide", "", lambda r: r == "ERR:CMD"),
         ("Commande trop longue", "X" * 100, lambda r: r == "ERR:LONG"),
         ("Limite 31 caractères", "X" * 31, lambda r: r == "ERR:CMD"),
         ("Limite 32 caractères", "X" * 32, lambda r: r == "ERR:LONG"),
         ("Reprise après erreur", "VERSION?", lambda r: r == "V1.0")]
TESTS += [(f"ADC {i}", "ADC?", adc_ok) for i in range(1, 21)]
TESTS += [(f"Répétition {i}", "VERSION?", lambda r: r == "V1.0") for i in range(1, 51)]

resultats = []
with serial.serial_for_url(URL, baudrate=115200, timeout=1) as carte:
    for nom, cmd, verifier in TESTS:
        reponse, ms = echanger(carte, cmd)
        resultats.append((nom, cmd[:20], reponse, f"{ms:.1f}", "PASS" if verifier(reponse) else "FAIL"))

entete = ("Test", "Commande", "Réponse", "Temps (ms)", "Résultat")
with open("rapport.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(entete)
    w.writerows(resultats)

ok = sum(r[4] == "PASS" for r in resultats)
temps = [float(r[3]) for r in resultats]
lignes = "".join(
    f"<tr class='{r[4].lower()}'>" + "".join(f"<td>{html.escape(x)}</td>" for x in r[:4])
    + f"<td><span>{r[4]}</span></td></tr>"
    for r in resultats)
cartes = "".join(
    f"<div><small>{t}</small><strong>{v}</strong></div>"
    for t, v in (("Réussis", ok), ("Échoués", len(resultats) - ok),
                 ("Temps moyen", f"{sum(temps)/len(temps):.1f} ms"),
                 ("Temps max", f"{max(temps):.1f} ms")))
style = """
body{font-family:Segoe UI,Arial,sans-serif;background:#f3f5f8;color:#1f2933;max-width:900px;margin:32px auto;padding:0 16px}
h1{margin-bottom:4px}p{color:#667;margin-top:0}
.cartes{display:flex;gap:12px;flex-wrap:wrap;margin:20px 0}
.cartes div{flex:1;background:#fff;border-radius:10px;padding:14px 18px;box-shadow:0 1px 4px #0002}
small{display:block;color:#667}strong{font-size:26px}
table{width:100%;border-collapse:collapse;background:#fff;box-shadow:0 1px 4px #0002}
th{background:#1f3a5f;color:#fff;text-align:left;position:sticky;top:0}
th,td{padding:8px 12px;border-bottom:1px solid #e5e9ef}
tr:nth-child(even){background:#f8fafc}tr.fail{background:#fdecec}
span{padding:2px 10px;border-radius:12px;font-weight:600;font-size:13px}
.pass span{background:#dcf5e3;color:#17693a}.fail span{background:#c62828;color:#fff}
"""
with open("tableau.html", "w", encoding="utf-8") as f:
    f.write(f"<!doctype html><meta charset='utf-8'><title>Banc de test STM32</title><style>{style}</style>"
            f"<h1>Banc de test STM32 : {ok}/{len(resultats)} PASS</h1>"
            f"<p>Exécuté le {time.strftime('%d/%m/%Y à %H:%M')} (simulation Renode)</p>"
            f"<div class='cartes'>{cartes}</div><table><tr>"
            + "".join(f"<th>{h}</th>" for h in entete) + f"</tr>{lignes}</table>")
print(f"{ok}/{len(resultats)} PASS, temps moyen {sum(temps)/len(temps):.1f} ms, max {max(temps):.1f} ms")
sys.exit(0 if ok == len(resultats) else 1)
