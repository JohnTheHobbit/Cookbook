import pytest

from app.models import Ingredient, SectionIngredient
from app.services.text import html_to_text, split_steps


@pytest.mark.parametrize('text, steps', [
    (None, []),
    ('', []),
    ('One.\r\n\r\n  Two. \n', ['One.', 'Two.']),
])
def test_split_steps(text, steps):
    assert split_steps(text) == steps


@pytest.mark.parametrize('html, text', [
    (None, None),
    ('', None),
    ('<p><br></p>', None),
    ('Plain text', 'Plain text'),
    ('<p>One <strong>bold</strong> word</p><p>Two</p>', 'One bold word\nTwo'),
    ('<ul><li>A</li><li>B</li></ul>', 'A\nB'),
    ('One<br>Two', 'One\nTwo'),
    ('Mac &amp; cheese&nbsp;now', 'Mac & cheese now'),
    ('Bake < 5 min', 'Bake < 5 min'),
    ('Hi<script>alert(1)</script>', 'Hi'),
])
def test_html_to_text(html, text):
    assert html_to_text(html) == text


@pytest.mark.parametrize('model', [Ingredient, SectionIngredient])
def test_formatted_ingredient(model):
    full = model(name='flour', quantity=1.5, unit='cups', preparation='sifted', is_optional=True)
    assert full.formatted == '1 1/2 cups flour, sifted (optional)'
    assert model(name='salt').formatted == 'salt'
