from fastapi import FastAPI

app = FastAPI(
    title="EventFlow API",
    description="Secure Event Ticket Booking Platform",
    version="1.0.0",
)


@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "service": "eventflow-api",
    }
