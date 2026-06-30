import sqlite3
import csv
import os
from datetime import datetime

class DataLogger:
    """
    Clase encargada de registrar los resultados de las simulaciones en una base de datos SQLite.
    También permite exportar los registros a un archivo CSV para análisis externos (Data Science).
    """
    def __init__(self, db_path="runs.db"):
        self.db_path = db_path
        self._init_db()
        
    def _init_db(self):
        """Crea la tabla si no existe."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sim_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                gem_name TEXT,
                ideal_temp REAL,
                ideal_pressure REAL,
                final_defects INTEGER,
                final_quality REAL
            )
        ''')
        conn.commit()
        conn.close()
        
    def log_run(self, gem_name, ideal_temp, ideal_pressure, defects, quality):
        """Registra una simulación terminada."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        cursor.execute('''
            INSERT INTO sim_runs (timestamp, gem_name, ideal_temp, ideal_pressure, final_defects, final_quality)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (timestamp, gem_name, ideal_temp, ideal_pressure, defects, quality))
        
        conn.commit()
        conn.close()
        
    def export_to_csv(self, csv_filename="sim_report.csv"):
        """Exporta la base de datos a un archivo CSV (formato hoja de cálculo)."""
        if not os.path.exists(self.db_path):
            return False
            
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM sim_runs")
        rows = cursor.fetchall()
        
        if not rows:
            conn.close()
            return False
            
        # Nombres de las columnas
        column_names = [description[0] for description in cursor.description]
        
        with open(csv_filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(column_names)
            writer.writerows(rows)
            
        conn.close()
        return True
