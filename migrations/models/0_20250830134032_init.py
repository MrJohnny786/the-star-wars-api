from tortoise import BaseDBAsyncClient


async def upgrade(db: BaseDBAsyncClient) -> str:
    return """
        CREATE TABLE IF NOT EXISTS "aerich" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "version" VARCHAR(255) NOT NULL,
    "app" VARCHAR(100) NOT NULL,
    "content" JSONB NOT NULL
);
CREATE TABLE IF NOT EXISTS "characters" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "swapi_id" INT  UNIQUE,
    "name" VARCHAR(100) NOT NULL,
    "height" VARCHAR(20),
    "mass" VARCHAR(20),
    "hair_color" VARCHAR(50),
    "skin_color" VARCHAR(50),
    "eye_color" VARCHAR(50),
    "birth_year" VARCHAR(20),
    "gender" VARCHAR(20),
    "homeworld" VARCHAR(200),
    "created_at" TIMESTAMPTZ NOT NULL  DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMPTZ NOT NULL  DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS "films" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "swapi_id" INT  UNIQUE,
    "title" VARCHAR(100) NOT NULL,
    "episode_id" INT,
    "opening_crawl" TEXT,
    "director" VARCHAR(100),
    "producer" VARCHAR(200),
    "release_date" DATE,
    "created_at" TIMESTAMPTZ NOT NULL  DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMPTZ NOT NULL  DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS "starships" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "swapi_id" INT  UNIQUE,
    "name" VARCHAR(100) NOT NULL,
    "model" VARCHAR(100),
    "manufacturer" VARCHAR(200),
    "cost_in_credits" VARCHAR(50),
    "length" VARCHAR(50),
    "max_atmosphering_speed" VARCHAR(50),
    "crew" VARCHAR(50),
    "passengers" VARCHAR(50),
    "cargo_capacity" VARCHAR(50),
    "consumables" VARCHAR(50),
    "hyperdrive_rating" VARCHAR(20),
    "mglt" VARCHAR(20),
    "starship_class" VARCHAR(100),
    "created_at" TIMESTAMPTZ NOT NULL  DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMPTZ NOT NULL  DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS "character_films" (
    "characters_id" INT NOT NULL REFERENCES "characters" ("id") ON DELETE CASCADE,
    "film_id" INT NOT NULL REFERENCES "films" ("id") ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS "character_starships" (
    "characters_id" INT NOT NULL REFERENCES "characters" ("id") ON DELETE CASCADE,
    "starship_id" INT NOT NULL REFERENCES "starships" ("id") ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS "starship_films" (
    "starships_id" INT NOT NULL REFERENCES "starships" ("id") ON DELETE CASCADE,
    "film_id" INT NOT NULL REFERENCES "films" ("id") ON DELETE CASCADE
);"""


async def downgrade(db: BaseDBAsyncClient) -> str:
    return """
        """
