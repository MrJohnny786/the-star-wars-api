"""Test SWAPI service functionality"""

import pytest
from unittest.mock import patch, AsyncMock, Mock
from aiohttp import ClientError

from app.services.swapi_service import SWAPIService, fetch_and_store_all_data
from app.models.database import Character, Film, Starship


class TestSWAPIService:
    """Test SWAPI service methods"""
    
    @pytest.mark.asyncio
    async def test_swapi_service_context_manager(self):
        """Test SWAPI service context manager"""
        async with SWAPIService() as swapi:
            assert swapi.session is not None
        # Session should be closed after context
    
    def test_extract_id_from_url(self):
        """Test extracting ID from SWAPI URL"""
        swapi = SWAPIService()
        
        # Valid URLs
        assert swapi._extract_id_from_url("https://swapi.info/api/people/1/") == 1
        assert swapi._extract_id_from_url("https://swapi.info/api/films/4/") == 4
        assert swapi._extract_id_from_url("https://swapi.info/api/starships/12/") == 12
        
        # Invalid URLs
        assert swapi._extract_id_from_url("invalid-url") is None
        assert swapi._extract_id_from_url("") is None
        assert swapi._extract_id_from_url("https://swapi.info/api/people/") is None
    
    @pytest.mark.asyncio
    @patch('aiohttp.ClientSession.get')
    async def test_make_request_success(self, mock_get):
        """Test successful API request"""
        mock_response = AsyncMock()
        mock_response.json = AsyncMock(return_value={"name": "Luke Skywalker"})
        mock_response.raise_for_status = lambda: None
        mock_get.return_value.__aenter__.return_value = mock_response
        
        async with SWAPIService() as swapi:
            result = await swapi._make_request("https://swapi.info/api/people/1/")
            assert result == {"name": "Luke Skywalker"}
    
    @pytest.mark.asyncio
    @patch('aiohttp.ClientSession.get')
    async def test_make_request_http_error(self, mock_get):
        """Test API request with HTTP error"""
        mock_response = AsyncMock()
        mock_response.raise_for_status = Mock(side_effect=ClientError("HTTP 404"))
        mock_get.return_value.__aenter__.return_value = mock_response
        
        async with SWAPIService() as swapi:
            with pytest.raises(ClientError):
                await swapi._make_request("https://swapi.info/api/people/786/")
    
    @pytest.mark.asyncio
    @patch('app.services.swapi_service.SWAPIService.fetch_all_data')
    async def test_fetch_and_store_characters(self, mock_fetch_data, db):
        """Test fetching and storing characters"""
        mock_fetch_data.return_value = [
            {
                "name": "Luke Skywalker",
                "height": "172",
                "mass": "77",
                "hair_color": "blond",
                "url": "https://swapi.info/api/people/1/"
            },
            {
                "name": "Darth Vader",
                "height": "202",
                "mass": "136",
                "hair_color": "none",
                "url": "https://swapi.info/api/people/4/"
            }
        ]
        
        async with SWAPIService() as swapi:
            count = await swapi.fetch_and_store_characters()
            
        assert count == 2
        
        # Verify data was stored
        characters = await Character.all()
        assert len(characters) == 2
        assert characters[0].name in ["Luke Skywalker", "Darth Vader"]
        assert characters[1].name in ["Luke Skywalker", "Darth Vader"]
    
    @pytest.mark.asyncio
    @patch('app.services.swapi_service.SWAPIService.fetch_all_data')
    async def test_fetch_and_store_films(self, mock_fetch_data, db):
        """Test fetching and storing films"""
        mock_fetch_data.return_value = [
            {
                "title": "A New Hope",
                "episode_id": 4,
                "director": "George Lucas",
                "producer": "Gary Kurtz, Rick McCallum",
                "release_date": "1977-05-25",
                "url": "https://swapi.info/api/films/1/"
            }
        ]
        
        async with SWAPIService() as swapi:
            count = await swapi.fetch_and_store_films()
            
        assert count == 1
        
        # Verify data was stored
        films = await Film.all()
        assert len(films) == 1
        assert films[0].title == "A New Hope"
        assert films[0].episode_id == 4
    
    @pytest.mark.asyncio
    @patch('app.services.swapi_service.SWAPIService.fetch_all_data')
    async def test_fetch_and_store_starships(self, mock_fetch_data, db):
        """Test fetching and storing starships"""
        mock_fetch_data.return_value = [
            {
                "name": "CR90 corvette",
                "model": "CR90 corvette",
                "manufacturer": "Corellian Engineering Corporation",
                "cost_in_credits": "3500000",
                "length": "150",
                "starship_class": "corvette",
                "url": "https://swapi.info/api/starships/2/"
            }
        ]
        
        async with SWAPIService() as swapi:
            count = await swapi.fetch_and_store_starships()
            
        assert count == 1
        
        # Verify data was stored
        starships = await Starship.all()
        assert len(starships) == 1
        assert starships[0].name == "CR90 corvette"
        assert starships[0].starship_class == "corvette"
    
    
    
    @pytest.mark.asyncio
    @patch('app.services.swapi_service.SWAPIService._make_request')
    async def test_fetch_all_data_single_page(self, mock_request):
        """Test fetching all data with single page response"""
        mock_request.return_value = {
            "results": [{"name": "Luke Skywalker"}],
            "next": None
        }
        
        async with SWAPIService() as swapi:
            results = await swapi.fetch_all_data("people")
            
        assert len(results) == 1
        assert results[0]["name"] == "Luke Skywalker"
        mock_request.assert_called_once()
    
    @pytest.mark.asyncio
    @patch('app.services.swapi_service.SWAPIService._make_request')
    async def test_fetch_all_data_multiple_pages(self, mock_request):
        """Test fetching all data with multiple page response"""
        mock_request.side_effect = [
            {
                "results": [{"name": "Luke Skywalker"}],
                "next": "https://swapi.info/api/people/?page=2"
            },
            {
                "results": [{"name": "Darth Vader"}],
                "next": None
            }
        ]
        
        async with SWAPIService() as swapi:
            results = await swapi.fetch_all_data("people")
            
        assert len(results) == 2
        assert results[0]["name"] == "Luke Skywalker"
        assert results[1]["name"] == "Darth Vader"
        assert mock_request.call_count == 2
    
    @pytest.mark.asyncio
    @patch('app.services.swapi_service.SWAPIService.create_relationships')
    @patch('app.services.swapi_service.SWAPIService.fetch_and_store_starships')
    @patch('app.services.swapi_service.SWAPIService.fetch_and_store_films')
    @patch('app.services.swapi_service.SWAPIService.fetch_and_store_characters')
    async def test_fetch_and_store_all_data(
        self, 
        mock_characters, 
        mock_films, 
        mock_starships, 
        mock_relationships
    ):
        """Test fetching and storing all data"""
        mock_characters.return_value = 5
        mock_films.return_value = 6
        mock_starships.return_value = 10
        mock_relationships.return_value = None
        
        result = await fetch_and_store_all_data()
        
        assert result == {
            "characters": 5,
            "films": 6,
            "starships": 10
        }
        
        mock_characters.assert_called_once()
        mock_films.assert_called_once()
        mock_starships.assert_called_once()
        mock_relationships.assert_called_once()


class TestRelationshipCreation:
    """Test relationship creation between models"""
    
    @pytest.mark.asyncio
    @patch('app.services.swapi_service.SWAPIService.fetch_all_data')
    async def test_create_relationships(self, mock_fetch_data, db):
        """Test creating relationships between characters, films, and starships"""
        # Create test data first
        character = await Character.create(swapi_id=1, name="Luke Skywalker")
        film = await Film.create(swapi_id=1, title="A New Hope")
        starship = await Starship.create(swapi_id=12, name="X-wing")
        
        # Mock SWAPI response
        mock_fetch_data.return_value = [
            {
                "name": "Luke Skywalker",
                "url": "https://swapi.info/api/people/1/",
                "films": ["https://swapi.info/api/films/1/"],
                "starships": ["https://swapi.info/api/starships/12/"]
            }
        ]
        
        async with SWAPIService() as swapi:
            await swapi.create_relationships()
        
        # Reload character with relationships
        character = await Character.filter(id=character.id).prefetch_related('films', 'starships').first()
        
        # Verify relationships were created
        character_films = await character.films.all()
        character_starships = await character.starships.all()
        
        assert len(character_films) == 1
        assert len(character_starships) == 1
        assert character_films[0].title == "A New Hope"
        assert character_starships[0].name == "X-wing"