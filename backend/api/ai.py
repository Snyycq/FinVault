from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import List, Optional
from backend.database import get_db
from backend.auth import get_current_user
from backend.models.user import User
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
async def chat(request: ChatRequest, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    context = await build_financial_context(db, current_user.id)

    # 从数据库读取用户配置的 AI 设置
    from sqlalchemy import select
    from backend.models.settings import UserSettings

    result = await db.execute(select(UserSettings).where(UserSettings.user_id == current_user.id))
    user_settings = result.scalar_one_or_none()

    if not user_settings or not user_settings.ai_api_key:
        return ChatResponse(
            reply="AI 功能未配置。请在设置页面配置 AI 服务的 API Key。\n\n"
                  "目前支持 DeepSeek、Qwen、Claude、OpenAI 等服务商。\n"
                  "推荐使用 DeepSeek，性价比最高。"
        )

    provider = user_settings.ai_provider or "deepseek"
    api_key = user_settings.ai_api_key
    model = user_settings.ai_model
    base_url = user_settings.ai_base_url

    # 根据提供商设置默认 base_url，并修正用户可能配置错误的 URL
    default_base_urls = {
        "deepseek": "https://api.deepseek.com",
        "qwen": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "openai": "https://api.openai.com/v1",
    }

    if not base_url:
        base_url = default_base_urls.get(provider, "")
    else:
        base_url = base_url.rstrip("/")
        for suffix in ["/anthropic", "/v1/chat/completions", "/v1"]:
            if base_url.endswith(suffix):
                base_url = base_url[:-len(suffix)]
                break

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
