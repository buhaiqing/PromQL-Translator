from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import logging

from app.translator import AlertRuleTranslator

# 配置应用日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Prometheus Alert Rule Translator",
    description="Translate natural language descriptions to Prometheus Query Language (PromQL)",
    version="0.1.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TranslateRequest(BaseModel):
    text: str
    metric_name: str | None = None
    additional_context: str | None = None


class TranslateResponse(BaseModel):
    success: bool
    promql: str | None
    natural_language: str
    error: str | None = None


translator: AlertRuleTranslator | None = None


@app.on_event("startup")
async def startup_event():
    global translator
    api_key = os.environ.get("OPENAI_API_KEY")
    model = os.environ.get("OPENAI_MODEL", "qwen-flash")

    if not api_key:
        raise ValueError("OPENAI_API_KEY environment variable is required")

    translator = AlertRuleTranslator(api_key=api_key, model=model)


@app.get("/")
async def root():
    return {
        "name": "Prometheus Alert Rule Translator",
        "version": "0.1.0",
        "description": "Translate natural language to PromQL",
    }


@app.post("/translate", response_model=TranslateResponse)
async def translate_alert(request: TranslateRequest):
    # 记录API调用
    client_ip = "unknown"
    if hasattr(request, '__dict__'):
        # 尝试获取客户端IP（如果可用）
        pass
    
    logger.info(f"Translate API called from IP: {client_ip}")
    
    if translator is None:
        logger.error("Translator not initialized")
        raise HTTPException(status_code=503, detail="Service temporarily unavailable")

    from app.models import TranslationRequest

    req = TranslationRequest(
        natural_language=request.text,
        metric_name=request.metric_name,
        additional_context=request.additional_context,
    )

    response = await translator.translate(req)
    
    # 记录结果状态
    if response.success:
        logger.info("Translation request completed successfully")
    else:
        logger.warning(f"Translation request failed: {response.error}")

    return TranslateResponse(
        success=response.success,
        promql=response.promql,
        natural_language=response.natural_language,
        error=response.error,
    )


@app.get("/health")
async def health():
    if translator is None:
        return {"status": "initializing"}
    return {"status": "healthy"}
