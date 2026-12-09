# prova_modello.py - carichiamo il modello e facciamo una previsione
import joblib
import pandas as pd

modello = joblib.load("modello_appartamenti.joblib")   # legge il modello già addestrato
print(modello)                      # che cosa c'è nel file?
print(modello.feature_names_in_)    # le colonne che il modello si aspetta
print(modello.coef_)                # i coefficienti
print(modello.intercept_)           # l'intercetta

# un appartamento = una tabella con UNA riga
appartamento = pd.DataFrame([{
    "superficie_mq": 35,           # 80
    "distanza_centro_km": 10,      # 3
    "piano": 0                    # 4
}])
print(modello.predict(appartamento))   # il canone previsto