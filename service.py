from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_social_friendships(
    request: Request,
    db: Session,
):

    query = db.query(models.SocialFriendships)

    social_friendships_all = query.all()
    social_friendships_all = (
        [new_data.to_dict() for new_data in social_friendships_all]
        if social_friendships_all
        else social_friendships_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"social_friendships_all": social_friendships_all},
    }
    return res


async def get_social_friendships_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SocialFriendships)
    query = query.filter(and_(models.SocialFriendships.id == id))

    social_friendships_one = query.first()

    social_friendships_one = (
        (
            social_friendships_one.to_dict()
            if hasattr(social_friendships_one, "to_dict")
            else vars(social_friendships_one)
        )
        if social_friendships_one
        else social_friendships_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"social_friendships_one": social_friendships_one},
    }
    return res


async def post_social_friendships(
    request: Request,
    db: Session,
    raw_data: schemas.PostSocialFriendships,
):
    user_id: Union[int, float] = raw_data.user_id
    friend_user_id: Union[int, float] = raw_data.friend_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "friend_user_id": friend_user_id,
    }
    new_social_friendships = models.SocialFriendships(**record_to_be_added)
    db.add(new_social_friendships)
    db.commit()
    db.refresh(new_social_friendships)
    social_friendships_inserted_record = new_social_friendships.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "social_friendships_inserted_record": social_friendships_inserted_record
        },
    }
    return res


async def get_game_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.GameSessions)

    game_sessions_all = query.all()
    game_sessions_all = (
        [new_data.to_dict() for new_data in game_sessions_all]
        if game_sessions_all
        else game_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_sessions_all": game_sessions_all},
    }
    return res


async def get_game_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GameSessions)
    query = query.filter(and_(models.GameSessions.id == id))

    game_sessions_one = query.first()

    game_sessions_one = (
        (
            game_sessions_one.to_dict()
            if hasattr(game_sessions_one, "to_dict")
            else vars(game_sessions_one)
        )
        if game_sessions_one
        else game_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_sessions_one": game_sessions_one},
    }
    return res


async def get_game_player_stats(
    request: Request,
    db: Session,
):

    query = db.query(models.GamePlayerStats)

    game_player_stats_all = query.all()
    game_player_stats_all = (
        [new_data.to_dict() for new_data in game_player_stats_all]
        if game_player_stats_all
        else game_player_stats_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_player_stats_all": game_player_stats_all},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """e8HB2e22viuyDPdBK205zbnGIb9t4r7p9-uh1A6Tm2g="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_game_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostGameSessions,
):
    user_id: Union[int, float] = raw_data.user_id
    daily_word_id: Union[int, float] = raw_data.daily_word_id
    guesses: str = raw_data.guesses
    status: str = raw_data.status
    attempts_used: Union[int, float] = raw_data.attempts_used
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    share_token: str = raw_data.share_token
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "guesses": guesses,
        "user_id": user_id,
        "share_token": share_token,
        "attempts_used": attempts_used,
        "created_at_dt": created_at_dt,
        "daily_word_id": daily_word_id,
        "completed_at_dt": completed_at_dt,
    }
    new_game_sessions = models.GameSessions(**record_to_be_added)
    db.add(new_game_sessions)
    db.commit()
    db.refresh(new_game_sessions)
    game_sessions_inserted_record = new_game_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_sessions_inserted_record": game_sessions_inserted_record},
    }
    return res


async def get_user_game_settings(
    request: Request,
    db: Session,
):

    query = db.query(models.UserGameSettings)

    user_game_settings_all = query.all()
    user_game_settings_all = (
        [new_data.to_dict() for new_data in user_game_settings_all]
        if user_game_settings_all
        else user_game_settings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_game_settings_all": user_game_settings_all},
    }
    return res


async def get_user_game_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserGameSettings)
    query = query.filter(and_(models.UserGameSettings.id == id))

    user_game_settings_one = query.first()

    user_game_settings_one = (
        (
            user_game_settings_one.to_dict()
            if hasattr(user_game_settings_one, "to_dict")
            else vars(user_game_settings_one)
        )
        if user_game_settings_one
        else user_game_settings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_game_settings_one": user_game_settings_one},
    }
    return res


async def post_user_game_settings(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserGameSettings,
):
    user_id: Union[int, float] = raw_data.user_id
    hard_mode_enabled: Union[int, float] = raw_data.hard_mode_enabled
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "hard_mode_enabled": hard_mode_enabled,
    }
    new_user_game_settings = models.UserGameSettings(**record_to_be_added)
    db.add(new_user_game_settings)
    db.commit()
    db.refresh(new_user_game_settings)
    user_game_settings_inserted_record = new_user_game_settings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_game_settings_inserted_record": user_game_settings_inserted_record
        },
    }
    return res


async def get_game_daily_words(
    request: Request,
    db: Session,
):

    query = db.query(models.GameDailyWords)

    game_daily_words_all = query.all()
    game_daily_words_all = (
        [new_data.to_dict() for new_data in game_daily_words_all]
        if game_daily_words_all
        else game_daily_words_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_daily_words_all": game_daily_words_all},
    }
    return res


async def get_game_daily_words_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GameDailyWords)
    query = query.filter(and_(models.GameDailyWords.id == id))

    game_daily_words_one = query.first()

    game_daily_words_one = (
        (
            game_daily_words_one.to_dict()
            if hasattr(game_daily_words_one, "to_dict")
            else vars(game_daily_words_one)
        )
        if game_daily_words_one
        else game_daily_words_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_daily_words_one": game_daily_words_one},
    }
    return res


async def post_game_daily_words(
    request: Request,
    db: Session,
    raw_data: schemas.PostGameDailyWords,
):
    word: str = raw_data.word
    game_date_dt: str = convert_to_datetime(raw_data.game_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "word": word,
        "game_date_dt": game_date_dt,
        "created_at_dt": created_at_dt,
    }
    new_game_daily_words = models.GameDailyWords(**record_to_be_added)
    db.add(new_game_daily_words)
    db.commit()
    db.refresh(new_game_daily_words)
    game_daily_words_inserted_record = new_game_daily_words.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_daily_words_inserted_record": game_daily_words_inserted_record},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """e8HB2e22viuyDPdBK205zbnGIb9t4r7p9-uh1A6Tm2g="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_game_leaderboard(
    request: Request,
    db: Session,
):

    query = db.query(models.GameLeaderboard)

    game_leaderboard_all = query.all()
    game_leaderboard_all = (
        [new_data.to_dict() for new_data in game_leaderboard_all]
        if game_leaderboard_all
        else game_leaderboard_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_leaderboard_all": game_leaderboard_all},
    }
    return res


async def get_game_leaderboard_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GameLeaderboard)
    query = query.filter(and_(models.GameLeaderboard.id == id))

    game_leaderboard_one = query.first()

    game_leaderboard_one = (
        (
            game_leaderboard_one.to_dict()
            if hasattr(game_leaderboard_one, "to_dict")
            else vars(game_leaderboard_one)
        )
        if game_leaderboard_one
        else game_leaderboard_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_leaderboard_one": game_leaderboard_one},
    }
    return res


async def post_game_leaderboard(
    request: Request,
    db: Session,
    raw_data: schemas.PostGameLeaderboard,
):
    user_id: Union[int, float] = raw_data.user_id
    leaderboard_rank: Union[int, float] = raw_data.leaderboard_rank
    current_streak: Union[int, float] = raw_data.current_streak
    total_games_won: Union[int, float] = raw_data.total_games_won
    last_updated_dt: str = convert_to_datetime(raw_data.last_updated_dt)

    record_to_be_added = {
        "user_id": user_id,
        "current_streak": current_streak,
        "last_updated_dt": last_updated_dt,
        "total_games_won": total_games_won,
        "leaderboard_rank": leaderboard_rank,
    }
    new_game_leaderboard = models.GameLeaderboard(**record_to_be_added)
    db.add(new_game_leaderboard)
    db.commit()
    db.refresh(new_game_leaderboard)
    game_leaderboard_inserted_record = new_game_leaderboard.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_leaderboard_inserted_record": game_leaderboard_inserted_record},
    }
    return res


async def get_game_player_stats_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GamePlayerStats)
    query = query.filter(and_(models.GamePlayerStats.id == id))

    game_player_stats_one = query.first()

    game_player_stats_one = (
        (
            game_player_stats_one.to_dict()
            if hasattr(game_player_stats_one, "to_dict")
            else vars(game_player_stats_one)
        )
        if game_player_stats_one
        else game_player_stats_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_player_stats_one": game_player_stats_one},
    }
    return res


async def post_game_player_stats(
    request: Request,
    db: Session,
    raw_data: schemas.PostGamePlayerStats,
):
    user_id: Union[int, float] = raw_data.user_id
    current_streak: Union[int, float] = raw_data.current_streak
    max_streak: Union[int, float] = raw_data.max_streak
    total_games_played: Union[int, float] = raw_data.total_games_played
    total_games_won: Union[int, float] = raw_data.total_games_won
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "max_streak": max_streak,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "current_streak": current_streak,
        "total_games_won": total_games_won,
        "total_games_played": total_games_played,
    }
    new_game_player_stats = models.GamePlayerStats(**record_to_be_added)
    db.add(new_game_player_stats)
    db.commit()
    db.refresh(new_game_player_stats)
    game_player_stats_inserted_record = new_game_player_stats.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "game_player_stats_inserted_record": game_player_stats_inserted_record
        },
    }
    return res


async def put_game_player_stats_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGamePlayerStatsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    current_streak: Union[int, float] = raw_data.current_streak
    max_streak: Union[int, float] = raw_data.max_streak
    total_games_played: Union[int, float] = raw_data.total_games_played
    total_games_won: Union[int, float] = raw_data.total_games_won
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.GamePlayerStats)
    query = query.filter(and_(models.GamePlayerStats.id == id))
    game_player_stats_edited_record = query.first()

    if game_player_stats_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "max_streak": max_streak,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "current_streak": current_streak,
            "total_games_won": total_games_won,
            "total_games_played": total_games_played,
        }.items():
            setattr(game_player_stats_edited_record, key, value)

        db.commit()

        db.refresh(game_player_stats_edited_record)

        game_player_stats_edited_record = (
            game_player_stats_edited_record.to_dict()
            if hasattr(game_player_stats_edited_record, "to_dict")
            else vars(game_player_stats_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_player_stats_edited_record": game_player_stats_edited_record},
    }
    return res


async def delete_game_player_stats_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GamePlayerStats)
    query = query.filter(and_(models.GamePlayerStats.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        game_player_stats_deleted = record_to_delete.to_dict()
    else:
        game_player_stats_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_player_stats_deleted": game_player_stats_deleted},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def put_game_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGameSessionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    daily_word_id: Union[int, float] = raw_data.daily_word_id
    guesses: str = raw_data.guesses
    status: str = raw_data.status
    attempts_used: Union[int, float] = raw_data.attempts_used
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    share_token: str = raw_data.share_token
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.GameSessions)
    query = query.filter(and_(models.GameSessions.id == id))
    game_sessions_edited_record = query.first()

    if game_sessions_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "guesses": guesses,
            "user_id": user_id,
            "share_token": share_token,
            "attempts_used": attempts_used,
            "created_at_dt": created_at_dt,
            "daily_word_id": daily_word_id,
            "completed_at_dt": completed_at_dt,
        }.items():
            setattr(game_sessions_edited_record, key, value)

        db.commit()

        db.refresh(game_sessions_edited_record)

        game_sessions_edited_record = (
            game_sessions_edited_record.to_dict()
            if hasattr(game_sessions_edited_record, "to_dict")
            else vars(game_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_sessions_edited_record": game_sessions_edited_record},
    }
    return res


async def delete_game_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GameSessions)
    query = query.filter(and_(models.GameSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        game_sessions_deleted = record_to_delete.to_dict()
    else:
        game_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_sessions_deleted": game_sessions_deleted},
    }
    return res


async def put_game_leaderboard_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGameLeaderboardId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    leaderboard_rank: Union[int, float] = raw_data.leaderboard_rank
    current_streak: Union[int, float] = raw_data.current_streak
    total_games_won: Union[int, float] = raw_data.total_games_won
    last_updated_dt: str = convert_to_datetime(raw_data.last_updated_dt)

    query = db.query(models.GameLeaderboard)
    query = query.filter(and_(models.GameLeaderboard.id == id))
    game_leaderboard_edited_record = query.first()

    if game_leaderboard_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "current_streak": current_streak,
            "last_updated_dt": last_updated_dt,
            "total_games_won": total_games_won,
            "leaderboard_rank": leaderboard_rank,
        }.items():
            setattr(game_leaderboard_edited_record, key, value)

        db.commit()

        db.refresh(game_leaderboard_edited_record)

        game_leaderboard_edited_record = (
            game_leaderboard_edited_record.to_dict()
            if hasattr(game_leaderboard_edited_record, "to_dict")
            else vars(game_leaderboard_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_leaderboard_edited_record": game_leaderboard_edited_record},
    }
    return res


async def delete_game_leaderboard_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GameLeaderboard)
    query = query.filter(and_(models.GameLeaderboard.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        game_leaderboard_deleted = record_to_delete.to_dict()
    else:
        game_leaderboard_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_leaderboard_deleted": game_leaderboard_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJhcHVydmEuc21yaXRpQG1heXNvbi5kZXYiLCAidXNlcl9pZCI6ICJiNWNiNmVmMDI2MDY0ZmRiODE5NzNiNzIxYzFjYzQyZCIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJBcHVydmFTbXJpdGkiLCAic2lnbnVwX3F1ZXN0aW9uIjogMywgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODM5NTQ0OTMsICJleHBpcnlfdGltZSI6IDE3ODM5NTQ0OTN9xyvg1tQSQRjOv-gGBiHv-BCTDaM_eosFycbZ0DjQuxO1elnItQbBrWTw9hst1U5oemqYzkGgzsK67XL3ZUJXBw",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_4de9ed15d457405f9ccb348cb5faa992",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def put_user_game_settings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserGameSettingsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    hard_mode_enabled: Union[int, float] = raw_data.hard_mode_enabled
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserGameSettings)
    query = query.filter(and_(models.UserGameSettings.id == id))
    user_game_settings_edited_record = query.first()

    if user_game_settings_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "hard_mode_enabled": hard_mode_enabled,
        }.items():
            setattr(user_game_settings_edited_record, key, value)

        db.commit()

        db.refresh(user_game_settings_edited_record)

        user_game_settings_edited_record = (
            user_game_settings_edited_record.to_dict()
            if hasattr(user_game_settings_edited_record, "to_dict")
            else vars(user_game_settings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_game_settings_edited_record": user_game_settings_edited_record},
    }
    return res


async def delete_user_game_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserGameSettings)
    query = query.filter(and_(models.UserGameSettings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_game_settings_deleted = record_to_delete.to_dict()
    else:
        user_game_settings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_game_settings_deleted": user_game_settings_deleted},
    }
    return res


async def put_social_friendships_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSocialFriendshipsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    friend_user_id: Union[int, float] = raw_data.friend_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SocialFriendships)
    query = query.filter(and_(models.SocialFriendships.id == id))
    social_friendships_edited_record = query.first()

    if social_friendships_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "friend_user_id": friend_user_id,
        }.items():
            setattr(social_friendships_edited_record, key, value)

        db.commit()

        db.refresh(social_friendships_edited_record)

        social_friendships_edited_record = (
            social_friendships_edited_record.to_dict()
            if hasattr(social_friendships_edited_record, "to_dict")
            else vars(social_friendships_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"social_friendships_edited_record": social_friendships_edited_record},
    }
    return res


async def delete_social_friendships_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SocialFriendships)
    query = query.filter(and_(models.SocialFriendships.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        social_friendships_deleted = record_to_delete.to_dict()
    else:
        social_friendships_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"social_friendships_deleted": social_friendships_deleted},
    }
    return res


async def put_game_daily_words_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGameDailyWordsId,
):
    id: str = raw_data.id
    word: str = raw_data.word
    game_date_dt: str = convert_to_datetime(raw_data.game_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.GameDailyWords)
    query = query.filter(and_(models.GameDailyWords.id == id))
    game_daily_words_edited_record = query.first()

    if game_daily_words_edited_record:
        for key, value in {
            "id": id,
            "word": word,
            "game_date_dt": game_date_dt,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(game_daily_words_edited_record, key, value)

        db.commit()

        db.refresh(game_daily_words_edited_record)

        game_daily_words_edited_record = (
            game_daily_words_edited_record.to_dict()
            if hasattr(game_daily_words_edited_record, "to_dict")
            else vars(game_daily_words_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_daily_words_edited_record": game_daily_words_edited_record},
    }
    return res


async def delete_game_daily_words_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GameDailyWords)
    query = query.filter(and_(models.GameDailyWords.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        game_daily_words_deleted = record_to_delete.to_dict()
    else:
        game_daily_words_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_daily_words_deleted": game_daily_words_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """e8HB2e22viuyDPdBK205zbnGIb9t4r7p9-uh1A6Tm2g=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
