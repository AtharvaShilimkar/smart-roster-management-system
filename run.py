import uvicorn
import sys
import os

if __name__ == "__main__":
    print("=" * 60)
    print(" Smart Roster Management System | DATASTRAW Internship Assessment ")
    print("=" * 60)
    print("Starting server at http://127.0.0.1:8000 ...")
    print("Press CTRL+C to stop.")
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=True)
