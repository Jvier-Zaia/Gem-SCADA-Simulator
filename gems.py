# gems.py
# Base de datos química y recetas del simulador interactivo

# 1. Materiales Base disponibles en el simulador
BASE_MATERIALS = {
    "Al2O3": "Óxido de Aluminio (Corindón)",
    "C": "Carbono Puro",
    "SiO2": "Dióxido de Silicio (Cuarzo)",
    "Al2SiO4(F,OH)2": "Silicato de Aluminio fluorado (Topacio)",
    "Be3Al2Si6O18": "Ciclosilicato de Berilio y Alum. (Berilo)",
    "BeAl2O4": "Óxido de Berilio y Aluminio (Crisoberilo)",
    "MgAl2O4": "Óxido de Magnesio y Aluminio (Espinela)",
    "ZrO2": "Dióxido de Zirconio (Circonita)"
}

# 2. Dopantes (Agentes colorantes o estabilizadores)
DOPANTS = {
    "None": "Sin dopante (Puro)",
    "Cr": "Cromo (Rojo intenso / Verde)",
    "Cr (Traza)": "Cromo en baja cantidad (Rosa)",
    "Ti/Fe": "Titanio e Hierro (Azul)",
    "Ti/Mn": "Titanio y Manganeso (Rosa suave)",
    "Fe": "Hierro (Amarillo / Púrpura)",
    "Co": "Cobalto (Verde / Azul)",
    "B": "Boro (Azul)",
    "N": "Nitrógeno (Amarillo)",
    "Defecto": "Estrés térmico/Defecto estructural (Rosa)",
    "Irradiación": "Irradiación con electrones/rayos (Azul)",
    "Y": "Itrio (Estabilizador estructural)"
}

# 3. Recetas Científicas Reales
class Recipe:
    def __init__(self, name, base, dopant, ideal_temp, ideal_pressure, tolerance, difficulty, color_code):
        self.name = name
        self.base = base
        self.dopant = dopant
        self.ideal_temp = ideal_temp
        self.ideal_pressure = ideal_pressure
        self.tolerance = tolerance 
        self.difficulty = difficulty
        self.color_code = color_code

RECIPES = [
    # --- ZAFIROS Y RUBÍES (Corindón) ---
    Recipe("Zafiro Azul", "Al2O3", "Ti/Fe", 2050.0, 1.0, 0.05, "★★☆☆☆", "BLUE"),
    Recipe("Zafiro Amarillo", "Al2O3", "Fe", 2050.0, 1.0, 0.05, "★★☆☆☆", "YELLOW"),
    Recipe("Zafiro Verde", "Al2O3", "Co", 2050.0, 1.0, 0.05, "★★☆☆☆", "GREEN"),
    Recipe("Zafiro Rosa", "Al2O3", "Cr (Traza)", 2050.0, 1.0, 0.05, "★★☆☆☆", "MAGENTA"),
    Recipe("Zafiro Blanco", "Al2O3", "None", 2050.0, 1.0, 0.06, "★☆☆☆☆", "WHITE"),
    Recipe("Rubí", "Al2O3", "Cr", 2050.0, 1.0, 0.05, "★★☆☆☆", "RED"),
    
    # --- DIAMANTES (Carbono HPHT) ---
    Recipe("Diamante Blanco", "C", "None", 1500.0, 60000.0, 0.005, "★★★★★", "WHITE"),
    Recipe("Diamante Azul", "C", "B", 1500.0, 60000.0, 0.005, "★★★★★", "BLUE"),
    Recipe("Diamante Amarillo", "C", "N", 1500.0, 60000.0, 0.005, "★★★★★", "YELLOW"),
    Recipe("Diamante Rosa", "C", "Defecto", 1500.0, 60000.0, 0.004, "★★★★★", "MAGENTA"),
    
    # --- FAMILIA DEL CUARZO ---
    Recipe("Cuarzo Cristal", "SiO2", "None", 1650.0, 1.0, 0.08, "★☆☆☆☆", "WHITE"),
    Recipe("Amatista", "SiO2", "Fe", 1650.0, 1.0, 0.05, "★★☆☆☆", "MAGENTA"), 
    Recipe("Cuarzo Rosa", "SiO2", "Ti/Mn", 1650.0, 1.0, 0.05, "★★☆☆☆", "MAGENTA"),
    
    # --- TOPACIOS ---
    Recipe("Topacio Imperial", "Al2SiO4(F,OH)2", "Fe", 1000.0, 1.0, 0.04, "★★★☆☆", "YELLOW"),
    Recipe("Topacio Azul", "Al2SiO4(F,OH)2", "Irradiación", 1000.0, 1.0, 0.04, "★★★☆☆", "BLUE"),
    Recipe("Topacio Rosa", "Al2SiO4(F,OH)2", "Cr (Traza)", 1000.0, 1.0, 0.04, "★★★☆☆", "MAGENTA"),
    Recipe("Topacio Blanco", "Al2SiO4(F,OH)2", "None", 1000.0, 1.0, 0.04, "★★★☆☆", "WHITE"),
    
    # --- OTRAS GEMAS CLÁSICAS Y SINTÉTICAS ---
    Recipe("Esmeralda", "Be3Al2Si6O18", "Cr", 580.0, 1500.0, 0.03, "★★★★☆", "GREEN"),
    Recipe("Alejandrita", "BeAl2O4", "Cr", 1200.0, 500.0, 0.02, "★★★★☆", "MAGENTA"), 
    Recipe("Espinela Roja", "MgAl2O4", "Cr", 2135.0, 1.0, 0.04, "★★☆☆☆", "RED"),
    Recipe("Espinela Azul", "MgAl2O4", "Co", 2135.0, 1.0, 0.04, "★★☆☆☆", "BLUE"),
    Recipe("Circonita (Zirconia)", "ZrO2", "Y", 2750.0, 1.0, 0.03, "★★★☆☆", "WHITE"), 
]

def evaluate_mix(user_base, user_dopant, user_temp, user_pressure):
    """
    Evalúa la configuración del usuario contra las recetas conocidas.
    Retorna (Receta_Encontrada_o_None, Motivo_del_Fallo_o_String_vacio)
    """
    for recipe in RECIPES:
        if recipe.base == user_base and recipe.dopant == user_dopant:
            temp_error = abs(recipe.ideal_temp - user_temp) / recipe.ideal_temp
            press_error = abs(recipe.ideal_pressure - user_pressure) / recipe.ideal_pressure
            
            if temp_error > 0.15:
                return (recipe, f"ERROR: Temperatura muy alejada. ({user_temp}C). Esperado aprox {recipe.ideal_temp}C")
            if press_error > 0.15 and recipe.ideal_pressure > 50:
                return (recipe, f"ERROR: Presión insuficiente o excesiva. ({user_pressure} atm). Esperado aprox {recipe.ideal_pressure}")
                
            return (recipe, "OK")
            
    return (None, "Mezcla química desconocida. Resultó en escoria/masa amorfa.")
