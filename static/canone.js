async function caricaLimiti() {
  const risposta = await fetch("/limiti");
  const limiti = await risposta.json();
  for (const campo in limiti) {
    const casella = document.getElementById(campo);
    casella.min = limiti[campo].minimo;
    casella.max = limiti[campo].massimo;
  }
}
caricaLimiti();

const modulo = document.getElementById("modulo");
const risultato = document.getElementById("risultato");

modulo.addEventListener("submit", async function (evento) {
  evento.preventDefault();

  // 1. raccogli i tre valori; .value è testo, Number() lo trasforma in numero
  const appartamento = {
    superficie_mq: Number(document.getElementById("superficie_mq").value),
    distanza_centro_km: Number(document.getElementById("distanza_centro_km").value),
    piano: Number(document.getElementById("piano").value)
  };

  // 2. manda i dati alla rotta /previsione con POST
  const risposta = await fetch("/previsione", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(appartamento)
  });

  // 3. leggi la risposta e scrivila nella pagina
  const dati = await risposta.json();
  risultato.textContent = "Canone stimato: " + dati.canone_mensile + " € al mese";
});
