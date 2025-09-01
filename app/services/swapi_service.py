import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
import aiohttp
import asyncio
from urllib.parse import urlparse

from app.models.database import Character, Film, Starship

logger = logging.getLogger(__name__)

class SWAPIService:
    BASE_URL = "https://swapi.info/api"
    
    def __init__(self):
        self.session: Optional[aiohttp.ClientSession] = None
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=30)
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def _make_request(self, url: str) -> Dict[str, Any]:
        """Make HTTP request to SWAPI with error handling"""
        if not self.session:
            raise RuntimeError("Service not initialized. Use async context manager.")
        
        try:
            async with self.session.get(url) as response:
                response.raise_for_status()
                return await response.json()
        except aiohttp.ClientError as e:
            logger.error(f"HTTP error fetching {url}: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error fetching {url}: {e}")
            raise
    
    def _extract_id_from_url(self, url: str) -> Optional[int]:
        """Extract ID from SWAPI URL"""
        try:
            # URLs like https://swapi.info/api/people/1/
            path_parts = urlparse(url).path.strip('/').split('/')
            return int(path_parts[-1])
        except (ValueError, IndexError):
            return None
    
    def _parse_date(self, date_str: str) -> Optional[datetime]:
        """Parse SWAPI date string"""
        try:
            return datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        except (ValueError, AttributeError):
            return None
    
    async def fetch_all_data(self, endpoint: str) -> List[Dict[str, Any]]:
        """Fetch all data from an endpoint (SWAPI returns direct arrays)"""
        url = f"{self.BASE_URL}/{endpoint}/"
        
        logger.info(f"Fetching: {url}")
        data = await self._make_request(url)
        
        # SWAPI returns direct arrays, not paginated objects
        if isinstance(data, list):
            return data
        elif isinstance(data, dict) and 'results' in data:
            # Fallback for paginated APIs
            all_data = data['results']
            next_url = data.get('next')
            
            while next_url:
                logger.info(f"Fetching next page: {next_url}")
                data = await self._make_request(next_url)
                all_data.extend(data.get('results', []))
                next_url = data.get('next')
                await asyncio.sleep(0.1)
            
            return all_data
        else:
            logger.error(f"Unexpected response format from {url}: {type(data)}")
            return []
    
    async def fetch_and_store_characters(self) -> int:
        """Fetch all characters from SWAPI and store in database"""
        characters_data = await self.fetch_all_data("people")
        stored_count = 0
        
        for char_data in characters_data:
            swapi_id = self._extract_id_from_url(char_data.get('url', ''))
            
            # Check if character already exists
            existing_char = await Character.filter(swapi_id=swapi_id).first()
            if existing_char:
                logger.info(f"Character {char_data.get('name')} already exists")
                continue
            
            # Create character
            character = await Character.create(
                swapi_id=swapi_id,
                name=char_data.get('name', ''),
                height=char_data.get('height'),
                mass=char_data.get('mass'),
                hair_color=char_data.get('hair_color'),
                skin_color=char_data.get('skin_color'),
                eye_color=char_data.get('eye_color'),
                birth_year=char_data.get('birth_year'),
                gender=char_data.get('gender'),
                homeworld=char_data.get('homeworld')
            )
            
            stored_count += 1
            logger.info(f"Stored character: {character.name}")
        
        return stored_count
    
    async def fetch_and_store_films(self) -> int:
        """Fetch all films from SWAPI and store in database"""
        films_data = await self.fetch_all_data("films")
        stored_count = 0
        
        for film_data in films_data:
            swapi_id = self._extract_id_from_url(film_data.get('url', ''))
            
            # Check if film already exists
            existing_film = await Film.filter(swapi_id=swapi_id).first()
            if existing_film:
                logger.info(f"Film {film_data.get('title')} already exists")
                continue
            
            # Parse release date
            release_date = None
            if film_data.get('release_date'):
                try:
                    release_date = datetime.strptime(film_data['release_date'], '%Y-%m-%d').date()
                except ValueError:
                    pass
            
            # Create film
            film = await Film.create(
                swapi_id=swapi_id,
                title=film_data.get('title', ''),
                episode_id=film_data.get('episode_id'),
                opening_crawl=film_data.get('opening_crawl'),
                director=film_data.get('director'),
                producer=film_data.get('producer'),
                release_date=release_date
            )
            
            stored_count += 1
            logger.info(f"Stored film: {film.title}")
        
        return stored_count
    
    async def fetch_and_store_starships(self) -> int:
        """Fetch all starships from SWAPI and store in database"""
        starships_data = await self.fetch_all_data("starships")
        stored_count = 0
        
        for ship_data in starships_data:
            swapi_id = self._extract_id_from_url(ship_data.get('url', ''))
            
            # Check if starship already exists
            existing_ship = await Starship.filter(swapi_id=swapi_id).first()
            if existing_ship:
                logger.info(f"Starship {ship_data.get('name')} already exists")
                continue
            
            # Create starship
            starship = await Starship.create(
                swapi_id=swapi_id,
                name=ship_data.get('name', ''),
                model=ship_data.get('model'),
                manufacturer=ship_data.get('manufacturer'),
                cost_in_credits=ship_data.get('cost_in_credits'),
                length=ship_data.get('length'),
                max_atmosphering_speed=ship_data.get('max_atmosphering_speed'),
                crew=ship_data.get('crew'),
                passengers=ship_data.get('passengers'),
                cargo_capacity=ship_data.get('cargo_capacity'),
                consumables=ship_data.get('consumables'),
                hyperdrive_rating=ship_data.get('hyperdrive_rating'),
                mglt=ship_data.get('MGLT'),
                starship_class=ship_data.get('starship_class')
            )
            
            stored_count += 1
            logger.info(f"Stored starship: {starship.name}")
        
        return stored_count
    
    async def create_relationships(self):
        """Create many-to-many relationships based on SWAPI data"""
        logger.info("Creating relationships between characters, films, and starships")
        
        # This would require fetching the full SWAPI data again to get relationships
        # For now, we'll implement a basic version that can be extended
        characters_data = await self.fetch_all_data("people")
        
        for char_data in characters_data:
            swapi_id = self._extract_id_from_url(char_data.get('url', ''))
            character = await Character.filter(swapi_id=swapi_id).first()
            
            if not character:
                continue
            
            # Add film relationships
            for film_url in char_data.get('films', []):
                film_swapi_id = self._extract_id_from_url(film_url)
                film = await Film.filter(swapi_id=film_swapi_id).first()
                if film:
                    await character.films.add(film)
            
            # Add starship relationships
            for starship_url in char_data.get('starships', []):
                starship_swapi_id = self._extract_id_from_url(starship_url)
                starship = await Starship.filter(swapi_id=starship_swapi_id).first()
                if starship:
                    await character.starships.add(starship)
        
        logger.info("Relationships created successfully")


# Convenience functions for easier usage
async def fetch_and_store_all_data() -> Dict[str, int]:
    """Fetch and store all data from SWAPI"""
    async with SWAPIService() as swapi:
        characters_count = await swapi.fetch_and_store_characters()
        films_count = await swapi.fetch_and_store_films()
        starships_count = await swapi.fetch_and_store_starships()
        await swapi.create_relationships()
        
        return {
            "characters": characters_count,
            "films": films_count,
            "starships": starships_count
        }