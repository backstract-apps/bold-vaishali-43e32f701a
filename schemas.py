from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class GameDailyWords(BaseModel):
    word: str
    game_date_dt: Any
    created_at_dt: Optional[Any]=None


class ReadGameDailyWords(BaseModel):
    word: str
    game_date_dt: Any
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GameLeaderboard(BaseModel):
    user_id: int
    leaderboard_rank: int
    current_streak: int
    total_games_won: int
    last_updated_dt: Optional[Any]=None


class ReadGameLeaderboard(BaseModel):
    user_id: int
    leaderboard_rank: int
    current_streak: int
    total_games_won: int
    last_updated_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GamePlayerStats(BaseModel):
    user_id: int
    current_streak: int
    max_streak: int
    total_games_played: int
    total_games_won: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadGamePlayerStats(BaseModel):
    user_id: int
    current_streak: int
    max_streak: int
    total_games_played: int
    total_games_won: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GameSessions(BaseModel):
    user_id: int
    daily_word_id: int
    guesses: Optional[str]=None
    status: str
    attempts_used: int
    completed_at_dt: Optional[Any]=None
    share_token: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadGameSessions(BaseModel):
    user_id: int
    daily_word_id: int
    guesses: Optional[str]=None
    status: str
    attempts_used: int
    completed_at_dt: Optional[Any]=None
    share_token: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SocialFriendships(BaseModel):
    user_id: int
    friend_user_id: int
    created_at_dt: Optional[Any]=None


class ReadSocialFriendships(BaseModel):
    user_id: int
    friend_user_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserGameSettings(BaseModel):
    user_id: int
    hard_mode_enabled: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserGameSettings(BaseModel):
    user_id: int
    hard_mode_enabled: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostSocialFriendships(BaseModel):
    user_id: Union[int, float] = Field(...)
    friend_user_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGameSessions(BaseModel):
    user_id: int = Field(...)
    daily_word_id: int = Field(...)
    guesses: Optional[str]=None
    status: str = Field(..., max_length=20)
    attempts_used: int = Field(...)
    completed_at_dt: Optional[str]=None
    share_token: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserGameSettings(BaseModel):
    user_id: int = Field(...)
    hard_mode_enabled: int = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGameDailyWords(BaseModel):
    word: str = Field(..., max_length=5)
    game_date_dt: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostGameLeaderboard(BaseModel):
    user_id: int = Field(...)
    leaderboard_rank: int = Field(...)
    current_streak: int = Field(...)
    total_games_won: int = Field(...)
    last_updated_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGamePlayerStats(BaseModel):
    user_id: int = Field(...)
    current_streak: int = Field(...)
    max_streak: int = Field(...)
    total_games_played: int = Field(...)
    total_games_won: int = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGamePlayerStatsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    current_streak: int = Field(...)
    max_streak: int = Field(...)
    total_games_played: int = Field(...)
    total_games_won: int = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGameSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    daily_word_id: int = Field(...)
    guesses: Optional[str]=None
    status: str = Field(..., max_length=20)
    attempts_used: int = Field(...)
    completed_at_dt: Optional[str]=None
    share_token: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGameLeaderboardId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    leaderboard_rank: int = Field(...)
    current_streak: int = Field(...)
    total_games_won: int = Field(...)
    last_updated_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserGameSettingsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    hard_mode_enabled: int = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSocialFriendshipsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    friend_user_id: int = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGameDailyWordsId(BaseModel):
    id: str = Field(..., max_length=100)
    word: str = Field(..., max_length=5)
    game_date_dt: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetSocialFriendshipsIdQueryParams(BaseModel):
    """Query parameter validation for get_social_friendships_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGameSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_game_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserGameSettingsIdQueryParams(BaseModel):
    """Query parameter validation for get_user_game_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGameDailyWordsIdQueryParams(BaseModel):
    """Query parameter validation for get_game_daily_words_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGameLeaderboardIdQueryParams(BaseModel):
    """Query parameter validation for get_game_leaderboard_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGamePlayerStatsIdQueryParams(BaseModel):
    """Query parameter validation for get_game_player_stats_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGamePlayerStatsIdQueryParams(BaseModel):
    """Query parameter validation for delete_game_player_stats_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGameSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_game_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGameLeaderboardIdQueryParams(BaseModel):
    """Query parameter validation for delete_game_leaderboard_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserGameSettingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_game_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSocialFriendshipsIdQueryParams(BaseModel):
    """Query parameter validation for delete_social_friendships_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGameDailyWordsIdQueryParams(BaseModel):
    """Query parameter validation for delete_game_daily_words_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
