# Home Cookbook read API, version 1

A read-only JSON API for finding recipes and cooking from them. Home Cookbook owns this
interface; other systems should use only what is described here.

- **Base URL in the cluster:** `http://cookbook.cookbook.svc:5000/api/v1`
- **Methods:** `GET` only. Recipes are added, edited and deleted in Cookbook's own pages.
- **Authentication and CORS:** none. Call it from a backend, not from a browser.

## `GET /recipes`

Search and list recipes. Filters combine: a recipe must match all of them.

| Query | Meaning |
|---|---|
| `q` | Text to find in the title, description, ingredient names, instructions and notes, including those in sections. Case-insensitive for unaccented letters. |
| `category` | A category id. An id that doesn't exist gives an empty list. |
| `favorites` | `true` for favorites only. `false` is the default. |
| `sort` | `title` (A-Z, the default) or `updated` (newest first). |

All are optional, and an empty value is the same as leaving it out. Returns `200` with an
array, empty if nothing matches:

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

## `GET /recipes/<id>`

One recipe, with everything needed to cook it.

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
  "instructions": "Heat the oven to 375°F.\nCream the butter and sugars.",
  "steps": ["Heat the oven to 375°F.", "Cream the butter and sugars."],
  "ingredients": [
    {
      "id": 1,
      "recipe_id": 4,
      "name": "flour",
      "quantity": 1.5,
      "unit": "cups",
      "unit_type": "us",
      "preparation": "sifted",
      "is_optional": false,
      "sort_order": 0,
      "formatted": "1 1/2 cups flour, sifted"
    }
  ],
  "notes": "<p><strong>Brown</strong> the butter first.</p>",
  "notes_text": "Brown the butter first.",
  "source": null,
  "created_at": "2026-11-20T09:00:00",
  "updated_at": "2026-12-01T18:22:10"
}
```

| Field | Meaning |
|---|---|
| `steps` | The instructions, one string per step, without blank lines. |
| `formatted` | The whole ingredient as text. An optional ingredient ends with `(optional)`. |
| `name` | The ingredient alone, for example for a shopping list. |
| `notes` | The notes as HTML. |
| `notes_text` | The notes as plain text, one line per paragraph or list item. |

### Recipes with sections

When `has_sections` is `true`, there is no `steps` or `ingredients` on the recipe, and
`instructions` is `null`. Each section has its own, in order:

```json
{
  "has_sections": true,
  "instructions": null,
  "sections": [
    {
      "id": 7,
      "recipe_id": 5,
      "name": "Shell",
      "sort_order": 0,
      "instructions": "Roll thin.\nFry until golden.",
      "steps": ["Roll thin.", "Fry until golden."],
      "ingredients": []
    }
  ]
}
```

Ingredients in a section have the same fields as above, with `section_id` in place of
`recipe_id`.

## `GET /categories`

All categories, in sort order:

```json
[
  { "id": 3, "name": "Desserts", "description": "Sweets, cakes, and treats", "sort_order": 6, "recipe_count": 12 }
]
```

## Values

- **Missing values:** `description`, `category_id`, `category_name`, the prep, cook and rest
  times, `servings`, `servings_unit`, `notes`, `notes_text`, `source`, and an ingredient's
  `quantity`, `unit` and `preparation` can be `null`. Some text fields can also be an empty
  string. Booleans are always `true` or `false`.
- **`total_time_minutes`:** prep plus cook time, `0` if neither is set. Rest time is **not**
  included; use `rest_time_minutes`.
- **Times and dates:** `created_at` and `updated_at` are UTC, in ISO 8601 without an offset.
  They may include fractions of a second.
- **`updated_at`:** changes when a recipe's own details change, including its favorite mark.
  Editing only its ingredients or the text of a section doesn't change it, so don't use it
  to decide whether a saved copy is current.

## Errors

| Status | When | Body |
|---|---|---|
| `400` | `category`, `favorites` or `sort` has an invalid value | `{"error": "sort must be one of: title, updated."}` |
| `404` | No recipe has this id | `{"error": "Recipe not found."}` |

The wording of `error` is for people and can change; use the status code. Other errors,
such as an unknown path, don't have a JSON body.

## Versioning

`/api/v1` is stable. New fields can be added at any time, so ignore fields you don't know.
Removing or renaming a field, or changing its meaning, would be a `/api/v2`.
