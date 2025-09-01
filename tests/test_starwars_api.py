"""Test Star Wars API endpoints"""

import pytest
from unittest.mock import patch, AsyncMock
from httpx import AsyncClient

from app.models.database import Character, Film, Starship


class TestCharacterEndpoints:
    """Test character-related endpoints"""
    
    @pytest.mark.asyncio
    async def test_get_characters_empty(self, client: AsyncClient, db):
        """Test getting characters when database is empty"""
        response = await client.get("/api/v1/starwars/characters")
        assert response.status_code == 200
        
        data = response.json()
        assert data["total"] == 0
        assert data["items"] == []
        assert data["has_next"] is False
        assert data["has_prev"] is False
    
    @pytest.mark.asyncio
    async def test_get_characters_with_data(self, client: AsyncClient, sample_character):
        """Test getting characters with data"""
        response = await client.get("/api/v1/starwars/characters")
        assert response.status_code == 200
        
        data = response.json()
        assert data["total"] == 1
        assert len(data["items"]) == 1
        assert data["items"][0]["name"] == "Luke Skywalker"
        assert data["items"][0]["swapi_id"] == 1
    
    @pytest.mark.asyncio
    async def test_get_characters_pagination(self, client: AsyncClient, db):
        """Test character pagination"""
        # Create multiple characters
        for i in range(25):
            await Character.create(
                swapi_id=i + 1,
                name=f"Character {i + 1}",
                height="180",
                mass="80"
            )
        
        # Test first page
        response = await client.get("/api/v1/starwars/characters?limit=10&offset=0")
        assert response.status_code == 200
        
        data = response.json()
        assert data["total"] == 25
        assert len(data["items"]) == 10
        assert data["has_next"] is True
        assert data["has_prev"] is False
        
        # Test second page
        response = await client.get("/api/v1/starwars/characters?limit=10&offset=10")
        assert response.status_code == 200
        
        data = response.json()
        assert data["total"] == 25
        assert len(data["items"]) == 10
        assert data["has_next"] is True
        assert data["has_prev"] is True
    
    @pytest.mark.asyncio
    async def test_get_character_by_id(self, client: AsyncClient, sample_character):
        """Test getting a character by ID"""
        response = await client.get(f"/api/v1/starwars/characters/{sample_character.id}")
        assert response.status_code == 200
        
        data = response.json()
        assert data["name"] == "Luke Skywalker"
        assert data["id"] == sample_character.id
        assert "films" in data
        assert "starships" in data
    
    @pytest.mark.asyncio
    async def test_get_character_not_found(self, client: AsyncClient, db):
        """Test getting a non-existent character"""
        response = await client.get("/api/v1/starwars/characters/999")
        assert response.status_code == 404
        
        data = response.json()
        assert "error" in data
        assert data["message"] == "Character not found"
    
    @pytest.mark.asyncio
    async def test_search_characters(self, client: AsyncClient, db):
        """Test searching characters by name"""
        # Create test characters
        await Character.create(swapi_id=1, name="Luke Skywalker", height="172")
        await Character.create(swapi_id=2, name="Darth Vader", height="202")
        await Character.create(swapi_id=3, name="Princess Leia", height="150")
        
        # Search for "Luke"
        response = await client.get("/api/v1/starwars/characters/search?query=Luke")
        assert response.status_code == 200
        
        data = response.json()
        assert data["total"] == 1
        assert data["items"][0]["name"] == "Luke Skywalker"
        
        # Search for "a" (should match Vader and Leia)
        response = await client.get("/api/v1/starwars/characters/search?query=a")
        assert response.status_code == 200
        
        data = response.json()
        assert data["total"] == 3
    
    @pytest.mark.asyncio
    @patch('app.services.swapi_service.SWAPIService.fetch_and_store_characters')
    async def test_fetch_characters(self, mock_fetch, client: AsyncClient, db):
        """Test fetching characters from SWAPI"""
        mock_fetch.return_value = 5
        
        response = await client.post("/api/v1/starwars/characters/fetch")
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert "Successfully fetched and stored 5 characters" in data["message"]
        assert data["counts"]["characters"] == 5


class TestFilmEndpoints:
    """Test film-related endpoints"""
    
    @pytest.mark.asyncio
    async def test_get_films(self, client: AsyncClient, sample_film):
        """Test getting films"""
        response = await client.get("/api/v1/starwars/films")
        assert response.status_code == 200
        
        data = response.json()
        assert data["total"] == 1
        assert len(data["items"]) == 1
        assert data["items"][0]["title"] == "A New Hope"
    
    @pytest.mark.asyncio
    async def test_get_film_by_id(self, client: AsyncClient, sample_film):
        """Test getting a film by ID"""
        response = await client.get(f"/api/v1/starwars/films/{sample_film.id}")
        assert response.status_code == 200
        
        data = response.json()
        assert data["title"] == "A New Hope"
        assert data["episode_id"] == 4
        assert "characters" in data
        assert "starships" in data
    
    @pytest.mark.asyncio
    async def test_search_films(self, client: AsyncClient, db):
        """Test searching films by title"""
        await Film.create(swapi_id=1, title="A New Hope", episode_id=4)
        await Film.create(swapi_id=2, title="The Empire Strikes Back", episode_id=5)
        
        response = await client.get("/api/v1/starwars/films/search?query=Hope")
        assert response.status_code == 200
        
        data = response.json()
        assert data["total"] == 1
        assert data["items"][0]["title"] == "A New Hope"
    
    @pytest.mark.asyncio
    @patch('app.services.swapi_service.SWAPIService.fetch_and_store_films')
    async def test_fetch_films(self, mock_fetch, client: AsyncClient, db):
        """Test fetching films from SWAPI"""
        mock_fetch.return_value = 6
        
        response = await client.post("/api/v1/starwars/films/fetch")
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert "6 films" in data["message"]


class TestStarshipEndpoints:
    """Test starship-related endpoints"""
    
    @pytest.mark.asyncio
    async def test_get_starships(self, client: AsyncClient, sample_starship):
        """Test getting starships"""
        response = await client.get("/api/v1/starwars/starships")
        assert response.status_code == 200
        
        data = response.json()
        assert data["total"] == 1
        assert len(data["items"]) == 1
        assert data["items"][0]["name"] == "CR90 corvette"
    
    @pytest.mark.asyncio
    async def test_get_starship_by_id(self, client: AsyncClient, sample_starship):
        """Test getting a starship by ID"""
        response = await client.get(f"/api/v1/starwars/starships/{sample_starship.id}")
        assert response.status_code == 200
        
        data = response.json()
        assert data["name"] == "CR90 corvette"
        assert data["starship_class"] == "corvette"
        assert "pilots" in data
        assert "films" in data
    
    @pytest.mark.asyncio
    async def test_search_starships(self, client: AsyncClient, db):
        """Test searching starships by name"""
        await Starship.create(swapi_id=1, name="X-wing", model="T-65 X-wing")
        await Starship.create(swapi_id=2, name="Millennium Falcon", model="YT-1300")
        
        response = await client.get("/api/v1/starwars/starships/search?query=X-wing")
        assert response.status_code == 200
        
        data = response.json()
        assert data["total"] == 1
        assert data["items"][0]["name"] == "X-wing"
    
    @pytest.mark.asyncio
    @patch('app.services.swapi_service.SWAPIService.fetch_and_store_starships')
    async def test_fetch_starships(self, mock_fetch, client: AsyncClient, db):
        """Test fetching starships from SWAPI"""
        mock_fetch.return_value = 10
        
        response = await client.post("/api/v1/starwars/starships/fetch")
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert "10 starships" in data["message"]


class TestRelationshipsAndStats:
    """Test relationship endpoints and statistics"""
    
    @pytest.mark.asyncio
    async def test_character_with_relationships(self, client: AsyncClient, sample_data_with_relationships):
        """Test character detail with relationships"""
        character = sample_data_with_relationships["character"]
        
        response = await client.get(f"/api/v1/starwars/characters/{character.id}")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data["films"]) == 1
        assert len(data["starships"]) == 1
        assert data["films"][0]["title"] == "A New Hope"
        assert data["starships"][0]["name"] == "X-wing"
    
    @pytest.mark.asyncio
    async def test_stats_endpoint(self, client: AsyncClient, sample_data_with_relationships):
        """Test statistics endpoint"""
        response = await client.get("/api/v1/starwars/stats")
        assert response.status_code == 200
        
        data = response.json()
        assert data["characters"] == 1
        assert data["films"] == 1
        assert data["starships"] == 1
        assert data["total"] == 3
    
    @pytest.mark.asyncio
    @patch('app.services.swapi_service.fetch_and_store_all_data')
    async def test_fetch_all_data(self, mock_fetch, client: AsyncClient, db):
        """Test fetching all data from SWAPI in background"""
        mock_fetch.return_value = {"characters": 5, "films": 6, "starships": 10}
        
        response = await client.post("/api/v1/starwars/fetch-all")
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert "background" in data["message"]


class TestErrorHandling:
    """Test error handling and validation"""
    
    @pytest.mark.asyncio
    async def test_invalid_pagination_params(self, client: AsyncClient, db):
        """Test invalid pagination parameters"""
        response = await client.get("/api/v1/starwars/characters?limit=-1")
        assert response.status_code == 422
        
        response = await client.get("/api/v1/starwars/characters?limit=101")
        assert response.status_code == 422
        
        response = await client.get("/api/v1/starwars/characters?offset=-1")
        assert response.status_code == 422
    
    @pytest.mark.asyncio
    async def test_invalid_search_query(self, client: AsyncClient, db):
        """Test invalid search query"""
        response = await client.get("/api/v1/starwars/characters/search?query=")
        assert response.status_code == 422
    
    @pytest.mark.asyncio
    async def test_nonexistent_endpoints(self, client: AsyncClient, db):
        """Test accessing non-existent endpoints"""
        response = await client.get("/api/v1/starwars/invalid")
        assert response.status_code == 404
        
        response = await client.get("/api/v1/starwars/characters/999/invalid")
        assert response.status_code == 404