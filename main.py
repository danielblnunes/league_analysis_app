import marimo


server = marimo.create_asgi_app()
server = server.with_app(path="", root="home.py")
server = server.with_app(path="/participation", root="participation.py")
server = server.with_app(path="/analysis", root="policy_impact_analysis.py")
server = server.with_app(path="/league-performance", root="app.py")


app = server.build()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)