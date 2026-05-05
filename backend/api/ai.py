from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import List, Optional
from backend.database import get_db
from backend.ai.prompts import SYSTEM_PROMPT, QUICK_ACTIONS
from backend.ai.context import build_financial_context

router = APIRouter()


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    reply: str


class QuickAction(BaseModel):
    id: str
    label: str
    prompt: str


@router.get("/quick-actions", response_model=List[QuickAction])
async def get_quick_actions():
    return QUICK_ACTIONS


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, db: AsyncSession = Depends(get_db)):
    context = await build_financial_context(db)

    from backend.config import settings

    provider = settings.AI_DEFAULT_PROVIDER
    api_key = None
    model = None
    base_url = None

    if provider == "deepseek":
        api_key = settings.DEEPSEEK_API_KEY
        model = settings.DEEPSEEK_MODEL
        base_url = settings.DEEPSEEK_BASE_URL
    elif provider == "qwen":
        api_key = settings.QWEN_API_KEY
        model = settings.QWEN_MODEL
        base_url = settings.QWEN_BASE_URL
    elif provider == "claude":
        api_key = settings.CLAUDE_API_KEY
        model = settings.CLAUDE_MODEL
    elif provider == "openai":
        api_key = settings.OPENAI_API_KEY
        model = settings.OPENAI_MODEL
        base_url = settings.OPENAI_BASE_URL

    if not api_key:
        return ChatResponse(
            reply="AI 功能未配置。请在设置页面配置 AI 服务的 API Key。\n\n"
                  "目前支持 DeepSeek、Qwen、Claude、OpenAI 等服务商。\n"
                  "推荐使用 DeepSeek，性价比最高。"
        )

    system_prompt = f"{SYSTEM_PROMPT}\n\n{context}"

    try:
        if provider in ("deepseek", "qwen", "openai"):
            from openai import AsyncOpenAI

            client = AsyncOpenAI(api_key=api_key, base_url=base_url)
            completion = await client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": request.message},
                ],
                temperature=0.7,
                max_tokens=2000,
            )
            reply = completion.choices[0].message.content

        elif provider == "claude":
            from anthropic import AsyncAnthropic

            client = AsyncAnthropic(api_key=api_key)
            completion = await client.messages.create(
                model=model,
                max_tokens=2000,
                system=system_prompt,
                messages=[
                    {"role": "user", "content": request.message},
                ],
            )
            reply = completion.content[0].text

        else:
            reply = f"不支持的 AI 提供商: {provider}"

    except Exception as e:
        reply = f"AI 调用失败: {str(e)}\n\n请检查 API Key 是否正确，或稍后重试。"

    return ChatResponse(reply=reply)
