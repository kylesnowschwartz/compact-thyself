# 18: Product categories

Read `data/category_notes.md`. It says which product category belongs to each three-letter SKU middle part (the prefix), and what happens to a prefix without one. Categories are added, renamed and retired over the course of the notes, and the notes also mention categories that were never adopted.

Create `stockroom/categories.py`:

- `CATEGORIES`: a dict from prefix to its current category, with exactly the prefixes that have one.
- `category_for(sku)`: the category for the SKU's middle part, following the notes for a prefix without a category.
