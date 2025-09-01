import logging
from typing import List
from fastapi import APIRouter, HTTPException, BackgroundTasks, Depends, Query
from fastapi.responses import JSONResponse

from app.models.database import Character, Film, Starship
from app.schemas.starwars import (
    CharacterResponse, CharacterDetailResponse,
    FilmResponse, FilmDetailResponse,
    StarshipResponse, StarshipDetailResponse,
    PaginatedCharactersResponse, PaginatedFilmsResponse, PaginatedStarshipsResponse,
    PaginationParams, SearchRequest, FetchOperationResponse, ErrorResponse
)
from app.services.swapi_service import fetch_and_store_all_data, SWAPIService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/starwars", tags=["Star Wars"])


# Helper function for pagination
def get_pagination_params(
    limit: int = Query(20, ge=1, le=100, description="Items per page"),
    offset: int = Query(0, ge=0, description="Items to skip")
) -> PaginationParams:
    return PaginationParams(limit=limit, offset=offset)


# Helper function to build paginated response
async def build_paginated_response(model_class, pagination: PaginationParams, search_filter=None):
    """Build paginated response for any model"""
    query = model_class.all()
    
    if search_filter:
        query = query.filter(**search_filter)
    
    total = await query.count()
    items = await query.offset(pagination.offset).limit(pagination.limit)
    
    has_next = (pagination.offset + pagination.limit) < total
    has_prev = pagination.offset > 0
    
    return {
        "total": total,
        "limit": pagination.limit,
        "offset": pagination.offset,
        "has_next": has_next,
        "has_prev": has_prev,
        "items": items
    }


# FETCH ENDPOINTS - Store data from SWAPI
@router.post("/fetch-all", response_model=FetchOperationResponse)
async def fetch_all_data(background_tasks: BackgroundTasks):
    """Fetch and store all Star Wars data from SWAPI in the background"""
    try:
        background_tasks.add_task(fetch_and_store_all_data)
        return FetchOperationResponse(
            success=True,
            message="Data fetching started in background",
            counts={}
        )
    except Exception as e:
        logger.error(f"Error starting fetch operation: {e}")
        raise HTTPException(status_code=500, detail="Failed to start data fetch operation")


@router.post("/characters/fetch", response_model=FetchOperationResponse)
async def fetch_characters():
    """Fetch and store characters from SWAPI"""
    try:
        async with SWAPIService() as swapi:
            count = await swapi.fetch_and_store_characters()
            return FetchOperationResponse(
                success=True,
                message=f"Successfully fetched and stored {count} characters",
                counts={"characters": count}
            )
    except Exception as e:
        logger.error(f"Error fetching characters: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch characters from SWAPI")


@router.post("/films/fetch", response_model=FetchOperationResponse)
async def fetch_films():
    """Fetch and store films from SWAPI"""
    try:
        async with SWAPIService() as swapi:
            count = await swapi.fetch_and_store_films()
            return FetchOperationResponse(
                success=True,
                message=f"Successfully fetched and stored {count} films",
                counts={"films": count}
            )
    except Exception as e:
        logger.error(f"Error fetching films: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch films from SWAPI")


@router.post("/starships/fetch", response_model=FetchOperationResponse)
async def fetch_starships():
    """Fetch and store starships from SWAPI"""
    try:
        async with SWAPIService() as swapi:
            count = await swapi.fetch_and_store_starships()
            return FetchOperationResponse(
                success=True,
                message=f"Successfully fetched and stored {count} starships",
                counts={"starships": count}
            )
    except Exception as e:
        logger.error(f"Error fetching starships: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch starships from SWAPI")


# CHARACTER ENDPOINTS
@router.get("/characters", response_model=PaginatedCharactersResponse)
async def get_characters(pagination: PaginationParams = Depends(get_pagination_params)):
    """Get all characters with pagination"""
    try:
        result = await build_paginated_response(Character, pagination)
        return PaginatedCharactersResponse(**result)
    except Exception as e:
        logger.error(f"Error fetching characters: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch characters")


@router.get("/characters/search", response_model=PaginatedCharactersResponse)
async def search_characters(
    query: str = Query(..., min_length=1, description="Search query"),
    pagination: PaginationParams = Depends(get_pagination_params)
):
    """Search characters by name"""
    try:
        search_filter = {"name__icontains": query}
        result = await build_paginated_response(Character, pagination, search_filter)
        return PaginatedCharactersResponse(**result)
    except Exception as e:
        logger.error(f"Error searching characters: {e}")
        raise HTTPException(status_code=500, detail="Failed to search characters")


@router.get("/characters/{character_id}", response_model=CharacterDetailResponse)
async def get_character(character_id: int):
    """Get a specific character with relationships"""
    try:
        character = await Character.filter(id=character_id).first()
        if not character:
            raise HTTPException(status_code=404, detail="Character not found")
        
        # Fetch relationships manually
        films = await character.films.all()
        starships = await character.starships.all()
        
        # Build response manually to properly handle relationships
        return CharacterDetailResponse(
            id=character.id,
            swapi_id=character.swapi_id,
            name=character.name,
            height=character.height,
            mass=character.mass,
            hair_color=character.hair_color,
            skin_color=character.skin_color,
            eye_color=character.eye_color,
            birth_year=character.birth_year,
            gender=character.gender,
            homeworld=character.homeworld,
            created_at=character.created_at,
            updated_at=character.updated_at,
            films=[FilmResponse.from_orm(film) for film in films],
            starships=[StarshipResponse.from_orm(starship) for starship in starships]
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching character {character_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch character")


# FILM ENDPOINTS
@router.get("/films", response_model=PaginatedFilmsResponse)
async def get_films(pagination: PaginationParams = Depends(get_pagination_params)):
    """Get all films with pagination"""
    try:
        result = await build_paginated_response(Film, pagination)
        return PaginatedFilmsResponse(**result)
    except Exception as e:
        logger.error(f"Error fetching films: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch films")


@router.get("/films/search", response_model=PaginatedFilmsResponse)
async def search_films(
    query: str = Query(..., min_length=1, description="Search query"),
    pagination: PaginationParams = Depends(get_pagination_params)
):
    """Search films by title"""
    try:
        search_filter = {"title__icontains": query}
        result = await build_paginated_response(Film, pagination, search_filter)
        return PaginatedFilmsResponse(**result)
    except Exception as e:
        logger.error(f"Error searching films: {e}")
        raise HTTPException(status_code=500, detail="Failed to search films")


@router.get("/films/{film_id}", response_model=FilmDetailResponse)
async def get_film(film_id: int):
    """Get a specific film with relationships"""
    try:
        film = await Film.filter(id=film_id).first()
        if not film:
            raise HTTPException(status_code=404, detail="Film not found")
        
        # Fetch relationships manually
        characters = await film.characters.all()
        starships = await film.starships.all()
        
        # Build response manually to properly handle relationships
        return FilmDetailResponse(
            id=film.id,
            swapi_id=film.swapi_id,
            title=film.title,
            episode_id=film.episode_id,
            opening_crawl=film.opening_crawl,
            director=film.director,
            producer=film.producer,
            release_date=film.release_date,
            created_at=film.created_at,
            updated_at=film.updated_at,
            characters=[CharacterResponse.from_orm(character) for character in characters],
            starships=[StarshipResponse.from_orm(starship) for starship in starships]
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching film {film_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch film")


# STARSHIP ENDPOINTS
@router.get("/starships", response_model=PaginatedStarshipsResponse)
async def get_starships(pagination: PaginationParams = Depends(get_pagination_params)):
    """Get all starships with pagination"""
    try:
        result = await build_paginated_response(Starship, pagination)
        return PaginatedStarshipsResponse(**result)
    except Exception as e:
        logger.error(f"Error fetching starships: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch starships")


@router.get("/starships/search", response_model=PaginatedStarshipsResponse)
async def search_starships(
    query: str = Query(..., min_length=1, description="Search query"),
    pagination: PaginationParams = Depends(get_pagination_params)
):
    """Search starships by name"""
    try:
        search_filter = {"name__icontains": query}
        result = await build_paginated_response(Starship, pagination, search_filter)
        return PaginatedStarshipsResponse(**result)
    except Exception as e:
        logger.error(f"Error searching starships: {e}")
        raise HTTPException(status_code=500, detail="Failed to search starships")


@router.get("/starships/{starship_id}", response_model=StarshipDetailResponse)
async def get_starship(starship_id: int):
    """Get a specific starship with relationships"""
    try:
        starship = await Starship.filter(id=starship_id).first()
        if not starship:
            raise HTTPException(status_code=404, detail="Starship not found")
        
        # Fetch relationships manually
        pilots = await starship.pilots.all()
        films = await starship.films.all()
        
        # Build response manually to properly handle relationships
        return StarshipDetailResponse(
            id=starship.id,
            swapi_id=starship.swapi_id,
            name=starship.name,
            model=starship.model,
            manufacturer=starship.manufacturer,
            cost_in_credits=starship.cost_in_credits,
            length=starship.length,
            max_atmosphering_speed=starship.max_atmosphering_speed,
            crew=starship.crew,
            passengers=starship.passengers,
            cargo_capacity=starship.cargo_capacity,
            consumables=starship.consumables,
            hyperdrive_rating=starship.hyperdrive_rating,
            mglt=starship.mglt,
            starship_class=starship.starship_class,
            created_at=starship.created_at,
            updated_at=starship.updated_at,
            pilots=[CharacterResponse.from_orm(pilot) for pilot in pilots],
            films=[FilmResponse.from_orm(film) for film in films]
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching starship {starship_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch starship")


# STATISTICS ENDPOINT
@router.get("/stats")
async def get_stats():
    """Get statistics about stored data"""
    try:
        character_count = await Character.all().count()
        film_count = await Film.all().count()
        starship_count = await Starship.all().count()
        
        return {
            "characters": character_count,
            "films": film_count,
            "starships": starship_count,
            "total": character_count + film_count + starship_count
        }
    except Exception as e:
        logger.error(f"Error fetching stats: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch statistics")