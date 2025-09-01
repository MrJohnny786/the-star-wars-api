from datetime import datetime, date
from typing import List, Optional
from pydantic import BaseModel, Field


# Base schemas
class CharacterBase(BaseModel):
    name: str = Field(..., description="Character's name")
    height: Optional[str] = Field(None, description="Character's height")
    mass: Optional[str] = Field(None, description="Character's mass")
    hair_color: Optional[str] = Field(None, description="Character's hair color")
    skin_color: Optional[str] = Field(None, description="Character's skin color")
    eye_color: Optional[str] = Field(None, description="Character's eye color")
    birth_year: Optional[str] = Field(None, description="Character's birth year")
    gender: Optional[str] = Field(None, description="Character's gender")
    homeworld: Optional[str] = Field(None, description="Character's homeworld URL")


class FilmBase(BaseModel):
    title: str = Field(..., description="Film title")
    episode_id: Optional[int] = Field(None, description="Episode number")
    opening_crawl: Optional[str] = Field(None, description="Opening crawl text")
    director: Optional[str] = Field(None, description="Film director")
    producer: Optional[str] = Field(None, description="Film producer")
    release_date: Optional[date] = Field(None, description="Film release date")


class StarshipBase(BaseModel):
    name: str = Field(..., description="Starship name")
    model: Optional[str] = Field(None, description="Starship model")
    manufacturer: Optional[str] = Field(None, description="Starship manufacturer")
    cost_in_credits: Optional[str] = Field(None, description="Cost in credits")
    length: Optional[str] = Field(None, description="Starship length")
    max_atmosphering_speed: Optional[str] = Field(None, description="Maximum atmospheric speed")
    crew: Optional[str] = Field(None, description="Crew size")
    passengers: Optional[str] = Field(None, description="Passenger capacity")
    cargo_capacity: Optional[str] = Field(None, description="Cargo capacity")
    consumables: Optional[str] = Field(None, description="Consumables duration")
    hyperdrive_rating: Optional[str] = Field(None, description="Hyperdrive rating")
    mglt: Optional[str] = Field(None, description="MGLT speed")
    starship_class: Optional[str] = Field(None, description="Starship class")


# Response schemas (includes IDs and timestamps)
class CharacterResponse(CharacterBase):
    id: int = Field(..., description="Database ID")
    swapi_id: Optional[int] = Field(None, description="SWAPI ID")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    
    class Config:
        orm_mode = True


class FilmResponse(FilmBase):
    id: int = Field(..., description="Database ID")
    swapi_id: Optional[int] = Field(None, description="SWAPI ID")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    
    class Config:
        orm_mode = True


class StarshipResponse(StarshipBase):
    id: int = Field(..., description="Database ID")
    swapi_id: Optional[int] = Field(None, description="SWAPI ID")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    
    class Config:
        orm_mode = True


# Extended response schemas with relationships
class CharacterDetailResponse(CharacterResponse):
    films: List[FilmResponse] = Field(default_factory=list, description="Associated films")
    starships: List[StarshipResponse] = Field(default_factory=list, description="Associated starships")


class FilmDetailResponse(FilmResponse):
    characters: List[CharacterResponse] = Field(default_factory=list, description="Associated characters")
    starships: List[StarshipResponse] = Field(default_factory=list, description="Associated starships")


class StarshipDetailResponse(StarshipResponse):
    pilots: List[CharacterResponse] = Field(default_factory=list, description="Associated pilots")
    films: List[FilmResponse] = Field(default_factory=list, description="Associated films")


# Pagination schemas
class PaginationParams(BaseModel):
    limit: int = Field(default=20, ge=1, le=100, description="Number of items per page")
    offset: int = Field(default=0, ge=0, description="Number of items to skip")


class PaginatedResponse(BaseModel):
    total: int = Field(..., description="Total number of items")
    limit: int = Field(..., description="Number of items per page")
    offset: int = Field(..., description="Number of items skipped")
    has_next: bool = Field(..., description="Whether there are more items")
    has_prev: bool = Field(..., description="Whether there are previous items")


class PaginatedCharactersResponse(PaginatedResponse):
    items: List[CharacterResponse] = Field(..., description="List of characters")


class PaginatedFilmsResponse(PaginatedResponse):
    items: List[FilmResponse] = Field(..., description="List of films")


class PaginatedStarshipsResponse(PaginatedResponse):
    items: List[StarshipResponse] = Field(..., description="List of starships")


# Search request schemas
class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1, description="Search query")
    limit: int = Field(default=20, ge=1, le=100, description="Number of results")
    offset: int = Field(default=0, ge=0, description="Number of results to skip")


# Fetch operation response schemas
class FetchOperationResponse(BaseModel):
    success: bool = Field(..., description="Whether the operation was successful")
    message: str = Field(..., description="Operation result message")
    counts: dict = Field(default_factory=dict, description="Count of items processed")


# Error response schemas
class ErrorResponse(BaseModel):
    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Error message")
    details: Optional[dict] = Field(None, description="Additional error details")