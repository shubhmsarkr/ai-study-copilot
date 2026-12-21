from fastapi import FastAPI

app = FastAPI(title = "AI Study & Code Copilot API")

@app.get('/health')
def health_check():
    return {'message': "ok"}