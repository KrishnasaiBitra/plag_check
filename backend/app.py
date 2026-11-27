import asyncio
import os
from pathlib import Path
from typing import Literal
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from backend.provider import LocalProvider
from backend.checks import protected_changes

load_dotenv()
app = FastAPI(title='Clearline local API')
provider = LocalProvider()
job = None
MAX_WORDS = 150

class Draft(BaseModel):
    text: str = Field(min_length=1,max_length=4000)
    tone: Literal['natural','professional','friendly','concise'] = 'natural'
    strength: Literal['light','medium','strong'] = 'medium'

@app.middleware('http')
async def local_requests(request: Request, call_next):
    if request.url.path.startswith('/api'):
        origin = request.headers.get('origin')
        if origin and origin not in {'http://127.0.0.1:8000','http://localhost:8000','http://127.0.0.1:5173','http://localhost:5173'}:
            return JSONResponse({'detail':'Origin is not allowed.'},status_code=403)
        if request.method == 'POST':
            body = await request.body()
            if len(body) > 24000:
                return JSONResponse({'detail':'Request is too large.'},status_code=413)
    response = await call_next(request)
    if request.url.path.startswith('/api'):
        response.headers['Cache-Control'] = 'no-store'
    return response

@app.get('/api/health')
def health():
    return {'available':provider.available(), 'loaded':provider.model is not None,
            'busy':job is not None and not job.done(), 'model':'Qwen3-0.6B · BF16 · CPU',
            'max_words':MAX_WORDS, 'reason':provider.runtime_error}

@app.post('/api/rewrite')
async def rewrite(draft: Draft):
    global job
    if not draft.text.strip():
        raise HTTPException(422,'Enter a draft first.')
    if len(draft.text.split()) > MAX_WORDS:
        raise HTTPException(422,f'Use at most {MAX_WORDS} words.')
    if not provider.available():
        raise HTTPException(503,provider.runtime_error or 'Local model is unavailable. Run scripts/download_model.py, then retry.')
    if job is not None and not job.done():
        raise HTTPException(409,'A rewrite is still running. Wait for it to finish.')
    job = asyncio.create_task(asyncio.to_thread(provider.rewrite,draft.text,draft.tone,draft.strength))
    # Consume exceptions even if the client disconnects or the outer timeout fires.
    job.add_done_callback(lambda task: task.exception() if not task.cancelled() else None)
    try:
        result = await asyncio.wait_for(asyncio.shield(job),float(os.getenv('INFERENCE_TIMEOUT','180'))+60)
        result['warnings'] = protected_changes(draft.text,result['text'])
        return result
    except (TimeoutError, asyncio.TimeoutError):
        raise HTTPException(504,'Generation timed out. Shorten the draft. The current job may still be finishing.')
    except MemoryError as exc:
        raise HTTPException(503,str(exc))
    except ValueError as exc:
        raise HTTPException(422,str(exc))
    except Exception:
        raise HTTPException(503,'Local inference failed. Check the model files and available RAM.')

if Path('dist').exists():
    app.mount('/', StaticFiles(directory='dist', html=True), name='frontend')
