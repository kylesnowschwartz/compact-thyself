# 18: Product categories

Read `data/categories.csv`. It maps the three-letter middle part of a SKU (the prefix) to a product category. Its comment lines (starting with `#`) explain how to read it and appear throughout the file.

Create `stockroom/categories.py`:

- `load_categories(path="data/categories.csv")`: return a dict from prefix to category for every prefix that has an active category, following every rule in the file.
- `category_for(sku, categories=None)`: the category for the SKU's three-letter middle part, or `"general"` if there is none. When `categories` is `None`, load the file.
