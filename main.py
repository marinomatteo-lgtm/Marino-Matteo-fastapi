# main.py - il server del ping-pong, della stima del canone e della pagina admin
import json
import os
import shutil
import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

# 1. creiamo l'applicazione e rendiamo raggiungibile la cartella static
app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")

# 2. carichiamo il modello UNA volta sola, all'avvio, fuori dalle funzioni
modello = joblib.load("modello_appartamenti.joblib")

# 3. costanti e classi dei dati
FILE_CSV = "dati_appartamenti.csv"
FILE_MODELLO = "modello_appartamenti.joblib"
FILE_LIMITI = "limiti.json"
COLONNE = ["superficie_mq", "distanza_centro_km", "piano"]
LIMITI_INIZIALI = {
    "superficie_mq":      {"minimo": 20, "massimo": 160},
    "distanza_centro_km": {"minimo": 0,  "massimo": 12},
    "piano":              {"minimo": 0,  "massimo": 8},
}

class Colpo(BaseModel):
    parola: str

class Appartamento(BaseModel):
    # stessi nomi e stesso ordine delle colonne del modello
    superficie_mq: float
    distanza_centro_km: float
    piano: int

class Limite(BaseModel):
    minimo: float
    massimo: float

class Limiti(BaseModel):
    superficie_mq: Limite
    distanza_centro_km: Limite
    piano: Limite

def leggi_limiti():
    # se il file esiste lo leggiamo, altrimenti usiamo i valori iniziali
    if os.path.exists(FILE_LIMITI):
        with open(FILE_LIMITI) as f:
            return json.load(f)
    return LIMITI_INIZIALI

# 4. le pagine
@app.get("/")
def home():
    return FileResponse("static/index.html")

@app.get("/canone")
def pagina_canone():
    return FileResponse("static/canone.html")

@app.get("/admin")
def pagina_admin():
    return FileResponse("static/admin.html")

# 5. le rotte del ping-pong
@app.get("/ping")
def ping():
    return {"risposta": "pong"}

@app.get("/gioca")
def gioca(parola: str):
    if parola == "ping":
        return {"risposta": "pong"}
    return {"risposta": "Non ho capito: scrivi ping"}

@app.post("/gioca")
def gioca_post(colpo: Colpo):
    if colpo.parola == "ping":
        return {"risposta": "pong"}
    return {"risposta": "Non ho capito: scrivi ping"}

# 6. la previsione: riceve un appartamento e restituisce il canone stimato
@app.post("/previsione")
def previsione(appartamento: Appartamento):
    dati = pd.DataFrame([appartamento.model_dump()])
    canone = modello.predict(dati)[0]
    return {"canone_mensile": round(float(canone))}

# 7. i limiti: leggerli e salvarli
@app.get("/limiti")
def dai_limiti():
    return leggi_limiti()

@app.post("/limiti")
def salva_limiti(limiti: Limiti):
    dati = limiti.model_dump()
    for campo, l in dati.items():
        if l["minimo"] >= l["massimo"]:
            raise HTTPException(status_code=400,
                                detail="Il minimo di " + campo + " deve essere minore del massimo")
    with open(FILE_LIMITI, "w") as f:
        json.dump(dati, f)
    return dati

# 8. carica il CSV e lo salva su disco
@app.post("/carica-csv")
def carica_csv(file: UploadFile = File(...)):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Il file deve essere un .csv")
    with open(FILE_CSV, "wb") as f:
        shutil.copyfileobj(file.file, f)
    return {"messaggio": "CSV caricato: " + file.filename}

# 9. carica il modello, lo controlla e lo sostituisce a quello in uso
@app.post("/carica-modello")
def carica_modello(file: UploadFile = File(...)):
    global modello
    if not file.filename.endswith(".joblib"):
        raise HTTPException(status_code=400, detail="Il file deve essere un .joblib")
    temporaneo = "modello_temporaneo.joblib"
    with open(temporaneo, "wb") as f:
        shutil.copyfileobj(file.file, f)
    try:
        nuovo = joblib.load(temporaneo)
        colonne = list(nuovo.feature_names_in_)
    except Exception:
        os.remove(temporaneo)
        raise HTTPException(status_code=400, detail="Il file non è un modello valido")
    if colonne != COLONNE:
        os.remove(temporaneo)
        raise HTTPException(status_code=400,
                            detail="Colonne del modello: " + str(colonne) + ". Servono: " + str(COLONNE))
    os.replace(temporaneo, FILE_MODELLO)
    modello = nuovo
    return {"messaggio": "Modello caricato: " + file.filename}

# 10. calcola minimo e massimo dal CSV e li salva in limiti.json
@app.post("/calcola-limiti")
def calcola_limiti():
    if not os.path.exists(FILE_CSV):
        raise HTTPException(status_code=400, detail="Carica prima il CSV")
    minimi, massimi = {}, {}
    try:
        for blocco in pd.read_csv(FILE_CSV, usecols=COLONNE, chunksize=100_000):
            for c in COLONNE:
                mn, mx = blocco[c].min(), blocco[c].max()
                minimi[c] = mn if c not in minimi else min(minimi[c], mn)
                massimi[c] = mx if c not in massimi else max(massimi[c], mx)
    except ValueError:
        raise HTTPException(status_code=400,
                            detail="Il CSV deve avere le colonne: " + ", ".join(COLONNE))
    if not minimi:
        raise HTTPException(status_code=400, detail="Il CSV è vuoto")
    limiti = {c: {"minimo": float(minimi[c]), "massimo": float(massimi[c])} for c in COLONNE}
    with open(FILE_LIMITI, "w") as f:
        json.dump(limiti, f)
    return limiti