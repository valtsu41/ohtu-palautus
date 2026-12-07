from abc import ABC, abstractmethod
from collections.abc import Callable
from enum import Enum
from tkinter import ttk, constants, StringVar

from sovelluslogiikka import Sovelluslogiikka

class KomentoKoodi(Enum):
    SUMMA = 1
    EROTUS = 2
    NOLLAUS = 3
    KUMOA = 4

class Komento(ABC):
    def __init__(self, logiikka: Sovelluslogiikka, lue_syote: Callable[[], str]) -> None:
        self.logiikka = logiikka
        self.lue_syote = lue_syote
        self.edellinen: int | None = None

    def suorita(self) -> None:
        try:
            arvo = int(self.lue_syote())
        except Exception:
            arvo = 0

        self.edellinen = self.logiikka.arvo()
        self.laske(arvo)

    def kumoa(self) -> None:
        if self.edellinen:
            self.logiikka.aseta_arvo(self.edellinen)
            self.edellinen = None

    @abstractmethod
    def laske(self, arvo: int) -> None:
        pass

class Summa(Komento):
    def laske(self, arvo: int) -> None:
        self.logiikka.plus(arvo)

class Erotus(Komento):
    def laske(self, arvo: int) -> None:
        self.logiikka.miinus(arvo)

class Nollaus(Komento):
    def laske(self, arvo: int) -> None:
        self.logiikka.nollaa()
        

class Kayttoliittyma:
    def __init__(self, sovelluslogiikka, root):
        self._sovelluslogiikka = sovelluslogiikka
        self._root = root

        self._komennot = {
            KomentoKoodi.SUMMA: Summa(sovelluslogiikka, self._lue_syote),
            KomentoKoodi.EROTUS: Erotus(sovelluslogiikka, self._lue_syote),
            KomentoKoodi.NOLLAUS: Nollaus(sovelluslogiikka, self._lue_syote),
        }

        self._edellinen_komento: Komento | None = None

    def _lue_syote(self):
        return self._syote_kentta.get()

    def kaynnista(self):
        self._arvo_var = StringVar()
        self._arvo_var.set(self._sovelluslogiikka.arvo())
        self._syote_kentta = ttk.Entry(master=self._root)

        tulos_teksti = ttk.Label(textvariable=self._arvo_var)

        summa_painike = ttk.Button(
            master=self._root,
            text="Summa",
            command=lambda: self._suorita_komento(KomentoKoodi.SUMMA)
        )

        erotus_painike = ttk.Button(
            master=self._root,
            text="Erotus",
            command=lambda: self._suorita_komento(KomentoKoodi.EROTUS)
        )

        self._nollaus_painike = ttk.Button(
            master=self._root,
            text="Nollaus",
            state=constants.DISABLED,
            command=lambda: self._suorita_komento(KomentoKoodi.NOLLAUS)
        )

        self._kumoa_painike = ttk.Button(
            master=self._root,
            text="Kumoa",
            state=constants.DISABLED,
            command=lambda: self._suorita_komento(KomentoKoodi.KUMOA)
        )

        tulos_teksti.grid(columnspan=4)
        self._syote_kentta.grid(columnspan=4, sticky=(constants.E, constants.W))
        summa_painike.grid(row=2, column=0)
        erotus_painike.grid(row=2, column=1)
        self._nollaus_painike.grid(row=2, column=2)
        self._kumoa_painike.grid(row=2, column=3)

    def _suorita_komento(self, komento):
        if komento == KomentoKoodi.KUMOA:
            if self._edellinen_komento:
                self._edellinen_komento.kumoa()
                self._edellinen_komento = None
        else:
            print(komento)
            komento_olio = self._komennot[komento]
            komento_olio.suorita()
            self._edellinen_komento = komento_olio
        self._kumoa_painike["state"] = constants.NORMAL

        if self._sovelluslogiikka.arvo() == 0:
            self._nollaus_painike["state"] = constants.DISABLED
        else:
            self._nollaus_painike["state"] = constants.NORMAL

        self._syote_kentta.delete(0, constants.END)
        self._arvo_var.set(self._sovelluslogiikka.arvo())
