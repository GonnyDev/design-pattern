from fastapi import APIRouter, HTTPException, Depends, Query
from typing import List

from src.presentation.schemas.user_schemas import (
    UserCreateRequest,
    UserUpdateRequest,
    UserResponse,
    UserListResponse,
    SuccessResponse
)
from src.application.use_cases.user_use_cases import UserUseCases, CreateUserCommand, UpdateUserCommand
from src.presentation.dependencies.dependencies import get_user_use_cases


router = APIRouter(prefix="/users", tags=["users"])


def domain_user_to_response(user) -> UserResponse:
    """Convert domain user to response schema"""
    return UserResponse(
        id=user.id,
        email=user.email,
        username=user.username,
        full_name=user.full_name,
        status=user.status.value,
        created_at=user.created_at,
        updated_at=user.updated_at
    )


@router.post("/", response_model=UserResponse, status_code=201)
async def create_user(
    user_data: UserCreateRequest,
    user_use_cases: UserUseCases = Depends(get_user_use_cases)
):
    """Create a new user"""
    try:
        command = CreateUserCommand(
            email=user_data.email,
            username=user_data.username,
            full_name=user_data.full_name
        )

        user = await user_use_cases.create_user(command)
        return domain_user_to_response(user)

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    user_use_cases: UserUseCases = Depends(get_user_use_cases)
):
    """Get user by ID"""
    try:
        user = await user_use_cases.get_user_by_id(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        return domain_user_to_response(user)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/", response_model=UserListResponse)
async def get_users(
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user_use_cases: UserUseCases = Depends(get_user_use_cases)
):
    """Get all users with pagination"""
    try:
        users = await user_use_cases.get_all_users(limit=limit, offset=offset)

        return UserListResponse(
            users=[domain_user_to_response(user) for user in users],
            total=len(users),  # In real implementation, you'd get actual total count
            limit=limit,
            offset=offset
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_data: UserUpdateRequest,
    user_use_cases: UserUseCases = Depends(get_user_use_cases)
):
    """Update user"""
    try:
        command = UpdateUserCommand(
            user_id=user_id,
            email=user_data.email,
            username=user_data.username,
            full_name=user_data.full_name
        )

        user = await user_use_cases.update_user(command)
        return domain_user_to_response(user)

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/{user_id}/activate", response_model=UserResponse)
async def activate_user(
    user_id: int,
    user_use_cases: UserUseCases = Depends(get_user_use_cases)
):
    """Activate user"""
    try:
        user = await user_use_cases.activate_user(user_id)
        return domain_user_to_response(user)

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/{user_id}/deactivate", response_model=UserResponse)
async def deactivate_user(
    user_id: int,
    user_use_cases: UserUseCases = Depends(get_user_use_cases)
):
    """Deactivate user"""
    try:
        user = await user_use_cases.deactivate_user(user_id)
        return domain_user_to_response(user)

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")


@router.delete("/{user_id}", response_model=SuccessResponse)
async def delete_user(
    user_id: int,
    user_use_cases: UserUseCases = Depends(get_user_use_cases)
):
    """Delete user"""
    try:
        success = await user_use_cases.delete_user(user_id)
        if success:
            return SuccessResponse(message="User deleted successfully")
        else:
            raise HTTPException(status_code=404, detail="User not found")

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")