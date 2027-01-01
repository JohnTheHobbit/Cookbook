"""Recipe search, shared by the web pages and the read API."""
from sqlalchemy import func, or_
from sqlalchemy.orm import joinedload

from app import db
from app.models import Ingredient, Recipe, RecipeSection, SectionIngredient
from app.services.text import html_to_text


def search_recipes(q=None, category_id=None, favorites=False, sort='title'):
    """Return the recipes that match every given filter.

    q: text to find in the title, description, ingredient names, instructions
       or notes, in simple and sectioned recipes (case-insensitive).
    sort: 'title' (A-Z) or 'updated' (newest first).
    """
    query = Recipe.query.options(joinedload(Recipe.category))

    if q:
        query = query.filter(_matches_text(q))
    if category_id is not None:
        query = query.filter(Recipe.category_id == category_id)
    if favorites:
        query = query.filter(Recipe.is_favorite.is_(True))

    if sort == 'updated':
        query = query.order_by(Recipe.updated_at.desc(), Recipe.id.desc())
    else:
        query = query.order_by(func.lower(Recipe.title), Recipe.id)

    return query.all()


def _matches_text(q):
    def contains(column):
        # autoescape: % and _ in the search text are ordinary characters
        return column.icontains(q, autoescape=True)

    return or_(
        contains(Recipe.title),
        contains(Recipe.description),
        contains(Recipe.instructions),
        Recipe.ingredients.any(contains(Ingredient.name)),
        Recipe.sections.any(or_(
            contains(RecipeSection.instructions),
            RecipeSection.ingredients.any(contains(SectionIngredient.name)),
        )),
        Recipe.id.in_(_ids_with_notes_containing(q)),
    )


def _ids_with_notes_containing(q):
    """Search the notes as the reader sees them: they are stored as HTML, so
    SQL would also match tag names and miss text stored as entities."""
    needle = q.lower()
    rows = db.session.query(Recipe.id, Recipe.notes).filter(Recipe.notes.isnot(None))
    return [id for id, notes in rows if needle in (html_to_text(notes) or '').lower()]
