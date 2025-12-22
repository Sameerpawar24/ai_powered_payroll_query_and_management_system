import sqlite3
import pandas as pd

db_path = r"C:\Users\Nimap\AI_Powered_Payroll_Query_and_Management_System\vectorstore\faiss_index\chroma.sqlite3"

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Check first few rows in segment_metadata
cursor.execute("SELECT * FROM segment_metadata LIMIT 10;")
rows = cursor.fetchall()

# Get column names dynamically
columns = [description[0] for description in cursor.description]

# Convert to DataFrame
df = pd.DataFrame(rows, columns=columns)
print(df.head())

conn.close()
