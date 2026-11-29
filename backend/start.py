import os
os.environ["946df0c6"] = input("Adzuna Application ID: ").strip()
os.environ["4686f8d3d864cc0a5a351fe956da2cf0"] = input("Adzuna Application Key: ").strip()
import uvicorn
uvicorn.run("main:app", host="0.0.0.0", port=8000)
