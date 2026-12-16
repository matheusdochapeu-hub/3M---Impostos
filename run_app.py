import os
import sys
import uvicorn

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    print("=" * 72)
    print("3M PRODUCOES — CALCULADORA FISCAL & ESTRATEGIA CBS/IBS")
    print("=" * 72)
    print("Aplicacao Web: http://127.0.0.1:8056/")
    print("Swagger API:   http://127.0.0.1:8056/docs")
    print("=" * 72)
    uvicorn.run("app:app", host="127.0.0.1", port=8056, reload=False)
