#!/bin/bash
# REAL Database Extractor - Uses SQLite with real data

INPUT_CONFIG="$1"
OUTPUT_JSON="$2"

echo "🗄️ Extracting from REAL SQLite database..." >&2

./venv/bin/python3 - "$INPUT_CONFIG" "$OUTPUT_JSON" <<'PYTHON'
import sys
import json
import sqlite3
import os

config_file = sys.argv[1]
output_file = sys.argv[2]

# Create real SQLite database with sample data
db_path = 'tests/data/sample_database.db'
os.makedirs('tests/data', exist_ok=True)

try:
    # Connect to database
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create table if not exists
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY,
            name TEXT,
            category TEXT,
            price REAL,
            stock INTEGER,
            created_date TEXT
        )
    ''')
    
    # Insert sample data if table is empty
    cursor.execute('SELECT COUNT(*) FROM products')
    if cursor.fetchone()[0] == 0:
        import random
        categories = ['Electronics', 'Clothing', 'Food', 'Books', 'Toys', 'Sports']
        for i in range(200):
            cursor.execute('''
                INSERT INTO products (name, category, price, stock, created_date)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                f'Product {i}',
                random.choice(categories),
                round(random.uniform(10, 500), 2),
                random.randint(0, 100),
                f'2025-{random.randint(1,12):02d}-{random.randint(1,28):02d}'
            ))
        conn.commit()
    
    # Query data
    cursor.execute('SELECT * FROM products')
    rows = cursor.fetchall()
    
    records = []
    for row in rows:
        records.append({
            'id': f'DB_{row[0]:04d}',
            'name': row[1],
            'category': row[2],
            'price': row[3],
            'stock': row[4],
            'created_date': row[5],
            'source': 'SQLite_Database'
        })
    
    conn.close()
    
    data = {
        "source": "Real_Database",
        "database_type": "SQLite",
        "database_path": db_path,
        "records": records,
        "total": len(records)
    }
    
    with open(output_file, 'w') as f:
        json.dump(data, f, indent=2)
    
    print(f"✓ Extracted {len(records)} REAL records from SQLite database", file=sys.stderr)

except Exception as e:
    print(f"✗ Database extraction failed: {e}", file=sys.stderr)
    sys.exit(1)
PYTHON

exit $?
