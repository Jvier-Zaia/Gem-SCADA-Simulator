import random
import time

class PIDController:
    """
    Controlador Proporcional-Integral-Derivativo (PID).
    """
    def __init__(self, kp, ki, kd, output_limits=(None, None)):
        self.kp = kp  
        self.ki = ki  
        self.kd = kd  
        self.previous_error = 0.0
        self.integral = 0.0
        self.min_out, self.max_out = output_limits
        self.last_time = time.time()

    def update(self, setpoint, measured_value):
        current_time = time.time()
        dt = current_time - self.last_time
        if dt <= 0:
            dt = 0.01 
            
        error = setpoint - measured_value
        
        self.integral += error * dt
        derivative = (error - self.previous_error) / dt
        
        output = (self.kp * error) + (self.ki * self.integral) + (self.kd * derivative)
        
        if self.max_out is not None and output > self.max_out:
            output = self.max_out
            self.integral -= error * dt 
        elif self.min_out is not None and output < self.min_out:
            output = self.min_out
            self.integral -= error * dt 
            
        self.previous_error = error
        self.last_time = current_time
        return output

class SimulationEngine:
    def __init__(self, target_recipe, user_temp, user_pressure):
        self.recipe = target_recipe
        # Arranca en la temperatura que configuró el usuario
        self.current_temp = user_temp
        self.current_pressure = user_pressure
        
        # PIDs
        self.temp_pid = PIDController(kp=2.5, ki=0.8, kd=0.5, output_limits=(-100, 100))
        self.press_pid = PIDController(kp=1.5, ki=0.5, kd=0.2, output_limits=(-5000, 5000))
        
        self.progress = 0.0 
        self.defects = 0    
        
        self.is_running = False
        
    def step(self):
        if self.recipe.name == "Diamante":
            temp_noise = random.uniform(-10.0, 10.0)
            press_noise = random.uniform(-1000.0, 1000.0)
        else:
            temp_noise = random.uniform(-2.0, 2.0)
            press_noise = random.uniform(-0.05, 0.05)
            
        self.current_temp += temp_noise
        self.current_pressure += press_noise
        
        temp_correction = self.temp_pid.update(self.recipe.ideal_temp, self.current_temp)
        press_correction = self.press_pid.update(self.recipe.ideal_pressure, self.current_pressure)
        
        self.current_temp += temp_correction
        self.current_pressure += press_correction
        
        temp_error_pct = abs(self.recipe.ideal_temp - self.current_temp) / self.recipe.ideal_temp
        press_error_pct = abs(self.recipe.ideal_pressure - self.current_pressure) / self.recipe.ideal_pressure
        
        if temp_error_pct <= self.recipe.tolerance and press_error_pct <= self.recipe.tolerance:
            self.progress += 0.5 
        else:
            self.progress += 0.2
            self.defects += 1
            
        if self.progress >= 100.0:
            self.progress = 100.0
            self.is_running = False
            
    def get_quality_score(self):
        penalty = 5 if self.recipe.name == "Diamante" else 1.5
        score = 100.0 - (self.defects * penalty)
        return max(0.0, min(100.0, score))
