import pytest

from app import db
from app.models import Ingredient, Recipe
from app.services.recipe_search import search_recipes


@pytest.mark.parametrize('q, found', [
    ('CHIP', ['cookies']),            # title, any case
    ('crisp edges', ['cookies']),     # description
    ('walnut', ['cookies']),          # ingredient
    ('cream the', ['cookies']),       # instructions
    ('brown the', ['cookies']),       # notes, across a tag
    ('mac & cheese', ['cookies']),    # notes, stored as an entity
    ('marsala', ['cannoli']),         # section ingredient
    ('until golden', ['cannoli']),    # section instructions
    ('%', ['cannoli']),               # an ordinary character
    ('_', []),
    ('strong', []),                   # only an HTML tag
    ('nothing like this', []),
])
def test_search_text(recipes, q, found):
    assert [r.id for r in search_recipes(q=q)] == [recipes[name] for name in found]


def test_recipe_is_listed_once(recipes):
    cookies = db.session.get(Recipe, recipes['cookies'])
    cookies.ingredients.append(Ingredient(name='rice flour'))
    db.session.commit()
    assert len(search_recipes(q='flour')) == 1


def test_web_search_finds_ingredients(client, recipes):
    html = client.get('/search?q=ricotta').get_data(as_text=True)
    assert 'apple cannoli' in html
    assert 'Chocolate Chip Cookies' not in html


def test_web_search_htmx_and_empty(client, recipes):
    response = client.get('/search?q=ricotta', headers={'HX-Request': 'true'})
    assert 'apple cannoli' in response.get_data(as_text=True)
    assert '<html' not in response.get_data(as_text=True)
    assert 'apple cannoli' not in client.get('/search?q=').get_data(as_text=True)
