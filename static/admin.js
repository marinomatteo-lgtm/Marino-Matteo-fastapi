const modulo = document.getElementById("modulo");
const risultato = document.getElementById("risultato");
const stato = document.getElementById("stato");
const campi = ["superficie_mq", "distanza_centro_km", "piano"];

// scrive un messaggio nella zona "stato", in rosso se è un errore
function mostra(testo, errore) {
  stato.className = errore ? "errore" : "";
  stato.textContent = testo;
}

// all'apertura: chiediamo i limiti al server e li scriviamo nelle caselle
async function carica() {
  const risposta = await fetch("/limiti");
  const limiti = await risposta.json();
  for (const c of campi) {
    document.getElementById(c + "_min").value = limiti[c].minimo;
    document.getElementById(c + "_max").value = limiti[c].massimo;
  }
}
carica();

// pulsante "Salva i limiti": leggiamo le caselle e le mandiamo al server
modulo.addEventListener("submit", async function (evento) {
  evento.preventDefault();
  const limiti = {};
  for (const c of campi) {
    limiti[c] = {
      minimo: Number(document.getElementById(c + "_min").value),
      massimo: Number(document.getElementById(c + "_max").value)
    };
  }
  const risposta = await fetch("/limiti", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(limiti)
  });
  if (!risposta.ok) {
    const errore = await risposta.json();
    risultato.className = "errore";
    risultato.textContent = typeof errore.detail === "string" ? errore.detail : "Valori non validi";
    return;
  }
  risultato.className = "";
  risultato.textContent = "Limiti salvati";
});

// manda un file al server: serve per il CSV e per il modello
async function inviaFile(url, idCasella) {
  const file = document.getElementById(idCasella).files[0];
  if (!file) {
    mostra("Scegli prima un file", true);
    return;
  }
  const dati = new FormData();
  dati.append("file", file);                 // "file" è il nome del parametro in main.py
  const risposta = await fetch(url, { method: "POST", body: dati });   // niente Content-Type!
  const esito = await risposta.json();
  if (!risposta.ok) {
    mostra(typeof esito.detail === "string" ? esito.detail : "File non valido", true);
    return;
  }
  mostra(esito.messaggio, false);
}

document.getElementById("btn_csv").addEventListener("click", function () {
  inviaFile("/carica-csv", "file_csv");
});
document.getElementById("btn_modello").addEventListener("click", function () {
  inviaFile("/carica-modello", "file_modello");
});

// terzo pulsante: il server calcola i limiti e noi aggiorniamo le caselle
document.getElementById("btn_calcola").addEventListener("click", async function () {
  const risposta = await fetch("/calcola-limiti", { method: "POST" });
  const esito = await risposta.json();
  if (!risposta.ok) {
    mostra(typeof esito.detail === "string" ? esito.detail : "Errore nel calcolo", true);
    return;
  }
  mostra("Limiti calcolati e salvati", false);
  carica();
});
