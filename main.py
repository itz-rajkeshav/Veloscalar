from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fapilog import get_logger
import time
app = FastAPI()

logger = get_logger(preset="dev")
logger.debug("Debugging info")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# all http request pass through this middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    logger.info(f"Incoming request: {request.method} {request.url.path}")

    try:
        response = await call_next(request) 
        duration = time.time() - start_time
        logger.info(f"Response: {response.status_code} completed in {duration:.3f}s")
        return response
    except Exception as e:
        logger.error(f"Request failed with error: {str(e)}", exc_info=True)
        raise

@app.get('/')
def home():
    return{"message":"server started :)"}


