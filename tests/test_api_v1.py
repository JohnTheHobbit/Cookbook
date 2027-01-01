"""The /api/v1 contract. If a change breaks these, it needs a /api/v2."""
import pytest

from app import db
from app.models import Recipe


def titles(client, query=''):
    response = client.get(f'/api/v1/recipes{query}')
    assert response.status_code == 200
    return [recipe['title'] for recipe in response.json]


COOKIES, CANNOLI = 'Chocolate Chip Cookies', 'apple cannoli'


def test_list_fields(client, recipes):
    assert client.get('/api/v1/recipes?q=chip').json == [{
        'id': recipes['cookies'],
        'title': COOKIES,
        'description': 'Crisp edges, soft middles.',
        'category_id': recipes['desserts'],
        'category_name': 'Desserts',
        'total_time_minutes': 27,
        'servings': 24,
        'servings_unit': 'cookies',
        'is_favorite': True,
        'updated_at': '2026-12-01T18:22:10',
    }]


def test_list_empty(client):
    assert titles(client) == []


def test_list_filters_and_sort(client, recipes):
    desserts = recipes['desserts']
    assert titles(client) == [CANNOLI, COOKIES]  # A-Z whatever the case
    assert titles(client, '?sort=title') == [CANNOLI, COOKIES]
    db.session.get(Recipe, recipes['cannoli']).title = 'Zeppole'
    db.session.commit()
    assert titles(client) == [COOKIES, 'Zeppole']
    assert titles(client, '?sort=updated') == ['Zeppole', COOKIES]
    assert titles(client, '?favorites=true') == [COOKIES]
    assert titles(client, '?favorites=false') == [COOKIES, 'Zeppole']
    assert titles(client, f'?category={desserts}') == [COOKIES]
    assert titles(client, '?category=9999') == []
    assert titles(client, f'?q=flour&category={desserts}&favorites=true') == [COOKIES]
    assert titles(client, '?q=ricotta&favorites=true') == []
    assert titles(client, '?q=&category=&favorites=&sort=') == [COOKIES, 'Zeppole']


@pytest.mark.parametrize('query', [
    'category=abc', 'category=-1', 'category=' + '9' * 30, 'favorites=maybe', 'sort=created',
])
def test_list_rejects_invalid_parameters(client, query):
    response = client.get(f'/api/v1/recipes?{query}')
    assert response.status_code == 400
    assert query.split('=')[0] in response.json['error']


def test_simple_recipe(client, recipes):
    data = client.get(f"/api/v1/recipes/{recipes['cookies']}").json
    expected = {
        'id': recipes['cookies'],
        'title': COOKIES,
        'description': 'Crisp edges, soft middles.',
        'category_id': recipes['desserts'],
        'category_name': 'Desserts',
        'prep_time_minutes': 15,
        'cook_time_minutes': 12,
        'rest_time_minutes': 30,
        'total_time_minutes': 27,
        'servings': 24,
        'servings_unit': 'cookies',
        'is_favorite': True,
        'has_sections': False,
        'steps': ['Heat the oven to 375°F.', 'Cream the butter.'],
        'notes': '<p><strong>Brown</strong> the butter first.</p><p>Mac &amp; cheese next.</p>',
        'notes_text': 'Brown the butter first.\nMac & cheese next.',
        'source': None,
        'updated_at': '2026-12-01T18:22:10',
    }
    assert {key: data[key] for key in expected} == expected
    assert 'sections' not in data
    assert [(i['name'], i['formatted'], i['is_optional']) for i in data['ingredients']] == [
        ('flour', '1 1/2 cups flour, sifted', False),
        ('walnuts', 'walnuts (optional)', True),
    ]
    assert all('id' in i for i in data['ingredients'])


def test_sectioned_recipe(client, recipes):
    data = client.get(f"/api/v1/recipes/{recipes['cannoli']}").json
    assert data['has_sections'] is True
    assert data['is_favorite'] is False
    assert data['notes_text'] is None
    assert 'steps' not in data
    assert 'ingredients' not in data
    assert [(s['name'], s['steps']) for s in data['sections']] == [
        ('Shell', ['Roll thin.', 'Fry until golden.']),
        ('Filling', ['Whip 100% of it.']),
    ]
    assert all('id' in s for s in data['sections'])
    ingredient = data['sections'][0]['ingredients'][0]
    assert ingredient['formatted'] == '1/2 cup marsala'
    assert ingredient['name'] == 'marsala'
    assert ingredient['is_optional'] is False


def test_booleans_are_never_null(client, recipes):
    db.session.execute(db.text('UPDATE recipes SET is_favorite = NULL, has_sections = NULL'))
    db.session.commit()
    data = client.get(f"/api/v1/recipes/{recipes['cookies']}").json
    assert data['is_favorite'] is False
    assert data['has_sections'] is False


def test_missing_recipe(client):
    response = client.get('/api/v1/recipes/9999')
    assert response.status_code == 404
    assert response.json == {'error': 'Recipe not found.'}


def test_categories(client, recipes):
    data = client.get('/api/v1/categories').json
    assert data == client.get('/categories/api').json
    assert [c['sort_order'] for c in data] == sorted(c['sort_order'] for c in data)
    desserts = next(c for c in data if c['id'] == recipes['desserts'])
    assert desserts['name'] == 'Desserts'
    assert desserts['recipe_count'] == 1


@pytest.mark.parametrize('path', ['recipes', 'recipes/1', 'categories'])
@pytest.mark.parametrize('method', ['post', 'put', 'patch', 'delete'])
def test_read_only(client, method, path):
    assert getattr(client, method)(f'/api/v1/{path}').status_code == 405
