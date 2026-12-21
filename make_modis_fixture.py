import pandas as pd

# Remplacez le nom par celui de votre CSV AppEEARS complet (tour 2)
df = pd.read_csv("ndvi-tour2-champs-MOD13Q1-061-results.csv")
df[df["ID"].isin(["souss3", "chaouia1"])].to_csv(
    "tests/fixtures/modis_tour2_souss3_chaouia1.csv", index=False
)
print("OK :", len(df[df["ID"].isin(["souss3", "chaouia1"])]), "lignes écrites")