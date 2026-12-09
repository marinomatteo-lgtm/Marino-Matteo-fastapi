const stato = document.getElementById("stato");

// scrive un messaggio in nero, oppure in rosso se è un errore
function mostra(testo, errore) {
  stato.className = errore ? "errore" : "";
  stato.textContent = testo;
}

// manda un file al server: serve per il CSV e per il modello
async function inviaFile(url, idCasella) {
  const file = document.getElementById(idCasella).files[0];
  if (!file) {
    mostra("Scegli prima un file", true);
    return;
  }
  const dati = new FormData();
  dati.append("file", file);                         // "file" è il nome del parametro in main.py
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
  carica();                                          // la funzione di prima: riempie le caselle
});