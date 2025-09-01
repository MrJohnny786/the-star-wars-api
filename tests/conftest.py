"""Test configuration and fixtures"""

import asyncio
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from tortoise import Tortoise

from app.main import app
from app.models.database import Character, Film, Starship


# Async test configuration
@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="function")
async def client():
    """Create a test client for API testing"""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac


@pytest_asyncio.fixture(scope="function")
async def db():
    """Initialize test database"""
    # Initialize Tortoise ORM for testing
    await Tortoise.init(
        modules={"models": ["app.models.database"]},
        db_url="sqlite://:memory:"
    )
    
    # Create all tables
    await Tortoise.generate_schemas()
    
    yield
    
    # Clean up
    await Tortoise.close_connections()


@pytest_asyncio.fixture
async def sample_character(db):
    """Create a sample character for testing"""
    character = await Character.create(
        swapi_id=1,
        name="Luke Skywalker",
        height="172",
        mass="77",
        hair_color="blond",
        skin_color="fair",
        eye_color="blue",
        birth_year="19BBY",
        gender="male",
        homeworld="https://swapi.info/api/planets/1/"
    )
    return character


@pytest_asyncio.fixture
async def sample_film(db):
    """Create a sample film for testing"""
    film = await Film.create(
        swapi_id=1,
        title="A New Hope",
        episode_id=4,
        opening_crawl="It is a period of civil war...",
        director="George Lucas",
        producer="Gary Kurtz, Rick McCallum",
        release_date="1977-05-25"
    )
    return film


@pytest_asyncio.fixture
async def sample_starship(db):
    """Create a sample starship for testing"""
    starship = await Starship.create(
        swapi_id=2,
        name="CR90 corvette",
        model="CR90 corvette",
        manufacturer="Corellian Engineering Corporation",
        cost_in_credits="3500000",
        length="150",
        max_atmosphering_speed="950",
        crew="30-165",
        passengers="600",
        cargo_capacity="3000000",
        consumables="1 year",
        hyperdrive_rating="2.0",
        mglt="60",
        starship_class="corvette"
    )
    return starship


@pytest_asyncio.fixture
async def sample_data_with_relationships(db):
    """Create sample data with relationships"""
    # Create entities
    character = await Character.create(
        swapi_id=1,
        name="Luke Skywalker",
        height="172",
        mass="77",
        hair_color="blond",
        skin_color="fair",
        eye_color="blue",
        birth_year="19BBY",
        gender="male",
        homeworld="https://swapi.info/api/planets/1/"
    )
    
    film = await Film.create(
        swapi_id=1,
        title="A New Hope",
        episode_id=4,
        opening_crawl="It is a period of civil war...",
        director="George Lucas",
        producer="Gary Kurtz, Rick McCallum"
    )
    
    starship = await Starship.create(
        swapi_id=12,
        name="X-wing",
        model="T-65 X-wing",
        manufacturer="Incom Corporation",
        cost_in_credits="149999",
        length="12.5",
        max_atmosphering_speed="1050",
        crew="1",
        passengers="0",
        cargo_capacity="110",
        consumables="1 week",
        hyperdrive_rating="1.0",
        mglt="100",
        starship_class="Starfighter"
    )
    
    # Create relationships
    await character.films.add(film)
    await character.starships.add(starship)
    
    return {
        "character": character,
        "film": film,
        "starship": starship
    }