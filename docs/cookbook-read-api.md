# Interface request: a read-only recipe API for Home Cookbook

**From:** home-console (the kitchen panel)
**To:** Home Cookbook (`JohnTheHobbit/Cookbook`, cookbook.boydclan.org)
**Status:** implemented in version 1.22. The published interface is [api-v1.md](api-v1.md).

## What we need

A small, versioned, **read-only** JSON API, so the kitchen panel can let anyone find a
recipe and cook from it.

### `GET /api/v1/recipes`

Search and list recipes.

| Query | Meaning |
|---|---|
| `q` | Text to search for, in the title, description, ingredient names, instructions and notes (case-insensitive). Optional. |
| `category` | A category id. Optional. |
| `favorites` | `true` for favorites only. Optional. |
| `sort` | `title` (A-Z) or `updated` (newest first). Default `title`. |

Returns `200` with a JSON array, possibly empty:

```json
[
  {
    "id": 4,
    "title": "Chocolate Chip Cookies",
    "description": "Crisp edges, soft middles.",
    "category_id": 3,
    "category_name": "Desserts",
    "total_time_minutes": 27,
    "servings": 24,
    "servings_unit": "cookies",
    "is_favorite": true,
    "updated_at": "2026-12-01T18:22:10"
  }
]
```

### `GET /api/v1/recipes/<id>`

One recipe, everything needed to cook it. Returns `404` if there's no such recipe.
This is today's `Recipe.to_dict()` with three additions:
- `steps`: the instructions already split into a list of strings, one per step, without
  blank lines (the same split the recipe page does with `instructions.split('\n')`).
- In a recipe with sections, each section also gets its own `steps`.
- `notes_text`: the notes as plain text (the stored notes are HTML). Keep `notes` as is.

Ingredients keep `formatted` ("1 1/2 cups flour, sifted"), `name` (the name alone,
used for the shopping list) and `is_optional`.

```json
{
  "id": 4,
  "title": "Chocolate Chip Cookies",
  "description": "Crisp edges, soft middles.",
  "category_id": 3,
  "category_name": "Desserts",
  "prep_time_minutes": 15,
  "cook_time_minutes": 12,
  "rest_time_minutes": 30,
  "total_time_minutes": 27,
  "servings": 24,
  "servings_unit": "cookies",
  "is_favorite": true,
  "has_sections": false,
  "steps": ["Heat the oven to 375°F.", "Cream the butter and sugars, about 3 minutes."],
  "ingredients": [
    { "id": 1, "name": "flour", "formatted": "2 1/4 cups all-purpose flour", "is_optional": false }
  ],
  "notes_text": "Brown the butter first for a nuttier cookie.",
  "source": null,
  "updated_at": "2026-12-01T18:22:10"
}
```

A recipe with sections has `"has_sections": true` and, instead of `steps` and
`ingredients`, `"sections": [{ "id", "name", "steps": [...], "ingredients": [...] }]`.

### `GET /api/v1/categories`

The same data as today's `/categories/api`: `[{ "id", "name", ... }]` in sort order.

## Why

The kitchen panel (home-console) shows recipes in its own design, read-only, with large
steps for cooking, timers started from times in a step, and ingredients added to the
shopping list. Without an API it would have to scrape Cookbook's HTML pages, which would
break whenever a template changes.

## What we don't need

- **No writes.** Adding, editing and deleting stay in Cookbook's own pages.
- **No authentication or CORS.** home-console calls the API from its backend inside the
  cluster (`http://cookbook.cookbook.svc:5000`); browsers never call it directly.
- No images (Cookbook has none today). If photos are added later, an `image_url` field
  would be welcome.

## Versioning

Please keep `/api/v1/` stable once released. Additions (new fields) are fine. Removing
or renaming fields, or changing their meaning, would be a `/api/v2/`.

## How home-console uses it

The backend fetches only these three GET endpoints, with an 8 second timeout. If
`/api/v1/recipes` answers `404`, the kitchen panel shows "Recipes are coming soon", so
home-console can ship before this API does. See `docs/protocol.md`, Recipes.
