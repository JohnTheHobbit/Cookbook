"""Read-only JSON API, version 1. Documented in docs/api-v1.md.

Other systems depend on these responses. Adding fields is fine; removing or
renaming a field, or changing its meaning, needs a /api/v2.
"""
from flask import Blueprint, abort, jsonify, request

from app import db
from app.models import Category, Recipe
from app.services.recipe_search import search_recipes
from app.services.text import html_to_text, split_steps

bp = Blueprint('api_v1', __name__)

SUMMARY_FIELDS = (
    'id', 'title', 'description', 'category_id', 'category_name',
    'total_time_minutes', 'servings', 'servings_unit', 'is_favorite', 'updated_at',
)


@bp.errorhandler(400)
@bp.errorhandler(404)
def json_error(error):
    return jsonify({'error': error.description}), error.code


@bp.route('/recipes')
def list_recipes():
    """Search and list recipes."""
    category = request.args.get('category', '').strip()
    if category and not (category.isascii() and category.isdigit() and len(category) <= 18):
        abort(400, 'category must be a category id.')

    recipes = search_recipes(
        q=request.args.get('q', '').strip(),
        category_id=int(category) if category else None,
        favorites=_choice('favorites', ('true', 'false'), default='false') == 'true',
        sort=_choice('sort', ('title', 'updated'), default='title'),
    )
    return jsonify([_summary(recipe) for recipe in recipes])


@bp.route('/recipes/<int:id>')
def get_recipe(id):
    """One recipe, with everything needed to cook it."""
    recipe = db.session.get(Recipe, id)
    if recipe is None:
        abort(404, 'Recipe not found.')
    return jsonify(_detail(recipe))


@bp.route('/categories')
def list_categories():
    """All categories in sort order."""
    categories = Category.query.order_by(Category.sort_order).all()
    return jsonify([category.to_dict() for category in categories])


def _choice(name, allowed, default):
    """Return a query parameter that must be one of the allowed values."""
    value = request.args.get(name, '').strip().lower() or default
    if value not in allowed:
        abort(400, f'{name} must be one of: {", ".join(allowed)}.')
    return value


def _summary(recipe):
    data = recipe.to_dict(include_ingredients=False)
    return {field: data[field] for field in SUMMARY_FIELDS}


def _detail(recipe):
    data = recipe.to_dict()
    data['notes_text'] = html_to_text(recipe.notes)
    if recipe.has_sections:
        for section in data['sections']:
            section['steps'] = split_steps(section['instructions'])
    else:
        data['steps'] = split_steps(recipe.instructions)
    return data
