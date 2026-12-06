from pprint import pprint

from sqlalchemy import inspect

from ekho.database.session import engine

inspector = inspect(engine)

print("\n--- Tables ---")
pprint(inspector.get_table_names())

print("\n--- Columns ---")
pprint(inspector.get_columns("word"))

print("\n--- Foreign keys ---")
pprint(inspector.get_foreign_keys("word"))

print("\n--- Unique constraints ---")
pprint(inspector.get_unique_constraints("word"))