from fastapi import APIRouter, Query, Request, Response

from app.config import settings

router = APIRouter(tags=["bot"])


@router.get("/webhook")
def verify_webhook(
    hub_mode: str = Query(alias="hub.mode", default=""),
    hub_verify_token: str = Query(alias="hub.verify_token", default=""),
    hub_challenge: str = Query(alias="hub.challenge", default=""),
) -> Response:
    if hub_mode == "subscribe" and hub_verify_token == settings.whatsapp_verify_token:
        return Response(content=hub_challenge, media_type="text/plain")
    return Response(status_code=403)


@router.post("/webhook")
async def receive_webhook(request: Request) -> dict:
    _payload = await request.json()
    # TODO: normalizar con app.bot.normalizer y guardar en MongoDB (mensajes / votos_reacciones)
    return {"status": "received"}
