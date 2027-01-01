from datetime import datetime

import pytest

from app import create_app, db
from app.models import Category, Ingredient, Recipe, RecipeSection, SectionIngredient


@pytest.fixture
def app():
    app = create_app('testing')
    with app.app_context():
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def recipes(app):
    """One simple and one sectioned recipe; returns their ids by name."""
    desserts = Category.query.filter_by(name='Desserts').one()

    cookies = Recipe(
        title='Chocolate Chip Cookies',
        description='Crisp edges, soft middles.',
        category=desserts,
        prep_time_minutes=15, cook_time_minutes=12, rest_time_minutes=30,
        servings=24, servings_unit='cookies',
        instructions='Heat the oven to 375°F.\r\n\r\n  Cream the butter. \r\n',
        notes='<p><strong>Brown</strong> the butter first.</p><p>Mac &amp; cheese next.</p>',
        is_favorite=True,
        updated_at=datetime(2026, 12, 1, 18, 22, 10),
        ingredients=[
            Ingredient(name='flour', quantity=1.5, unit='cups', preparation='sifted', sort_order=0),
            Ingredient(name='walnuts', is_optional=True, sort_order=1),
        ],
    )
    cannoli = Recipe(
        title='apple cannoli',
        has_sections=True,
        updated_at=datetime(2026, 12, 5),
        sections=[
            RecipeSection(
                name='Shell', instructions='Roll thin.\nFry until golden.', sort_order=0,
                ingredients=[SectionIngredient(name='marsala', quantity=0.5, unit='cup')],
            ),
            RecipeSection(
                name='Filling', instructions='Whip 100% of it.', sort_order=1,
                ingredients=[SectionIngredient(name='ricotta', quantity=2, unit='cups')],
            ),
        ],
    )
    db.session.add_all([cookies, cannoli])
    db.session.commit()
    return {'cookies': cookies.id, 'cannoli': cannoli.id, 'desserts': desserts.id}
