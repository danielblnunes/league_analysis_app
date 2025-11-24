# app.py – Assemble the multi-page Marimo app and run the server
import marimo
from pathlib import Path

# 1. Create a base ASGI app for Marimo
server = marimo.create_asgi_app() 

# 2. Mount each notebook as a sub-app at the desired route
server = server.with_app(path="", root="participation.py")         # Home at "/"
server = server.with_app(path="/app", root="app.py")


# (Alternatively, loop through a directory of notebooks)
# notebooks_dir = Path("./pages")
# for nb_file in notebooks_dir.glob("*.py"):
#     route = "/" + nb_file.stem if nb_file.stem != "index" else ""
#     server = server.with_app(path=route, root=nb_file)

# 3. Build the ASGI app and run via Uvicorn
app = server.build()  # 'app' is now a Starlette/FastAPI ASGI application

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="localhost", port=8000)