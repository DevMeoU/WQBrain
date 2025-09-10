import sqlite3

# Connect to the database
conn = sqlite3.connect('data/results/alpha_results.db')
cursor = conn.cursor()

# Get the count of records
cursor.execute('SELECT COUNT(*) FROM alpha_results')
count = cursor.fetchone()[0]
print(f'Total records in database: {count}')

# Get column names
cursor.execute('PRAGMA table_info(alpha_results)')
columns = cursor.fetchall()
print(f"\nTable columns ({len(columns)}):")
for col in columns:
    print(f"  {col[1]} ({col[2]})")

# Get sample data
print("\nSample records:")
cursor.execute('SELECT date_created, date_submitted, date_modified FROM alpha_results LIMIT 5')
sample_data = cursor.fetchall()
for row in sample_data:
    print(f"  Created: {row[0]}, Submitted: {row[1]}, Modified: {row[2]}")

# Get the range of dates
cursor.execute('SELECT MIN(date_created), MAX(date_created) FROM alpha_results')
min_date, max_date = cursor.fetchone()
print(f"\nDate range:")
print(f"  Earliest creation date: {min_date}")
print(f"  Latest creation date: {max_date}")

conn.close()