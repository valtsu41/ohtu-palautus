"""A small, dependency-free web interface for Kivi-paperi-sakset."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from uuid import uuid4

from tuomari import Tuomari
from tekoaly import Tekoaly
from tekoaly_parannettu import TekoalyParannettu


STATIC_DIR = Path(__file__).parent / "static"
PELIT: dict[str, dict] = {}
SIIRROT = {"k", "p", "s"}
NIMET = {"k": "Kivi", "p": "Paperi", "s": "Sakset"}
VOITTORAJA = 3
VOITTOJOHTO = 2


def pelin_tila(peli: dict) -> dict:
    tuomari = peli["tuomari"]
    voittaja = None
    piste_erotus = tuomari.ekan_pisteet - tuomari.tokan_pisteet
    if tuomari.ekan_pisteet >= VOITTORAJA and piste_erotus >= VOITTOJOHTO:
        voittaja = "player"
    elif tuomari.tokan_pisteet >= VOITTORAJA and -piste_erotus >= VOITTOJOHTO:
        voittaja = "opponent"
    return {
        "finished": voittaja is not None,
        "winner": voittaja,
        "score": {
            "player": tuomari.ekan_pisteet,
            "opponent": tuomari.tokan_pisteet,
            "draws": tuomari.tasapelit,
        },
        "rounds": peli["rounds"],
    }


class Pelipalvelin(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            return self._static("index.html", "text/html; charset=utf-8")
        if self.path in ("/style.css", "/app.js"):
            filename = self.path.lstrip("/")
            content_type = "text/css; charset=utf-8" if filename.endswith(".css") else "text/javascript; charset=utf-8"
            return self._static(filename, content_type)
        self._json(404, {"error": "Sivua ei löytynyt."})

    def do_POST(self):
        try:
            data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", "0"))))
        except (json.JSONDecodeError, ValueError):
            return self._json(400, {"error": "Virheellinen pyyntö."})

        if self.path == "/api/new":
            return self._uusi_peli(data)
        if self.path == "/api/move":
            return self._pelaa_kierros(data)
        self._json(404, {"error": "Rajapintaa ei löytynyt."})

    def _uusi_peli(self, data: dict):
        tila = data.get("mode")
        if tila not in ("human", "ai", "advanced"):
            return self._json(400, {"error": "Tuntematon pelimuoto."})
        pelin_id = str(uuid4())
        tekoaly = Tekoaly() if tila == "ai" else TekoalyParannettu(10) if tila == "advanced" else None
        PELIT[pelin_id] = {"mode": tila, "tuomari": Tuomari(), "ai": tekoaly, "rounds": []}
        self._json(200, {"id": pelin_id, **pelin_tila(PELIT[pelin_id])})

    def _pelaa_kierros(self, data: dict):
        peli = PELIT.get(data.get("id"))
        eka = data.get("move")
        toka = data.get("opponentMove")
        if peli is None:
            return self._json(404, {"error": "Peliä ei löytynyt. Aloita uusi peli."})
        if pelin_tila(peli)["finished"]:
            return self._json(409, {"error": "Peli on päättynyt. Aloita uusi peli."})
        if eka not in SIIRROT or (peli["mode"] == "human" and toka not in SIIRROT):
            return self._json(400, {"error": "Valitse kivi, paperi tai sakset."})

        if peli["mode"] == "human":
            vastustajan_siirto = toka
        else:
            tekoaly = peli["ai"]
            vastustajan_siirto = tekoaly.anna_siirto()
            if peli["mode"] == "advanced":
                tekoaly.aseta_siirto(eka)

        tuomari = peli["tuomari"]
        tuomari.kirjaa_siirto(eka, vastustajan_siirto)
        if eka == vastustajan_siirto:
            tulos = "draw"
        elif (eka, vastustajan_siirto) in (("k", "s"), ("s", "p"), ("p", "k")):
            tulos = "win"
        else:
            tulos = "loss"
        kierros = {
            "player": eka,
            "opponent": vastustajan_siirto,
            "result": tulos,
        }
        peli["rounds"].insert(0, kierros)
        peli["rounds"] = peli["rounds"][:8]
        tila = pelin_tila(peli)
        self._json(200, {**tila, "round": kierros})

    def _static(self, filename: str, content_type: str):
        try:
            sisalto = (STATIC_DIR / filename).read_bytes()
        except OSError:
            return self._json(404, {"error": "Tiedostoa ei löytynyt."})
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(sisalto)))
        self.end_headers()
        self.wfile.write(sisalto)

    def _json(self, status: int, data: dict):
        sisalto = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(sisalto)))
        self.end_headers()
        self.wfile.write(sisalto)

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    osoite = ("127.0.0.1", 8000)
    print(f"Peli käynnissä: http://{osoite[0]}:{osoite[1]}")
    try:
        ThreadingHTTPServer(osoite, Pelipalvelin).serve_forever()
    except KeyboardInterrupt:
        print("\nPeli suljettu.")
