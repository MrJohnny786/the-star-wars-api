# Star Wars API

A FastAPI application template with Docker, Celery, PostgreSQL, and Redis integration.
I didnt use venv because its already running in a container just for its own purpose.

In order to run this you need to have Docker installed in your computer.
Create the .env.dev file.I wont put it on .gitignore since its for testing purposes.
You need to build the image first and then run the docker compose file:
    

    1. docker build -t star-wars:local -f ./compose/local/fastapi/Dockerfile .

    2. docker-compose -f docker-compose.dev.yml up


Then go to localhost:8004 for the swagger.
To access the database use: 

    docker-compose -f docker-compose.dev.yml exec web-db psql -U postgres


## Technologies Used

* Python 3.10.4
* FastAPI
* Docker
* Tortoise ORM
* Celery (background tasks)
* Redis (caching and task queue)
* PostgreSQL (database)
* Migrations with aerich

## Environmental Variables

| **Variable**           | **Description**  | **EXAMPLE**                                      |
|------------------------|------------------|--------------------------------------------------|
| ENVIRONMENT            | Environment mode | dev / prod                                       |
| DATABASE_URL           | Database URL     | postgres://postgres:postgres@web-db:5432/star_wars_db |
| REDIS_URL              | Redis URL        | redis://web-broker:6379/0                       |
| CELERY_BROKER_URL      | Celery broker    | redis://web-broker:6379/0                       |
| CELERY_RESULT_BACKEND  | Celery results   | redis://web-broker:6379/0                       |

## Development

### Build development image
    docker build -t star-wars:local -f ./compose/local/fastapi/Dockerfile .

### Set up development environment
```commandline
docker-compose -f docker-compose.dev.yml up -d
```

## Testing
```commandline
docker-compose -f docker-compose.dev.yml exec web python -m pytest

docker-compose -f docker-compose.dev.yml exec web python -m pytest tests/test_swapi_service.py  

docker-compose -f docker-compose.dev.yml exec web python -m pytest tests/test_swapi_service.py::TestRelationshipCreation::test_create_relationships      

docker-compose -f docker-compose.dev.yml exec web python -m pytest tests/test_swapi_service.py::TestRelationshipCreation 

docker-compose -f docker-compose.dev.yml exec web python -m pytest tests/test_swapi_service.py              
```

## Tests coverage via 

    docker-compose -f docker-compose.dev.yml exec web python -m pytest --cov=app tests/

After running the command , you can also run  

    start htmlcov\index.html  (for windows)

to see the results

### Destroy development environment
```commandline
docker-compose -f docker-compose.dev.yml down -v --remove-orphans --rmi all
```

### Migrations (For production)

Init:
```commandline
docker-compose -f docker-compose.dev.yml exec web aerich init -t app.db.TORTOISE_ORM
```

Initial migration:
```commandline
docker-compose -f docker-compose.dev.yml exec web aerich init-db
```

Create new migration:
```commandline
docker-compose -f docker-compose.dev.yml exec web aerich migrate
```

Upgrade:
```commandline
docker-compose -f docker-compose.dev.yml exec web aerich upgrade
```

### Access Database
```commandline
docker-compose -f docker-compose.dev.yml exec web-db psql -U postgres
```




## Production

### Build Production Image
```commandline
docker build -t star-wars:prod -f ./compose/production/fastapi/Dockerfile .
```

### Run Production
```commandline
docker-compose -f docker-compose.test-prod.yml up -d
```