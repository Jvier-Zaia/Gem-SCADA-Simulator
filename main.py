import curses
import time
from gems import BASE_MATERIALS, DOPANTS, RECIPES, evaluate_mix
from physics import SimulationEngine
from logger import DataLogger

def init_colors():
    curses.start_color()
    curses.use_default_colors()
    curses.init_pair(1, curses.COLOR_BLUE, -1)   
    curses.init_pair(2, curses.COLOR_RED, -1)    
    curses.init_pair(3, curses.COLOR_GREEN, -1)  
    curses.init_pair(4, curses.COLOR_CYAN, -1)   
    curses.init_pair(5, curses.COLOR_WHITE, -1)  
    curses.init_pair(6, curses.COLOR_YELLOW, -1) 
    curses.init_pair(7, curses.COLOR_MAGENTA, -1)

def get_color_pair(color_str):
    mapping = {
        "BLUE": 1, "RED": 2, "GREEN": 3, "CYAN": 4, "WHITE": 5, "YELLOW": 6, "MAGENTA": 7
    }
    return curses.color_pair(mapping.get(color_str, 5))

def draw_bar(window, y, x, label, current, target, max_val, width=20, unit="", is_progress=False):
    window.addstr(y, x, f"{label:<10}")
    
    pct = (current / max_val) if max_val > 0 else 0
    if not is_progress:
        pct = (current / (target * 1.5)) if target > 0 else 0
        
    pct = max(0.0, min(1.0, pct))
    filled = int(width * pct)
    empty = width - filled
    
    color = curses.color_pair(5)
    if not is_progress and target > 0:
        error = abs(current - target) / target
        if error > 0.05: 
            color = curses.color_pair(2) 
        elif error > 0.02:
            color = curses.color_pair(6) 
            
    bar_str = "[" + "█" * filled + "░" * empty + "]"
    
    window.addstr(y, x + 10, bar_str, color)
    if is_progress:
        window.addstr(y, x + 12 + width, f"{current:5.1f}%")
    else:
        window.addstr(y, x + 12 + width, f"{current:7.1f} {unit} (Obj: {target})")

def show_encyclopedia(stdscr):
    stdscr.clear()
    max_y, max_x = stdscr.getmaxyx()
    
    stdscr.addstr(1, 2, "--- ENCICLOPEDIA QUÍMICA ---", curses.color_pair(4) | curses.A_BOLD)
    
    row = 3
    for r in RECIPES:
        if row + 1 >= max_y - 2:
            stdscr.addstr(row, 2, "...(Pantalla muy chica para mostrar todas)...", curses.color_pair(6))
            row += 2
            break
            
        color = get_color_pair(r.color_code)
        # Mostrar receta compacta en 2 lineas
        stdscr.addstr(row, 2, f"[{r.name}]", color | curses.A_BOLD)
        
        info = f"{r.base} + {r.dopant}  |  {r.ideal_temp}°C  |  {r.ideal_pressure}atm"
        # Truncar si es muy largo para la pantalla
        if len(info) + 16 > max_x:
            info = info[:max_x - 18] + ".."
            
        stdscr.addstr(row, 16, info)
        row += 2
        
    try:
        stdscr.addstr(row, 2, "Presiona cualquier tecla para volver...")
    except curses.error:
        pass
        
    stdscr.refresh()
    stdscr.getch()

def configure_furnace(stdscr):
    stdscr.nodelay(False)
    
    base_keys = list(BASE_MATERIALS.keys())
    dopant_keys = list(DOPANTS.keys())
    
    sel_base_idx = 0
    sel_dopant_idx = 0
    temp = 2000.0
    press = 1.0
    
    current_field = 0 # 0: base, 1: dopant, 2: temp, 3: press, 4: START
    
    while True:
        stdscr.clear()
        stdscr.addstr(1, 2, "=== PANEL DE CONFIGURACIÓN DEL HORNO ===", curses.color_pair(6) | curses.A_BOLD)
        stdscr.addstr(2, 2, "Usa ARRIBA/ABAJO para cambiar de campo. IZQ/DER para cambiar valor.", curses.A_DIM)
        
        # Base
        attr = curses.A_REVERSE if current_field == 0 else curses.A_NORMAL
        stdscr.addstr(5, 4, f"1. Material Base: ", attr)
        stdscr.addstr(5, 25, f"< {base_keys[sel_base_idx]} ({BASE_MATERIALS[base_keys[sel_base_idx]]}) >", curses.color_pair(4))
        
        # Dopant
        attr = curses.A_REVERSE if current_field == 1 else curses.A_NORMAL
        stdscr.addstr(7, 4, f"2. Dopante (Color): ", attr)
        stdscr.addstr(7, 25, f"< {dopant_keys[sel_dopant_idx]} ({DOPANTS[dopant_keys[sel_dopant_idx]]}) >", curses.color_pair(4))
        
        # Temp
        attr = curses.A_REVERSE if current_field == 2 else curses.A_NORMAL
        stdscr.addstr(9, 4, f"3. Temperatura (°C): ", attr)
        stdscr.addstr(9, 25, f"< {temp:7.1f} >", curses.color_pair(2))
        
        # Press
        attr = curses.A_REVERSE if current_field == 3 else curses.A_NORMAL
        stdscr.addstr(11, 4, f"4. Presión (atm): ", attr)
        stdscr.addstr(11, 25, f"< {press:7.1f} >", curses.color_pair(3))
        
        # Start
        attr = curses.A_REVERSE if current_field == 4 else curses.A_NORMAL
        stdscr.addstr(14, 4, f"[ INICIAR SIMULACIÓN SCADA ]", attr | curses.color_pair(6))
        
        stdscr.refresh()
        
        c = stdscr.getch()
        if c == curses.KEY_UP:
            current_field = max(0, current_field - 1)
        elif c == curses.KEY_DOWN:
            current_field = min(4, current_field + 1)
        elif c == curses.KEY_LEFT:
            if current_field == 0: sel_base_idx = (sel_base_idx - 1) % len(base_keys)
            elif current_field == 1: sel_dopant_idx = (sel_dopant_idx - 1) % len(dopant_keys)
            elif current_field == 2: temp -= 50
            elif current_field == 3: press = max(1.0, press * 0.5) # Logarithmic scale approx
        elif c == curses.KEY_RIGHT:
            if current_field == 0: sel_base_idx = (sel_base_idx + 1) % len(base_keys)
            elif current_field == 1: sel_dopant_idx = (sel_dopant_idx + 1) % len(dopant_keys)
            elif current_field == 2: temp += 50
            elif current_field == 3: press = press * 2.0
        elif c in [10, 13]: # Enter
            if current_field == 4:
                return base_keys[sel_base_idx], dopant_keys[sel_dopant_idx], temp, press
        elif c == 27: # Esc
            return None, None, None, None

def draw_crystal(window, y, x, progress, color_pair, is_failure=False):
    if is_failure:
        window.addstr(y, x, "ESCORIA AMORFA", curses.color_pair(2) | curses.A_BLINK)
        window.addstr(y+2, x, "  %#@!%  ")
        window.addstr(y+3, x, " @##!%@# ")
        window.addstr(y+4, x, "  !@#%   ")
        return
        
    window.addstr(y, x, "CRECIMIENTO CRISTALINO", curses.A_UNDERLINE)
    stages = [
        "      .      ",
        "     .O.     ",
        "    .O.O.    ",
        "   .O.O.O.   ",
        "  .O.O.O.O.  ",
        " .O.O.O.O.O. ",
    ]
    lines_to_draw = int((progress / 100.0) * len(stages))
    for i in range(len(stages)):
        if i < lines_to_draw:
            window.addstr(y + 2 + i, x, stages[i], color_pair | curses.A_BOLD)
        else:
            window.addstr(y + 2 + i, x, "             ")

def run_scada(stdscr, base, dopant, temp, press):
    recipe, fail_reason = evaluate_mix(base, dopant, temp, press)
    
    if not recipe:
        # Falla total
        stdscr.clear()
        stdscr.addstr(2, 2, "=== FALLA CRÍTICA EN EL HORNO ===", curses.color_pair(2) | curses.A_BOLD)
        stdscr.addstr(4, 2, f"Mezclaste {base} con {dopant} a {temp}°C y {press} atm.")
        stdscr.addstr(6, 2, f"Motivo: {fail_reason}")
        draw_crystal(stdscr, 9, 2, 100, curses.color_pair(5), True)
        stdscr.addstr(15, 2, "Presiona cualquier tecla para volver...")
        stdscr.getch()
        return
        
    # Es una gema conocida, inicia el SCADA
    stdscr.nodelay(True)
    engine = SimulationEngine(recipe, temp, press)
    engine.is_running = True
    color = get_color_pair(recipe.color_code)
    msg = ""
    
    while engine.is_running:
        stdscr.clear()
        stdscr.addstr(1, 2, f"=== SCADA CONTROL PROCESS: {recipe.name.upper()} ===", color | curses.A_BOLD)
        stdscr.addstr(2, 2, "Status: RUNNING", curses.color_pair(3))
        
        stdscr.addstr(4, 2, "--- LECTURAS DE SENSORES ---")
        draw_bar(stdscr, 6, 2, "Temp (°C)", engine.current_temp, recipe.ideal_temp, max_val=recipe.ideal_temp*1.2)
        draw_bar(stdscr, 7, 2, "Pres (atm)", engine.current_pressure, recipe.ideal_pressure, max_val=recipe.ideal_pressure*1.2)
        
        error_temp = abs(engine.current_temp - recipe.ideal_temp) / recipe.ideal_temp
        if error_temp > recipe.tolerance:
            stdscr.addstr(9, 2, "⚠ ALARMA: Temp fuera de tolerancia. Riesgo de defectos.", curses.color_pair(2) | curses.A_BLINK)
        else:
            stdscr.addstr(9, 2, "✓ Variables dentro de tolerancia óptima.", curses.color_pair(3))
            
        stdscr.addstr(10, 2, "[PID CONTROLLER] Auto-ajustando válvulas...", curses.A_DIM)
        
        draw_crystal(stdscr, 12, 2, engine.progress, color)
        
        stdscr.addstr(12, 25, "--- CALIDAD ESTIMADA ---")
        quality = engine.get_quality_score()
        q_color = curses.color_pair(3) if quality > 80 else (curses.color_pair(6) if quality > 50 else curses.color_pair(2))
        
        stdscr.addstr(14, 25, f"Pureza/Calidad: {quality:5.1f}%", q_color | curses.A_BOLD)
        stdscr.addstr(15, 25, f"Defectos acum.: {engine.defects}")
        
        draw_bar(stdscr, 18, 2, "Progreso", engine.progress, 100, max_val=100, is_progress=True)
        
        stdscr.addstr(20, 2, "Controles: [Q] Abortar simulación anticipadamente")
        if msg:
            stdscr.addstr(22, 2, f">> {msg}", curses.color_pair(6))
            
        stdscr.refresh()
        
        c = stdscr.getch()
        if c == ord('q') or c == ord('Q'):
            engine.is_running = False
            break
            
        engine.step()
        time.sleep(0.1)
        
    stdscr.nodelay(False)
    stdscr.clear()
    stdscr.addstr(2, 2, "=== PROCESO FINALIZADO ===", curses.color_pair(3) | curses.A_BOLD)
    stdscr.addstr(4, 2, f"Producto resultante: {recipe.name}")
    stdscr.addstr(5, 2, f"Calidad final:       {engine.get_quality_score():.1f}%")
    
    logger = DataLogger()
    logger.log_run(recipe.name, recipe.ideal_temp, recipe.ideal_pressure, engine.defects, engine.get_quality_score())
    
    stdscr.addstr(8, 2, "¿Exportar historial completo a CSV? [S/N]")
    while True:
        resp = stdscr.getch()
        if resp in [ord('s'), ord('S'), ord('y'), ord('Y')]:
            logger.export_to_csv()
            stdscr.addstr(10, 2, "✓ CSV exportado exitosamente.", curses.color_pair(3))
            break
        elif resp in [ord('n'), ord('N')]:
            break
            
    stdscr.addstr(12, 2, "Presiona cualquier tecla...")
    stdscr.getch()

def main_menu(stdscr):
    curses.curs_set(0)
    
    while True:
        stdscr.clear()
        stdscr.addstr(1, 2, "╔═════════════════════════════════════════════════════════════╗", curses.color_pair(4))
        stdscr.addstr(2, 2, "║    GEM SCADA SIMULATOR - EDUCATIONAL EDITION                ║", curses.color_pair(4) | curses.A_BOLD)
        stdscr.addstr(3, 2, "╚═════════════════════════════════════════════════════════════╝", curses.color_pair(4))
        
        stdscr.addstr(6, 4, "[1] Leer Enciclopedia (Recetas Químicas)")
        stdscr.addstr(7, 4, "[2] Configurar Horno e Iniciar")
        stdscr.addstr(8, 4, "[3] Salir")
        stdscr.addstr(10, 2, "Elige una opción (1-3): ")
        stdscr.refresh()
        
        c = stdscr.getch()
        if c == ord('1'):
            show_encyclopedia(stdscr)
        elif c == ord('2'):
            base, dop, t, p = configure_furnace(stdscr)
            if base:
                run_scada(stdscr, base, dop, t, p)
        elif c == ord('3') or c == 27:
            break

def main(stdscr):
    init_colors()
    main_menu(stdscr)

if __name__ == "__main__":
    try:
        curses.wrapper(main)
    except KeyboardInterrupt:
        pass
