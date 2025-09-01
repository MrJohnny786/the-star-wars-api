from datetime import datetime
from tortoise.models import Model
from tortoise import fields


class Character(Model):
    id = fields.IntField(pk=True)
    swapi_id = fields.IntField(unique=True, null=True)
    name = fields.CharField(max_length=100)
    height = fields.CharField(max_length=20, null=True)
    mass = fields.CharField(max_length=20, null=True)
    hair_color = fields.CharField(max_length=50, null=True)
    skin_color = fields.CharField(max_length=50, null=True)
    eye_color = fields.CharField(max_length=50, null=True)
    birth_year = fields.CharField(max_length=20, null=True)
    gender = fields.CharField(max_length=20, null=True)
    homeworld = fields.CharField(max_length=200, null=True)
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)
    
    # Many-to-many relationships
    films = fields.ManyToManyField("models.Film", related_name="characters", through="character_films")
    starships = fields.ManyToManyField("models.Starship", related_name="pilots", through="character_starships")
    
    class Meta:
        table = "characters"
    
    def __str__(self):
        return self.name


class Film(Model):
    id = fields.IntField(pk=True)
    swapi_id = fields.IntField(unique=True, null=True)
    title = fields.CharField(max_length=100)
    episode_id = fields.IntField(null=True)
    opening_crawl = fields.TextField(null=True)
    director = fields.CharField(max_length=100, null=True)
    producer = fields.CharField(max_length=200, null=True)
    release_date = fields.DateField(null=True)
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)
    
    # Many-to-many relationships are defined in Character and Starship models
    
    class Meta:
        table = "films"
    
    def __str__(self):
        return self.title


class Starship(Model):
    id = fields.IntField(pk=True)
    swapi_id = fields.IntField(unique=True, null=True)
    name = fields.CharField(max_length=100)
    model = fields.CharField(max_length=100, null=True)
    manufacturer = fields.CharField(max_length=200, null=True)
    cost_in_credits = fields.CharField(max_length=50, null=True)
    length = fields.CharField(max_length=50, null=True)
    max_atmosphering_speed = fields.CharField(max_length=50, null=True)
    crew = fields.CharField(max_length=50, null=True)
    passengers = fields.CharField(max_length=50, null=True)
    cargo_capacity = fields.CharField(max_length=50, null=True)
    consumables = fields.CharField(max_length=50, null=True)
    hyperdrive_rating = fields.CharField(max_length=20, null=True)
    mglt = fields.CharField(max_length=20, null=True)
    starship_class = fields.CharField(max_length=100, null=True)
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)
    
    # Many-to-many relationships
    films = fields.ManyToManyField("models.Film", related_name="starships", through="starship_films")
    
    class Meta:
        table = "starships"
    
    def __str__(self):
        return self.name