from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Dict, Optional
import asyncio
import httpx
import json
import os
import logging
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="LLM Comparison & Verification API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ModelConfig(BaseModel):
    id: str
    name: str
    provider: str
    model: str
    # Frontend'den gelen camelCase isimleri snake_case ile eşleştiriyoruz
    api_key: Optional[str] = Field(None, alias="apiKey")
    base_url: Optional[str] = Field(None, alias="baseUrl")
    auth_id: Optional[str] = Field(None, alias="authId")
    temperature: float = 0.7
    max_tokens: int = 2000

    class Config:
        populate_by_name = True

class ComparisonRequest(BaseModel):
    prompt: str
    model_ids: List[str]
    judge_model_id: str
    configs: Dict[str, ModelConfig]

@app.get("/api/health")
async def health():
    return {"status": "ok"}

async def call_llm(config: ModelConfig, prompt: str):
    start_time = asyncio.get_event_loop().time()
    
    # URL ve Key Belirleme
    api_key = config.api_key or os.getenv("OPENAI_API_KEY") or ""
    # Burada hem config.base_url hem de config.baseUrl kontrolü yapılır (Pydantic sağolsun)
    base_url = config.base_url 
    
    logger.info(f"Model: {config.name} | Provider: {config.provider} | Base URL: {base_url}")

    try:
        if config.provider == "openai" or config.provider == "custom":
            # Varsayılan OpenAI eğer URL girmediyse
            final_base = base_url or "https://api.openai.com/v1"
            final_base = final_base.rstrip("/")
            
            # Ollama veya Local servisler genelde /v1/chat/completions bekler.
            # Eğer kullanıcı /v1 eklemeyi unuttuysa ve OpenAI harici bir adres ise biz ekleyelim.
            if "openai.com" not in final_base and "/v1" not in final_base:
                full_url = f"{final_base}/v1/chat/completions"
            else:
                full_url = f"{final_base}/chat/completions"
            
            logger.info(f"Yönlendirilen URL: {full_url}")
            
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    full_url,
                    headers={"Authorization": f"Bearer {api_key}"} if api_key else {},
                    json={
                        "model": config.model,
                        "messages": [{"role": "user", "content": prompt}],
                        "temperature": config.temperature,
                        "max_tokens": config.max_tokens
                    }
                )
                response.raise_for_status()
                data = response.json()
                content = data['choices'][0]['message']['content']
        
        elif config.provider == "anthropic":
             async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    "https://api.anthropic.com/v1/messages",
                    headers={
                        "x-api-key": api_key,
                        "anthropic-version": "2023-06-01"
                    },
                    json={
                        "model": config.model,
                        "messages": [{"role": "user", "content": prompt}],
                        "max_tokens": config.max_tokens,
                        "temperature": config.temperature
                    }
                )
                response.raise_for_status()
                data = response.json()
                content = data['content'][0]['text']

        elif config.provider == "ollama":
            # Ollama Native API (Generate)
            final_base = base_url or "http://host.docker.internal:11434"
            full_url = f"{final_base.rstrip('/')}/api/generate"
            
            logger.info(f"Ollama URL: {full_url}")
            
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(
                    full_url,
                    json={
                        "model": config.model,
                        "prompt": prompt,
                        "stream": False,
                        "options": {"temperature": config.temperature}
                    }
                )
                response.raise_for_status()
                data = response.json()
                content = data['response']
        else:
            raise ValueError(f"Desteklenmeyen sağlayıcı: {config.provider}")

        elapsed_time = asyncio.get_event_loop().time() - start_time
        return {
            "model_id": config.id,
            "model_name": config.name,
            "content": content,
            "response_time": elapsed_time,
            "status": "success"
        }
    except Exception as e:
        logger.error(f"Hata ({config.name}): {str(e)}")
        return {
            "model_id": config.id,
            "model_name": config.name,
            "error": str(e),
            "status": "failed"
        }

@app.post("/api/compare")
async def compare_models(request: ComparisonRequest):
    tasks = []
    for m_id in request.model_ids:
        if m_id in request.configs:
            tasks.append(call_llm(request.configs[m_id], request.prompt))
    
    if not tasks:
        raise HTTPException(status_code=400, detail="Hiçbir geçerli model seçilmedi.")
        
    responses = await asyncio.gather(*tasks)
    successful_responses = [r for r in responses if r['status'] == 'success']
    
    if not successful_responses:
        return {"responses": responses, "analysis": {"error": "Modellerden yanıt alınamadı.", "consensus": False}}

    judge_config = request.configs.get(request.judge_model_id) or request.configs[request.model_ids[0]]
    responses_str = "\n".join([f"Model: {r['model_name']}\nYanıt: {r['content']}\n" for r in successful_responses])
    
    judge_prompt = f"Prompt: {request.prompt}\n\nAşağıdaki yanıtları karşılaştır ve JSON formatında (consensus, confidence, common_points, contradictions, final_verdict) analiz et:\n{responses_str}"
    
    judge_response = await call_llm(judge_config, judge_prompt)
    
    analysis = {}
    if judge_response['status'] == 'success':
        try:
            content = judge_response['content']
            if "```json" in content: content = content.split("```json")[1].split("```")[0].strip()
            analysis = json.loads(content)
        except:
            analysis = {"error": "JSON ayrıştırma hatası", "raw": judge_response['content']}
    else:
        analysis = {"error": "Hakem modeli hata verdi"}

    return {"responses": responses, "analysis": analysis}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
