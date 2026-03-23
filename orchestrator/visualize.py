#!/usr/bin/env python3
"""
Visualization script for Digital Twin results
Creates plots comparing DTABM vs DTActual
"""

import json
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from datetime import datetime

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (14, 10)


def load_results(results_path: str = '/app/data/outputs/simulation_results.json'):
    """Load simulation results from JSON"""
    with open(results_path, 'r') as f:
        data = json.load(f)
    return data


def create_visualizations(results):
    """Create comparison plots"""
    
    # Extract data
    timestamps = [r['timestamp'] for r in results]
    
    # DTABM data
    dtabm_energy = [r['dtabm']['energy_consumption'] for r in results]
    dtabm_temp = [r['dtabm']['temperature'] for r in results]
    
    # DTActual data
    dtactual_energy = [r['dtactual']['energy_consumption'] for r in results]
    dtactual_temp = [r['dtactual']['temperature'] for r in results]
    
    # Residuals
    energy_residuals = [r['residuals']['energy_consumption'] for r in results]
    temp_residuals = [r['residuals']['temperature'] for r in results]
    
    # Anomalies
    anomaly_indices = [i for i, r in enumerate(results) if r['anomaly']]
    
    # Create figure with subplots
    fig, axes = plt.subplots(3, 1, figsize=(14, 12))
    
    # Plot 1: Energy Consumption
    ax1 = axes[0]
    ax1.plot(timestamps, dtabm_energy, label='DTABM (Predicted)', 
             color='blue', linewidth=2, alpha=0.7)
    ax1.plot(timestamps, dtactual_energy, label='DTActual (Measured)', 
             color='red', linewidth=2, alpha=0.7)
    
    # Highlight anomalies
    for idx in anomaly_indices:
        ax1.axvline(x=timestamps[idx], color='orange', alpha=0.3, linestyle='--')
    
    ax1.set_ylabel('Energy (kWh)', fontsize=12)
    ax1.set_title('Energy Consumption: DTABM vs DTActual', fontsize=14, fontweight='bold')
    ax1.legend(loc='upper right')
    ax1.grid(True, alpha=0.3)
    
    # Plot 2: Temperature
    ax2 = axes[1]
    ax2.plot(timestamps, dtabm_temp, label='DTABM (Predicted)', 
             color='blue', linewidth=2, alpha=0.7)
    ax2.plot(timestamps, dtactual_temp, label='DTActual (Measured)', 
             color='red', linewidth=2, alpha=0.7)
    
    # Highlight anomalies
    for idx in anomaly_indices:
        ax2.axvline(x=timestamps[idx], color='orange', alpha=0.3, linestyle='--')
    
    ax2.set_ylabel('Temperature (°C)', fontsize=12)
    ax2.set_title('Temperature: DTABM vs DTActual', fontsize=14, fontweight='bold')
    ax2.legend(loc='upper right')
    ax2.grid(True, alpha=0.3)
    
    # Plot 3: Residuals
    ax3 = axes[2]
    ax3.plot(timestamps, energy_residuals, label='Energy Residual', 
             color='purple', linewidth=2)
    ax3.axhline(y=0, color='black', linestyle='-', alpha=0.3)
    
    # Highlight anomalies
    for idx in anomaly_indices:
        ax3.axvline(x=timestamps[idx], color='orange', alpha=0.3, linestyle='--')
        ax3.scatter(timestamps[idx], energy_residuals[idx], 
                   color='red', s=100, zorder=5, label='Anomaly' if idx == anomaly_indices[0] else '')
    
    ax3.set_xlabel('Time', fontsize=12)
    ax3.set_ylabel('Residual (kWh)', fontsize=12)
    ax3.set_title('Energy Residuals (DTActual - DTABM)', fontsize=14, fontweight='bold')
    ax3.legend(loc='upper right')
    ax3.grid(True, alpha=0.3)
    
    # Format x-axis
    for ax in axes:
        ax.tick_params(axis='x', rotation=45)
    
    plt.tight_layout()
    
    # Save figure
    output_path = Path('/app/data/outputs/twin_comparison.png')
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"✓ Visualization saved to {output_path}")
    
    return fig


def create_summary_stats(results):
    """Create summary statistics"""
    
    # Extract residuals
    energy_residuals = [r['residuals']['energy_consumption'] for r in results]
    temp_residuals = [r['residuals']['temperature'] for r in results]
    
    # Count anomalies
    n_anomalies = sum(1 for r in results if r['anomaly'])
    
    summary = {
        'total_timesteps': len(results),
        'anomalies_detected': n_anomalies,
        'anomaly_rate': f"{n_anomalies / len(results) * 100:.2f}%",
        'energy_residual_mean': f"{sum(energy_residuals) / len(energy_residuals):.2f} kWh",
        'energy_residual_std': f"{pd.Series(energy_residuals).std():.2f} kWh",
        'temp_residual_mean': f"{sum(temp_residuals) / len(temp_residuals):.2f} °C",
        'temp_residual_std': f"{pd.Series(temp_residuals).std():.2f} °C"
    }
    
    # Save summary
    summary_path = Path('/app/data/outputs/summary_stats.json')
    with open(summary_path, 'w') as f:
        json.dump(summary, f, indent=2)
    
    print("\n" + "="*50)
    print("SUMMARY STATISTICS")
    print("="*50)
    for key, value in summary.items():
        print(f"{key:.<40} {value}")
    print("="*50 + "\n")
    
    return summary


def main():
    """Main visualization function"""
    print("\n" + "="*60)
    print("Digital Twin Visualization")
    print("="*60 + "\n")
    
    # Load results
    results_path = '/app/data/outputs/simulation_results.json'
    
    if not Path(results_path).exists():
        print(f"❌ Results file not found: {results_path}")
        print("   Please run the orchestrator first (master.py)")
        return
    
    print(f"Loading results from {results_path}...")
    results = load_results(results_path)
    print(f"✓ Loaded {len(results)} timesteps\n")
    
    # Create visualizations
    print("Creating visualizations...")
    create_visualizations(results)
    
    # Create summary stats
    print("\nGenerating summary statistics...")
    create_summary_stats(results)
    
    print("\n" + "="*60)
    print("Visualization Complete!")
    print("="*60)
    print("\nOutputs saved to: /app/data/outputs/")
    print("  - twin_comparison.png")
    print("  - summary_stats.json")
    print("\n")


if __name__ == '__main__':
    main()
