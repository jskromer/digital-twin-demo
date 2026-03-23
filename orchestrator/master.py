#!/usr/bin/env python3
"""
Digital Twin Orchestrator - Master Script

This orchestrates the DTABM (baseline model) and DTActual (measured data),
performs residual analysis, and manages NRE/NRA workflow.
"""

import os
import json
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
import logging
from typing import Dict, List, Tuple

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DigitalTwinOrchestrator:
    """Main orchestrator for dual digital twin system"""
    
    def __init__(self, config_path: str = None):
        """Initialize the orchestrator"""
        self.base_path = Path('/app')
        self.data_path = self.base_path / 'data'
        self.audit_path = self.base_path / 'audit'
        
        # Ensure directories exist
        self.data_path.mkdir(parents=True, exist_ok=True)
        self.audit_path.mkdir(parents=True, exist_ok=True)
        
        # Initialize NRA library
        self.nra_library_path = self.audit_path / 'nra_library.json'
        self.load_nra_library()
        
        logger.info("Digital Twin Orchestrator initialized")
    
    def load_nra_library(self):
        """Load approved NRAs from JSON file"""
        if self.nra_library_path.exists():
            with open(self.nra_library_path, 'r') as f:
                self.nra_library = json.load(f)
            logger.info(f"Loaded {len(self.nra_library.get('approved_nras', []))} approved NRAs")
        else:
            self.nra_library = {
                'approved_nras': [],
                'pending_nras': [],
                'rejected_nras': []
            }
            self.save_nra_library()
    
    def save_nra_library(self):
        """Save NRA library to JSON"""
        with open(self.nra_library_path, 'w') as f:
            json.dump(self.nra_library, f, indent=2, default=str)
    
    def run_dtabm(self, inputs: Dict) -> Dict:
        """
        Run DTABM simulation (baseline calibrated model)
        
        For demo: placeholder that would call EnergyPlus MCP
        For production: would call FMU via fmpy/pyfmi
        """
        logger.info(f"Running DTABM for timestep {inputs.get('timestep')}")
        
        # TODO: Replace with actual EnergyPlus MCP call
        # Example: response = requests.post('http://energyplus-mcp:8000/simulate', json=inputs)
        
        # For demo: return mock predictions
        return {
            'energy_consumption': 150.0 + np.random.normal(0, 5),  # kWh
            'temperature': 22.0 + np.random.normal(0, 0.5),  # °C
            'comfort_index': 0.85 + np.random.normal(0, 0.05),
            'timestamp': inputs.get('timestep')
        }
    
    def get_dtactual(self, timestep: datetime) -> Dict:
        """
        Get DTActual data (measured/actual telemetry)
        
        For demo: load from CSV
        For production: query from BMS/MQTT/database
        """
        logger.info(f"Loading DTActual data for {timestep}")
        
        # TODO: Replace with actual telemetry source
        # Example: query from InfluxDB, BACnet, MQTT
        
        # For demo: return mock measurements (with intentional drift)
        return {
            'energy_consumption': 155.0 + np.random.normal(0, 3),  # Slightly higher than predicted
            'temperature': 22.5 + np.random.normal(0, 0.3),
            'comfort_index': 0.82 + np.random.normal(0, 0.03),
            'timestamp': timestep
        }
    
    def compute_residuals(self, dtabm: Dict, dtactual: Dict) -> Dict:
        """Compute residuals between DTABM and DTActual"""
        residuals = {}
        for key in ['energy_consumption', 'temperature', 'comfort_index']:
            if key in dtabm and key in dtactual:
                residuals[key] = dtactual[key] - dtabm[key]
        
        logger.info(f"Residuals: {residuals}")
        return residuals
    
    def detect_anomaly(self, residuals: Dict, threshold: float = 2.0) -> Tuple[bool, str]:
        """
        Detect if residuals indicate an anomaly (NRE - Non-Routine Event)
        
        Args:
            residuals: Dict of residual values
            threshold: Number of standard deviations for anomaly detection
        
        Returns:
            (is_anomaly, reason)
        """
        # Simple threshold-based detection (can be enhanced with ML)
        energy_residual = residuals.get('energy_consumption', 0)
        
        if abs(energy_residual) > 10.0:  # More than 10 kWh difference
            return True, f"Energy consumption deviation: {energy_residual:.2f} kWh"
        
        temp_residual = residuals.get('temperature', 0)
        if abs(temp_residual) > 2.0:  # More than 2°C difference
            return True, f"Temperature deviation: {temp_residual:.2f}°C"
        
        return False, "No anomaly detected"
    
    def propose_nre(self, timestep: datetime, residuals: Dict, reason: str):
        """Propose a Non-Routine Event for review"""
        nre = {
            'timestamp': timestep.isoformat(),
            'residuals': residuals,
            'reason': reason,
            'status': 'pending',
            'proposed_at': datetime.now().isoformat()
        }
        
        self.nra_library['pending_nras'].append(nre)
        self.save_nra_library()
        
        logger.warning(f"NRE proposed: {reason}")
    
    def run_simulation_loop(self, start_time: datetime, end_time: datetime, timestep_minutes: int = 15):
        """
        Main simulation loop
        
        Args:
            start_time: Simulation start
            end_time: Simulation end
            timestep_minutes: Timestep interval in minutes
        """
        logger.info(f"Starting simulation from {start_time} to {end_time}")
        
        current_time = start_time
        results = []
        
        while current_time <= end_time:
            # Prepare inputs (weather, schedules, etc.)
            inputs = {
                'timestep': current_time,
                'weather': self.load_weather_data(current_time),
                'schedule': self.load_schedule(current_time)
            }
            
            # Run both twins
            dtabm_output = self.run_dtabm(inputs)
            dtactual_output = self.get_dtactual(current_time)
            
            # Compute residuals
            residuals = self.compute_residuals(dtabm_output, dtactual_output)
            
            # Detect anomalies
            is_anomaly, reason = self.detect_anomaly(residuals)
            
            if is_anomaly:
                self.propose_nre(current_time, residuals, reason)
            
            # Store results
            result = {
                'timestamp': current_time.isoformat(),
                'dtabm': dtabm_output,
                'dtactual': dtactual_output,
                'residuals': residuals,
                'anomaly': is_anomaly,
                'reason': reason if is_anomaly else None
            }
            results.append(result)
            
            # Log progress
            if len(results) % 10 == 0:
                logger.info(f"Processed {len(results)} timesteps")
            
            # Advance time
            current_time += timedelta(minutes=timestep_minutes)
        
        # Save results
        self.save_results(results)
        logger.info(f"Simulation complete. Processed {len(results)} timesteps")
    
    def load_weather_data(self, timestep: datetime) -> Dict:
        """Load weather data for given timestep"""
        # TODO: Load from EPW file or weather API
        return {
            'outdoor_temp': 15.0 + 5 * np.sin(timestep.hour * np.pi / 12),
            'humidity': 60.0,
            'solar_radiation': max(0, 500 * np.sin(timestep.hour * np.pi / 12))
        }
    
    def load_schedule(self, timestep: datetime) -> Dict:
        """Load building schedule for given timestep"""
        # TODO: Load from schedule file
        hour = timestep.hour
        is_occupied = 8 <= hour <= 18
        return {
            'occupied': is_occupied,
            'occupancy_fraction': 0.7 if is_occupied else 0.1
        }
    
    def save_results(self, results: List[Dict]):
        """Save simulation results to file"""
        output_path = self.data_path / 'outputs' / 'simulation_results.json'
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(results, f, indent=2, default=str)
        
        logger.info(f"Results saved to {output_path}")
        
        # Also save as CSV for easier viewing
        df = pd.DataFrame(results)
        csv_path = self.data_path / 'outputs' / 'simulation_results.csv'
        df.to_csv(csv_path, index=False)
        logger.info(f"Results saved to {csv_path}")


def main():
    """Main entry point"""
    logger.info("=" * 60)
    logger.info("Digital Twin Orchestrator - Starting")
    logger.info("=" * 60)
    
    # Initialize orchestrator
    orchestrator = DigitalTwinOrchestrator()
    
    # Run simulation for one day with 15-minute timesteps
    start_time = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    end_time = start_time + timedelta(days=1)
    
    orchestrator.run_simulation_loop(
        start_time=start_time,
        end_time=end_time,
        timestep_minutes=15
    )
    
    logger.info("=" * 60)
    logger.info("Digital Twin Orchestrator - Complete")
    logger.info("=" * 60)


if __name__ == '__main__':
    main()
