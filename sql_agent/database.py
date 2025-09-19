import sqlite3
import pandas as pd
import io
import json

class VideoDatabase:
    def __init__(self, db_path='videos.db'):
        self.db_path = db_path

    def setup_database(self, tsv_path):
        df = pd.read_csv(tsv_path, sep='\t')
        conn = sqlite3.connect(self.db_path)
        create_table_sql = """
        CREATE TABLE IF NOT EXISTS videos (
            camera_media_id TEXT PRIMARY KEY,
            event_timestamp_out TEXT,
            driver_name TEXT,
            vehicle_name TEXT,
            vehicle_year TEXT,
            short_summary TEXT,
            long_description TEXT,
            keywords TEXT,
            tags TEXT,
            objects TEXT,
            city TEXT,
            state TEXT,
            street TEXT,
            latitude REAL,
            longitude REAL,
            road_type TEXT,
            weather TEXT,
            visibility TEXT,
            road_surface TEXT,
            terrain TEXT,
            road_signs_raw TEXT,
            road_markings_raw TEXT,
            collision_type TEXT,
            objects_hit TEXT,
            vehicles_seen_with_color_raw TEXT,
            extra_details TEXT,
            confidence REAL,
            embedding_text TEXT,
            time_of_day TEXT
        )
        """
        conn.execute(create_table_sql)
        conn.commit()
        # Insert data logic here (to be added)
        conn.close()

    def get_schema_and_field_values(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.execute("SELECT * FROM videos LIMIT 1")
        columns = [description[0] for description in cursor.description]
        field_values = {}
        key_fields = ['weather', 'collision_type', 'road_type', 'visibility', 'time_of_day']
        for field in key_fields:
            cursor = conn.execute(f"SELECT DISTINCT {field} FROM videos WHERE {field} IS NOT NULL AND {field} != 'unknown' LIMIT 10")
            values = [row[0] for row in cursor.fetchall()]
            field_values[field] = values
        conn.close()
        return columns, field_values

    def get_all_table_schemas(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        schemas = {}
        for table in tables:
            cursor = conn.execute(f"PRAGMA table_info({table})")
            columns = [row[1] for row in cursor.fetchall()]
            schemas[table] = columns
        conn.close()
        return schemas

    def get_all_field_values(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        field_values = {}
        for table in tables:
            cursor = conn.execute(f"PRAGMA table_info({table})")
            columns = [row[1] for row in cursor.fetchall()]
            table_field_values = {}
            for col in columns:
                try:
                    cur = conn.execute(f"SELECT DISTINCT {col} FROM {table} WHERE {col} IS NOT NULL AND {col} != 'unknown' LIMIT 10")
                    values = [row[0] for row in cur.fetchall()]
                    table_field_values[col] = values
                except Exception:
                    table_field_values[col] = []
            field_values[table] = table_field_values
        conn.close()
        return field_values
