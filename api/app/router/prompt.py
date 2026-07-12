"""
Router for prompt endpoints.

Endpoints:
    GET  /prompt    - Retrieve the current active system prompt for the authenticated user.
    POST /prompt    - Update the system prompt for the authenticated user.

All endpoints require JWT Authorization.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from app.schema.prompt import UpdatePromptRequest, PromptResponse, UpdatePromptResponse
from app.service.prompt_service import prompt_service
from app.dependency.auth import get_current_user

router = APIRouter()


@router.get("", response_model=PromptResponse)
async def get_prompt(current_user: dict = Depends(get_current_user)):
    """Retrieve system prompt active for the current authenticated user."""
    uid = current_user.get("sub")
    prompt = await prompt_service.get_prompt(uid)
    return PromptResponse(prompt=prompt)


@router.post("", response_model=UpdatePromptResponse)
async def update_prompt(
    request: UpdatePromptRequest,
    current_user: dict = Depends(get_current_user),
):
    """
    Update system prompt for the current authenticated user.

    Request body:
        prompt (str): The new system prompt.

    Response:
        message (str): Confirmation message.
    """
    uid = current_user.get("sub")
    try:
        message = await prompt_service.update_prompt(uid, request.prompt)
        return UpdatePromptResponse(message=message)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
