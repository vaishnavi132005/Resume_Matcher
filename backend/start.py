import os
import uvicorn

app_id = input("Adzuna Application ID: ").strip()
app_key = input("Adzuna Application Key: ").strip()
print("ID length:", len(app_id), "| KEY length:", len(app_key), "(expected 8 and 32)")
os.environ["ADZUNA_APP_ID"] = app_id
os.environ["ADZUNA_APP_KEY"] = app_key
uvicorn.run("main:app", host="0.0.0.0", port=8000)
