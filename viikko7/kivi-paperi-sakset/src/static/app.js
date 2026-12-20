const nimet = { k: "Kivi", p: "Paperi", s: "Sakset" };
const emojit = { k: "✊", p: "✋", s: "✌️" };
const tulosTekstit = { win: "Sinä voitit kierroksen!", loss: "Vastustaja voitti kierroksen.", draw: "Tasapeli — sama siirto!" };
const tulosMerkki = { win: "VOITTO", loss: "HÄVIÖ", draw: "TASAN" };
const vastustajaNimet = { ai: "Perus-AI", advanced: "Oppiva AI", human: "Pelaaja 2" };

let pelinId = null;
let pelimuoto = "ai";
let kierroksia = 0;
let peliPaattynyt = false;
let pelaajanYksiSiirto = null;

async function pyynto(polku, data) {
  const vastaus = await fetch(polku, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
  const sisalto = await vastaus.json();
  if (!vastaus.ok) throw new Error(sisalto.error || "Pyyntö epäonnistui.");
  return sisalto;
}

async function uusiPeli(mode = pelimuoto) {
  pelimuoto = mode;
  try {
    const peli = await pyynto("/api/new", { mode });
    pelinId = peli.id;
    kierroksia = 0;
    peliPaattynyt = false;
    pelaajanYksiSiirto = null;
    document.querySelectorAll(".move-button").forEach((painike) => { painike.disabled = false; });
    document.querySelectorAll(".mode-option").forEach((painike) => {
      painike.classList.toggle("active", painike.dataset.mode === mode);
    });
    const nimi = vastustajaNimet[mode];
    document.querySelector("#opponent-title").textContent = mode === "human" ? "Pelaaja vastaan pelaaja" : `Haaste: ${nimi}`;
    document.querySelector("#opponent-name").textContent = nimi;
    document.querySelector("#opponent-label").textContent = mode === "human" ? "PELAAJA 2" : "VASTUSTAJA";
    document.querySelector("#score-opponent-label").textContent = nimi;
    document.querySelector("#reveal-opponent-label").textContent = mode === "human" ? "PELAAJA 2" : "AI";
    document.querySelector("#choose-prompt").textContent = mode === "human" ? "Pelaaja 1, valitse siirtosi" : "Valitse siirtosi";
    document.querySelector("#turn-handoff").classList.add("hidden");
    document.querySelector("#player-score").textContent = "0";
    document.querySelector("#opponent-score").textContent = "0";
    document.querySelector("#draw-score").textContent = "0";
    document.querySelector("#round-count").textContent = "0 KIERROSTA";
    document.querySelector("#history-list").innerHTML = '<div class="empty-history">Kierrosten historia ilmestyy tähän.</div>';
    document.querySelector("#round-reveal").classList.add("hidden");
    document.querySelector("#result-text").textContent = mode === "human" ? "Pelaaja 1 aloittaa valitsemalla siirtonsa." : "Peli alkaa, kun teet ensimmäisen siirtosi.";
  } catch (virhe) {
    naytaVirhe(virhe.message);
  }
}

async function pelaa(siirto) {
  if (!pelinId || peliPaattynyt) return;
  if (pelimuoto === "human") {
    if (pelaajanYksiSiirto === null) {
      pelaajanYksiSiirto = siirto;
      document.querySelector("#choose-prompt").textContent = "Pelaaja 2, valitse siirtosi";
      document.querySelector("#turn-handoff").classList.remove("hidden");
      return;
    }
    await lahetaSiirto(pelaajanYksiSiirto, siirto);
  } else {
    await lahetaSiirto(siirto);
  }
}

async function lahetaSiirto(siirto, opponentMove) {
  try {
    const tulos = await pyynto("/api/move", { id: pelinId, move: siirto, opponentMove });
    kierroksia += 1;
    naytaTulos(tulos);
  } catch (virhe) {
    naytaVirhe(virhe.message);
  }
}

function naytaTulos(tulos) {
  const { round, score } = tulos;
  document.querySelector("#player-score").textContent = score.player;
  document.querySelector("#opponent-score").textContent = score.opponent;
  document.querySelector("#draw-score").textContent = score.draws;
  document.querySelector("#round-count").textContent = `${kierroksia} ${kierroksia === 1 ? "KIERROS" : "KIERROSTA"}`;
  peliPaattynyt = tulos.finished;
  pelaajanYksiSiirto = null;
  document.querySelector("#result-text").textContent = tulos.finished
    ? tulos.winner === "player" ? "Sinä voitit pelin — viisi voittoa!" : `${vastustajaNimet[pelimuoto]} voitti pelin — viisi voittoa!`
    : tulosTekstit[round.result];
  document.querySelectorAll(".move-button").forEach((painike) => { painike.disabled = peliPaattynyt; });
  document.querySelector("#player-hand").textContent = emojit[round.player];
  document.querySelector("#opponent-hand").textContent = emojit[round.opponent];
  document.querySelector("#player-move").textContent = nimet[round.player];
  document.querySelector("#opponent-move").textContent = nimet[round.opponent];
  document.querySelector("#round-reveal").classList.remove("hidden");
  document.querySelector("#turn-handoff").classList.add("hidden");
  document.querySelector("#choose-prompt").textContent = pelimuoto === "human" ? "Pelaaja 1, valitse seuraava siirto" : "Valitse siirtosi";
  const historia = document.querySelector("#history-list");
  const tyhja = historia.querySelector(".empty-history");
  if (tyhja) tyhja.remove();
  const rivi = document.createElement("div");
  rivi.className = "history-item";
  rivi.innerHTML = `<span class="history-move">${emojit[round.player]} ${nimet[round.player]}</span><span class="history-result ${round.result}">${tulosMerkki[round.result]}</span><span class="history-move">${emojit[round.opponent]} ${nimet[round.opponent]}</span><span class="history-round">#${kierroksia}</span>`;
  historia.prepend(rivi);
  while (historia.children.length > 5) historia.lastElementChild.remove();
}

function naytaVirhe(viesti) {
  document.querySelector("#result-text").textContent = viesti;
}

document.querySelectorAll(".mode-option").forEach((painike) => {
  painike.addEventListener("click", () => uusiPeli(painike.dataset.mode));
});
document.querySelectorAll(".move-button").forEach((painike) => {
  painike.addEventListener("click", () => pelaa(painike.dataset.move));
});
document.querySelector("#new-game").addEventListener("click", () => uusiPeli());
document.addEventListener("keydown", (tapahtuma) => {
  if (tapahtuma.altKey || tapahtuma.ctrlKey || tapahtuma.metaKey || tapahtuma.target.matches("input, textarea")) return;
  const siirto = tapahtuma.key.toLowerCase();
  if (["k", "p", "s"].includes(siirto)) pelaa(siirto);
});

uusiPeli();
